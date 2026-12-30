-- DACHA WORLD (23.12.2026): подарки между дачниками и транспорт на время.
-- Файл можно выполнять повторно. Нужны dacha_world.sql и dacha_world_coins.sql (dw_on, dw_day, dw_cars, dw_veh_price, coin_owned).
-- Монеты передаются прежней coin_send. Вещи из сумки и жемчуг живут в сохранении игрока (его ведёт приложение), поэтому сервер
-- только доносит подарок: вещь у дарителя списывает его приложение. Купленный за монеты транспорт и оружие ('veh_...') переходит на сервере.
-- Замки: всегда оба человека, 'coin:'||id, по возрастанию ключа (dw_lock2). Тот же замок берут dw_buy и coin_buy.

create table if not exists dw_gifts (
  id uuid primary key, from_id uuid not null references profiles(id) on delete cascade, to_id uuid not null references profiles(id) on delete cascade,
  item text not null, n int not null check (n > 0), at timestamptz not null default now(), taken_at timestamptz, check (from_id <> to_id));
create table if not exists dw_loans (
  id uuid primary key default gen_random_uuid(), owner_id uuid not null references profiles(id) on delete cascade, to_id uuid not null references profiles(id) on delete cascade,
  item text not null, until_ timestamptz not null, at timestamptz not null default now(), ended_at timestamptz, check (owner_id <> to_id));
create index if not exists dw_gifts_from on dw_gifts (from_id, at);
create index if not exists dw_gifts_to on dw_gifts (to_id, at);
create index if not exists dw_gifts_new on dw_gifts (to_id, at) where taken_at is null;
create unique index if not exists dw_loans_one on dw_loans (owner_id, item) where ended_at is null;
create index if not exists dw_loans_owner on dw_loans (owner_id, at);
create index if not exists dw_loans_to on dw_loans (to_id, until_);
alter table dw_gifts enable row level security;
alter table dw_loans enable row level security;
revoke all on dw_gifts, dw_loans from public, anon, authenticated;

/* ---- внутренние ---- */
create or replace function dw_lock2(a uuid, b uuid) returns void language plpgsql security definer set search_path = public as $$
declare x int := hashtext('coin:' || a::text); y int := hashtext('coin:' || b::text);
begin
  perform pg_advisory_xact_lock(least(x, y));
  if x <> y then perform pg_advisory_xact_lock(greatest(x, y)); end if;
end $$;
create or replace function dw_can_get(u uuid) returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from profiles where id = u and tg_id is not null and not coalesce(locked, false))
$$;
-- есть ли вещь, которая бывает только одна: 'veh_*', 'v_bike', 'w_*' (вместе с ещё не полученным подарком)
create or replace function dw_has(u uuid, p_item text) returns boolean language sql stable security definer set search_path = public as $$
  -- k: 'v_скутер' или 'w_катана' без приставки veh_: собранное лежит в сохранении, купленное за монеты — в coin_owned
  select exists (select 1 from coin_owned where user_id = u and item = case when p_item like 'veh\_%' then p_item when p_item like 'w\_%' then 'veh_' || p_item else 'veh_' || substr(p_item, 3) end)
    or exists (select 1 from dw_players where user_id = u and coalesce(save #>> case when k like 'w\_%' then array['own', substr(k, 3)] else array['veh', substr(k, 3)] end, '') not in ('', '0', 'false'))
    or exists (select 1 from dw_gifts where to_id = u and taken_at is null and item = k)
  from (select case when p_item like 'veh\_w\_%' then substr(p_item, 5) when p_item like 'veh\_%' then 'v_' || substr(p_item, 5) else p_item end k) q
$$;

/* ---- почта: что подарили, монеты, кому и что дал на время ---- */
create or replace function dw_mail() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare me_ uuid := auth.uid(); t_ timestamptz := clock_timestamp();
begin
  if not dw_on() then raise exception 'no access'; end if;
  return jsonb_build_object(
    'items', (select coalesce(jsonb_agg(jsonb_build_object('id', g.id, 'from', g.from_id, 'nick', p.nick, 'item', g.item, 'n', g.n) order by g.at, g.id), '[]'::jsonb)
      from (select * from dw_gifts where to_id = me_ and taken_at is null order by at, id limit 60) g join profiles p on p.id = g.from_id),
    'coins', (select coalesce(jsonb_agg(jsonb_build_object('id', c.id, 'from', c.peer_id, 'nick', p.nick, 'n', c.amount) order by c.created_at, c.id), '[]'::jsonb)
      from (select * from coin_tx where user_id = me_ and kind = 'gift_in' and amount > 0 and created_at > t_ - interval '15 minutes' order by created_at desc, id limit 60) c left join profiles p on p.id = c.peer_id),
    'balance', (coin_state(me_) ->> 'balance')::int,
    'cars', dw_cars(me_),
    'lent', (select coalesce(jsonb_agg(jsonb_build_object('id', l.id, 'item', l.item, 'to', l.to_id, 'nick', p.nick, 'left', ceil(extract(epoch from l.until_ - t_))::int) order by l.until_, l.id), '[]'::jsonb)
      from dw_loans l join profiles p on p.id = l.to_id where l.owner_id = me_ and l.ended_at is null and l.until_ > t_),
    'bor', (select coalesce(jsonb_agg(jsonb_build_object('id', l.id, 'item', l.item, 'from', l.owner_id, 'nick', p.nick, 'left', ceil(extract(epoch from l.until_ - t_))::int) order by l.until_, l.id), '[]'::jsonb)
      from dw_loans l join profiles p on p.id = l.owner_id where l.to_id = me_ and l.ended_at is null and l.until_ > t_));
end $$;

create or replace function dw_mail_ok(p_ids uuid[]) returns void language plpgsql security definer set search_path = public as $$
begin
  if not dw_on() then raise exception 'no access'; end if;
  update dw_gifts set taken_at = clock_timestamp() where id = any(p_ids) and to_id = auth.uid() and taken_at is null;
end $$;

/* ---- подарить ---- */
create or replace function dw_give(p_id uuid, p_to uuid, p_item text, p_n int) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); g dw_gifts; t_ timestamptz; veh_ boolean := coalesce(p_item like 'veh\_%', false);
begin
  if not dw_on() then raise exception 'no access'; end if;
  if p_id is null then raise exception 'bad id'; end if;
  if p_to is null or p_to = me_ then raise exception 'bad receiver'; end if;
  if p_item is null or p_n is null then raise exception 'bad item'; end if;
  perform dw_lock2(me_, p_to);
  t_ := clock_timestamp();
  -- повтор того же запроса (связь оборвалась): второй раз ничего не делаем
  select * into g from dw_gifts where id = p_id;
  if found then
    if g.from_id = me_ and g.to_id = p_to and g.item = p_item and g.n = p_n then return jsonb_build_object('ok', true, 'cars', dw_cars(me_)); end if;
    raise exception 'bad id';
  end if;
  if not dw_can_get(p_to) then raise exception 'bad receiver'; end if;
  if veh_ then
    if p_n <> 1 then raise exception 'bad count'; end if;
    if not exists (select 1 from coin_owned where user_id = me_ and item = p_item) then raise exception 'not owned'; end if;
  else
    -- 'v_' и 'w_' — собранное своими руками: лежит в сохранении. Купленное за монеты идёт как 'veh_...'
    if p_item !~ '^[a-z0-9_]{2,16}$' or p_item in ('__proto__', 'constructor', 'w_', 'w_fist') or (p_item like 'v\_%' and dw_veh_price('veh_' || substr(p_item, 3)) is null)
      or (p_item like 'w\_%' and dw_veh_price('veh_' || p_item) is null) then raise exception 'bad item'; end if;
    if p_n < 1 or p_n > (case when p_item = 'pearl' then 100000 when p_item like 'v\_%' or p_item like 'w\_%' then 1 else 999 end) then raise exception 'bad count'; end if;
  end if;
  if (veh_ or p_item like 'v\_%') and exists (select 1 from dw_loans where owner_id = me_ and item = case when veh_ then p_item else 'veh_' || substr(p_item, 3) end and ended_at is null and until_ > t_) then raise exception 'lent'; end if;
  if (veh_ or p_item like 'v\_%' or p_item like 'w\_%') and dw_has(p_to, p_item) then raise exception 'has'; end if;
  if (select count(*) from dw_gifts where from_id = me_ and at >= dw_day()::timestamp at time zone 'Asia/Bangkok') >= 300 then raise exception 'limit'; end if;
  if (select count(*) from dw_gifts where to_id = p_to and taken_at is null) >= 200 then raise exception 'full'; end if;
  -- от одного человека не больше 40 непринятых: иначе один дачник забьёт первые 60 мест почты и закроет подарки остальных
  if (select count(*) from dw_gifts where to_id = p_to and from_id = me_ and taken_at is null) >= 40 then raise exception 'full'; end if;
  insert into dw_gifts (id, from_id, to_id, item, n, at) values (p_id, me_, p_to, p_item, p_n, t_) on conflict (id) do nothing;
  if not found then raise exception 'bad id'; end if;
  if veh_ then
    delete from coin_owned where user_id = me_ and item = p_item;
    if not found then raise exception 'not owned'; end if;
    insert into coin_owned (user_id, item) values (p_to, p_item) on conflict do nothing;
    if not found then raise exception 'has'; end if;
  end if;
  -- уборка: свои полученные подарки старше месяца (раньше нельзя: по ним узнаётся повтор)
  delete from dw_gifts where from_id = me_ and taken_at < t_ - interval '30 days';
  return jsonb_build_object('ok', true, 'cars', dw_cars(me_));
end $$;

/* ---- монеты: перевод с номером, чтобы обрыв связи не отправил их дважды ---- */
create table if not exists dw_pays (id uuid primary key, from_id uuid not null references profiles(id) on delete cascade, to_id uuid not null references profiles(id) on delete cascade, n int not null, at timestamptz not null default now());
alter table dw_pays enable row level security;
revoke all on dw_pays from public, anon, authenticated;
create or replace function dw_pay(p_id uuid, p_to uuid, p_n int) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); g dw_pays;
begin
  if not dw_on() then raise exception 'no access'; end if;
  if p_id is null then raise exception 'bad id'; end if;
  if p_to is null or p_to = me_ or not dw_can_get(p_to) then raise exception 'bad receiver'; end if;
  if p_n is null or p_n < 1 then raise exception 'bad count'; end if;
  perform dw_lock2(me_, p_to);
  select * into g from dw_pays where id = p_id;
  if found then
    if g.from_id = me_ and g.to_id = p_to and g.n = p_n then return jsonb_build_object('ok', true); end if;
    raise exception 'bad id';
  end if;
  insert into dw_pays (id, from_id, to_id, n) values (p_id, me_, p_to, p_n) on conflict (id) do nothing;
  if not found then raise exception 'bad id'; end if;
  perform coin_send(p_to, p_n, 'Dacha World');
  return jsonb_build_object('ok', true);
end $$;
revoke all on function dw_pay(uuid, uuid, int) from public, anon;
grant execute on function dw_pay(uuid, uuid, int) to authenticated;

/* ---- дать транспорт на время ---- */
create or replace function dw_lend(p_to uuid, p_item text, p_min int) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); t_ timestamptz;
begin
  if not dw_on() then raise exception 'no access'; end if;
  if p_to is null or p_to = me_ then raise exception 'bad receiver'; end if;
  if p_item is null or p_item not like 'veh\_%' or p_item like 'veh\_w\_%' or dw_veh_price(p_item) is null then raise exception 'bad item'; end if;
  if p_min is null or p_min < 5 or p_min > 1440 then raise exception 'bad time'; end if;
  perform dw_lock2(me_, p_to);
  t_ := clock_timestamp();
  if not dw_can_get(p_to) then raise exception 'bad receiver'; end if;
  if not exists (select 1 from coin_owned where user_id = me_ and item = p_item)
    and not exists (select 1 from dw_players where user_id = me_ and coalesce(save #>> array['veh', substr(p_item, 5)], '') not in ('', '0', 'false')) then raise exception 'not owned'; end if;
  -- срок вышел, но не закрыто: закрываем, старое убираем
  update dw_loans set ended_at = until_ where owner_id = me_ and ended_at is null and until_ <= t_;
  delete from dw_loans where owner_id = me_ and ended_at < t_ - interval '30 days';
  if exists (select 1 from dw_loans where owner_id = me_ and item = p_item and ended_at is null) then raise exception 'lent'; end if;
  if dw_has(p_to, p_item) or exists (select 1 from dw_loans where to_id = p_to and item = p_item and ended_at is null and until_ > t_) then raise exception 'has'; end if;
  if (select count(*) from dw_loans where owner_id = me_ and ended_at is null) >= 10 then raise exception 'limit'; end if;
  insert into dw_loans (owner_id, to_id, item, until_, at) values (me_, p_to, p_item, t_ + make_interval(mins => p_min), t_);
  return dw_mail();
end $$;

-- вернуть раньше может и хозяин, и тот, кто взял; повтор и чужой номер ничего не меняют
create or replace function dw_unlend(p_id uuid) returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if not dw_on() then raise exception 'no access'; end if;
  update dw_loans set ended_at = least(until_, clock_timestamp()) where id = p_id and ended_at is null and auth.uid() in (owner_id, to_id);
  return dw_mail();
end $$;

revoke all on function dw_lock2(uuid, uuid), dw_can_get(uuid), dw_has(uuid, text) from public, anon, authenticated;
revoke all on function dw_give(uuid, uuid, text, int), dw_mail(), dw_mail_ok(uuid[]), dw_lend(uuid, text, int), dw_unlend(uuid) from public, anon;
grant execute on function dw_give(uuid, uuid, text, int), dw_mail(), dw_mail_ok(uuid[]), dw_lend(uuid, text, int), dw_unlend(uuid) to authenticated;

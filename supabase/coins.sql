-- 14.12.2026: DACHA Coins вместо баланса в батах (владелец: «убери кошелёк дачи, сделай Dacha Coins, привязанные к уровню»).
--
-- Как считаются монеты (ничего не копится отдельно — всё выводится из уже записанного, поэтому не разъезжается):
--   баланс = (XP сейчас − XP в день запуска)            1 XP = 1 монета, XP при этом не тратится, уровень остаётся
--          + премии за уровни после запуска             25 × номер каждого нового уровня
--          + 100 за каждую ачивку после запуска
--          + сумма coin_tx                              стартовые, переводы, покупки, призы месяца, правки владельца
-- Стартовые (решение владельца 14.12): половина XP за участие за последнюю неделю (08.12–14.12).

create table if not exists public.coin_base (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  xp0 int not null default 0,
  lvl0 int not null default 1,
  created_at timestamptz not null default now()
);
create table if not exists public.coin_tx (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  amount int not null,
  kind text not null check (kind in ('start', 'gift_in', 'gift_out', 'buy', 'prize', 'adjust', 'bonus')),
  peer_id uuid references public.profiles(id) on delete set null,
  item text,
  note text,
  created_at timestamptz not null default now()
);
create index if not exists coin_tx_user on public.coin_tx (user_id, created_at desc);
create unique index if not exists coin_tx_prize_once on public.coin_tx (user_id, note) where kind = 'prize';
create table if not exists public.coin_owned (
  user_id uuid not null references public.profiles(id) on delete cascade,
  item text not null,
  created_at timestamptz not null default now(),
  primary key (user_id, item)
);
alter table public.profiles add column if not exists coin_frame text, add column if not exists coin_title text;

alter table public.coin_base enable row level security;
alter table public.coin_tx enable row level security;
alter table public.coin_owned enable row level security;
revoke all on public.coin_base, public.coin_tx, public.coin_owned from anon, authenticated, public;
grant select on public.coin_tx, public.coin_owned to authenticated;
drop policy if exists coin_tx_own on public.coin_tx;
create policy coin_tx_own on public.coin_tx for select to authenticated using (user_id = auth.uid() or public.can_grant_premium());
drop policy if exists coin_owned_own on public.coin_owned;
create policy coin_owned_own on public.coin_owned for select to authenticated using (user_id = auth.uid());

-- уровень по XP — та же формула, что в приложении (wLevel)
create or replace function public.coin_lvl(xp int) returns int language sql immutable as $$
  select greatest(1, floor((1 + sqrt(1 + 4.0 * greatest(xp, 0) / 50)) / 2)::int)
$$;

-- цены магазина (одно место; приложение показывает те же цифры из coin_shop())
create or replace function public.coin_price(item text) returns int language sql immutable as $$
  select case item
    when 'premium' then 1500
    when 'tomato5' then 30 when 'tomato10' then 55 when 'tomato30' then 150
    when 'frame_gold' then 400 when 'frame_fire' then 600 when 'frame_ice' then 600
    when 'frame_neon' then 800 when 'frame_noir' then 800 when 'frame_rainbow' then 1200
    when 'title_don' then 500 when 'title_sheriff' then 400 when 'title_doc' then 400 when 'title_soul' then 300
    when 'title_late' then 250 when 'title_dark' then 350 when 'title_king' then 700 when 'title_luck' then 300
  end
$$;
create or replace function public.coin_shop() returns jsonb language sql immutable as $$
  select jsonb_agg(jsonb_build_object('item', k, 'price', public.coin_price(k)))
  from unnest(array['premium', 'tomato5', 'tomato10', 'tomato30', 'frame_gold', 'frame_fire', 'frame_ice', 'frame_neon', 'frame_noir', 'frame_rainbow',
                    'title_don', 'title_sheriff', 'title_doc', 'title_soul', 'title_late', 'title_dark', 'title_king', 'title_luck']) k
$$;

-- состояние монет человека; внутренняя (без проверки, кто спрашивает)
create or replace function public.coin_state(u uuid) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare b coin_base; xp int; lv int; xp_part int; lvl_part int; ach int; txs int;
begin
  select * into b from coin_base where user_id = u;
  if not found then b.xp0 := 0; b.lvl0 := 1; b.created_at := now(); end if;
  xp := coalesce(dacha_xp(u), 0); lv := coin_lvl(xp);
  xp_part := greatest(0, xp - b.xp0);
  lvl_part := case when lv > b.lvl0 then 25 * (lv * (lv + 1) / 2 - b.lvl0 * (b.lvl0 + 1) / 2) else 0 end;
  select 100 * count(*) into ach from user_achievements where user_id = u and awarded_at >= b.created_at;
  select coalesce(sum(amount), 0) into txs from coin_tx where user_id = u;
  return jsonb_build_object('balance', xp_part + lvl_part + ach + txs, 'xp', xp, 'lvl', lv, 'xp_part', xp_part, 'lvl_part', lvl_part,
    'ach_part', ach, 'tx_part', txs, 'since', b.created_at);
end $$;
revoke all on function public.coin_state(uuid) from public, anon, authenticated;

-- мои монеты (или любого — для владельца)
create or replace function public.coin_my(u uuid default null) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare who uuid := coalesce(u, auth.uid()); pr profiles;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if who <> auth.uid() and not can_grant_premium() then raise exception 'not allowed'; end if;
  select * into pr from profiles where id = who;
  return coin_state(who) || jsonb_build_object('frame', pr.coin_frame, 'title', pr.coin_title, 'tomatoes', pr.tomatoes,
    'owned', coalesce((select jsonb_agg(item) from coin_owned where user_id = who), '[]'));
end $$;

-- перевод монет: без ограничений по сумме и уровню (решение владельца 14.12), только свои и только живому дачнику
create or replace function public.coin_send(to_ uuid, amount int, note text default null) returns uuid language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); bal int; rid uuid;
begin
  if me_ is null then raise exception 'login'; end if;
  if amount is null or amount < 1 or amount > 10000000 then raise exception 'bad amount'; end if;
  if to_ is null or to_ = me_ then raise exception 'bad receiver'; end if;
  if not exists (select 1 from profiles where id = to_ and tg_id is not null) then raise exception 'bad receiver'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || me_::text));
  bal := (coin_state(me_)->>'balance')::int;
  if bal < amount then raise exception 'not enough coins'; end if;
  note := nullif(left(trim(coalesce(note, '')), 80), '');
  insert into coin_tx (user_id, amount, kind, peer_id, note) values (me_, -amount, 'gift_out', to_, note);
  insert into coin_tx (user_id, amount, kind, peer_id, note) values (to_, amount, 'gift_in', me_, note) returning id into rid;
  return rid;
end $$;

-- покупка в магазине; премиум можно подарить другому (to_)
create or replace function public.coin_buy(item text, to_ uuid default null) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); price int := coin_price(item); bal int; who uuid := coalesce(to_, auth.uid()); n int;
begin
  if me_ is null then raise exception 'login'; end if;
  if price is null then raise exception 'no such item'; end if;
  if who <> me_ and item <> 'premium' then raise exception 'gift only premium'; end if;
  if who <> me_ and not exists (select 1 from profiles where id = who and tg_id is not null) then raise exception 'bad receiver'; end if;
  if (item like 'frame_%' or item like 'title_%') and exists (select 1 from coin_owned o where o.user_id = me_ and o.item = coin_buy.item) then raise exception 'already owned'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || me_::text));
  bal := (coin_state(me_)->>'balance')::int;
  if bal < price then raise exception 'not enough coins'; end if;
  insert into coin_tx (user_id, amount, kind, peer_id, item) values (me_, -price, 'buy', case when who <> me_ then who end, item);
  if item = 'premium' then
    update profiles set premium_until = case when premium_until = 'infinity' then premium_until
        else greatest(coalesce(premium_until, now()), now()) + interval '1 month' end, tomatoes = tomatoes + 50
      where id = who;
  elsif item like 'tomato%' then
    n := substr(item, 7)::int;
    update profiles set tomatoes = tomatoes + n where id = me_;
  else
    insert into coin_owned (user_id, item) values (me_, item) on conflict do nothing;
    if item like 'frame_%' then update profiles set coin_frame = item where id = me_; else update profiles set coin_title = item where id = me_; end if;
  end if;
  return coin_my(null);
end $$;

-- надеть/снять купленное (null — снять)
create or replace function public.coin_wear(kind text, item text) returns void language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid();
begin
  if me_ is null then raise exception 'login'; end if;
  if item is not null and not exists (select 1 from coin_owned o where o.user_id = me_ and o.item = coin_wear.item and o.item like kind || '_%') then raise exception 'not owned'; end if;
  if kind = 'frame' then update profiles set coin_frame = item where id = me_;
  elsif kind = 'title' then update profiles set coin_title = item where id = me_;
  else raise exception 'bad kind'; end if;
end $$;

-- история: мои движения монет (переводы, покупки, призы)
create or replace function public.coin_history() returns table(id uuid, amount int, kind text, item text, note text, created_at timestamptz, peer_id uuid, peer_nick text)
language sql stable security definer set search_path = public as $$
  select t.id, t.amount, t.kind, t.item, t.note, t.created_at, t.peer_id, p.nick
  from coin_tx t left join profiles p on p.id = t.peer_id
  where t.user_id = auth.uid() order by t.created_at desc limit 200
$$;

-- правка владельцем (+/−), видна человеку в истории
create or replace function public.coin_adjust(u uuid, amount int, note text default null) returns void language plpgsql security definer set search_path = public as $$
begin
  if not can_grant_premium() then raise exception 'only tivishka'; end if;
  if amount is null or amount = 0 or abs(amount) > 10000000 then raise exception 'bad amount'; end if;
  insert into coin_tx (user_id, amount, kind, note) values (u, amount, 'adjust', nullif(left(trim(coalesce(note, '')), 80), ''));
end $$;

-- призы месяца: топ-3 каждого рейтинга (мафия, волейбол, футбол, Бункерные, бильярд) — 300 / 200 / 100. Повторный вызов ничего не дублирует.
create or replace function public.coin_month_prizes(m date default (date_trunc('month', (now() at time zone 'Asia/Bangkok')::date) - interval '1 month')::date)
returns int language plpgsql security definer set search_path = public as $$
declare g text; r record; k int; n int := 0; title text;
begin
  if auth.uid() is not null and not can_grant_premium() then raise exception 'only tivishka'; end if;
  m := date_trunc('month', m)::date;
  k := 0;
  for r in select x.id from month_board(m) x where x.games > 0 order by x.wins desc, x.games desc limit 3 loop
    k := k + 1;
    insert into coin_tx (user_id, amount, kind, note) values (r.id, case k when 1 then 300 when 2 then 200 else 100 end, 'prize',
      'Мафия · ' || k || ' место · ' || to_char(m, 'MM.YYYY')) on conflict do nothing;
    n := n + 1;
  end loop;
  foreach g in array array['volley', 'foot', 'bunker', 'pool'] loop
    title := case g when 'volley' then 'Волейбол' when 'foot' then 'Футбол' when 'bunker' then 'Бункерные' else 'Бильярд' end;
    k := 0;
    for r in select x.id from sport_board(g, m) x where x.games > 0 order by x.wins desc, x.games desc limit 3 loop
      k := k + 1;
      insert into coin_tx (user_id, amount, kind, note) values (r.id, case k when 1 then 300 when 2 then 200 else 100 end, 'prize',
        title || ' · ' || k || ' место · ' || to_char(m, 'MM.YYYY')) on conflict do nothing;
      n := n + 1;
    end loop;
  end loop;
  return n;
end $$;
revoke all on function public.coin_month_prizes(date) from public, anon;

grant execute on function public.coin_my(uuid), public.coin_send(uuid, int, text), public.coin_buy(text, uuid), public.coin_wear(text, text),
  public.coin_history(), public.coin_adjust(uuid, int, text), public.coin_shop(), public.coin_price(text), public.coin_lvl(int) to authenticated;
revoke execute on function public.coin_my(uuid), public.coin_send(uuid, int, text), public.coin_buy(text, uuid), public.coin_wear(text, text),
  public.coin_history(), public.coin_adjust(uuid, int, text) from anon;

-- премиум за деньги (через «Запросы») больше не кладёт +200 ฿ на баланс — баланса нет; вместо них +200 монет
create or replace function public.premium_extend(u uuid) returns void language plpgsql security definer set search_path = public as $$
begin
  update profiles set premium_until = case
      when premium_until = 'infinity' then premium_until
      else greatest(coalesce(premium_until, now()), now()) + interval '1 month' end,
    tomatoes = tomatoes + 50
  where id = u;
  insert into coin_tx (user_id, amount, kind, note) values (u, 200, 'bonus', 'Бонус PREMIUM');
end $$;

-- 1-го числа в 07:10 по Пхукету (00:10 UTC) — призы за прошлый месяц
select cron.unschedule('dacha-coin-prizes') where exists (select 1 from cron.job where jobname = 'dacha-coin-prizes');
select cron.schedule('dacha-coin-prizes', '10 0 1 * *', $$select public.coin_month_prizes()$$);

-- 30.12 (вечер) Дачи и рейтинг по монетам. У ивента есть своя дача, у человека — дача, в которой он сейчас; «Общий» рейтинг — монеты, заработанные за месяц.
alter table so_ev add column if not exists dacha text;
create table if not exists so_dacha (user_id uuid primary key references profiles(id) on delete cascade, dacha text not null, updated_at timestamptz not null default now());
alter table so_dacha enable row level security; revoke all on so_dacha from anon, authenticated;
create or replace function so_dacha_ok(k text) returns boolean language sql immutable set search_path to 'public' as $$ select coalesce(k in ('phuket', 'danang', 'bali', 'moscow', 'spb'), false) $$;
create or replace function so_dacha_set(p_k text) returns void language plpgsql security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if; if not so_dacha_ok(p_k) then raise exception 'bad dacha'; end if;
  insert into so_dacha (user_id, dacha) values (auth.uid(), p_k) on conflict (user_id) do update set dacha = excluded.dacha, updated_at = now();
  -- последний выбор главнее: сменил дачу, и названный раньше город больше не про «где я сейчас»
  delete from so_city where user_id = auth.uid(); end $$;

-- создание и правка ивента: прежнее действие плюс дача. Если дача не пришла, остаётся та, что была
create or replace function so_ev_put(p_id uuid, p jsonb) returns uuid language plpgsql security definer set search_path to 'public' as $$
declare i uuid := p_id; d0 date := (select day from cevents where id = p_id); dl int; pl uuid := case when p ->> 'place_id' ~ '^[0-9a-f-]{36}$' then (select id from places where id = (p ->> 'place_id')::uuid) end;
begin if not so_on() then raise exception 'closed'; end if; if length(p::text) > 12000 then raise exception 'check: слишком много текста'; end if;
  if i is null then i := create_cevent(p ->> 'title', p ->> 'emoji', p ->> 'text', (p ->> 'day')::date, (p ->> 'time')::time, coalesce((p ->> 'weekly')::boolean, false), pl, left(p ->> 'place', 80), coalesce((p ->> 'price')::int, 0), coalesce(p -> 'links', '[]'), coalesce(p ->> 'kind', 'event'));
  else perform edit_cevent(i, p ->> 'title', p ->> 'emoji', p ->> 'text', (p ->> 'day')::date, (p ->> 'time')::time, coalesce((p ->> 'weekly')::boolean, false), pl, left(p ->> 'place', 80), coalesce((p ->> 'price')::int, 0), coalesce(p -> 'links', '[]'), coalesce(p ->> 'kind', 'event')); end if;
  -- перенесли день: «беру» едет вместе с записями
  if d0 is not null then dl := (select day from cevents where id = i) - d0; if dl <> 0 then if (select c.weekly from cevents c where c.id = so_ev_put.p_id) then delete from so_ev_take t where t.event_id = p_id; else update so_ev_take t set day = t.day + dl where t.event_id = p_id; end if; end if; end if;
  perform so_ev_extra(i, p); if so_dacha_ok(p ->> 'dacha') then update so_ev set dacha = p ->> 'dacha' where event_id = i; end if; return i; end $$;

create or replace function so_world() returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if;
  return jsonb_build_object(
    'ev', (select coalesce(jsonb_object_agg(e.event_id, jsonb_strip_nulls(jsonb_build_object('look', e.look, 'online', e.online, 'la', e.la, 'ln', e.ln, 'city', e.city, 'tz', e.tz, 'cap', e.cap, 'min', e.min_, 'need', e.need, 'dacha', e.dacha))), '{}') from so_ev e join cevents c on c.id = e.event_id where (c.status = 'approved' and (c.weekly or c.day >= bkk_today() - 40)) or (c.created_by = auth.uid() or coalesce(can_grant_premium(), false)) and c.status <> 'removed'),
    'take', (select coalesce(jsonb_agg(jsonb_build_object('e', event_id, 'd', day, 'i', i, 'u', user_id)), '[]') from so_ev_take where day >= bkk_today() - 1),
    'city', (select coalesce(jsonb_agg(jsonb_build_object('u', c.user_id, 'n', c.city, 'cc', c.cc, 'la', c.la, 'ln', c.ln)), '[]') from so_city c join profiles p on p.id = c.user_id where not coalesce(p.locked, false)),
    'dacha', (select dacha from so_dacha where user_id = auth.uid()),
    'dof', (select coalesce(jsonb_object_agg(d.user_id, d.dacha), '{}') from so_dacha d join profiles p on p.id = d.user_id where d.dacha <> 'phuket' and not coalesce(p.locked, false))); end $$;

-- ===== «Общий» рейтинг: монеты, заработанные за месяц =====
-- Заработано = монеты за игры, ивенты, уровни, достижения и World. Подарки, переводы, стартовые, призы и покупки не считаются.
-- so_earn — готовые числа на всех, обновляются не чаще раза в 5 минут; so_earn_m — сколько было заработано к началу месяца.
create table if not exists so_earn (user_id uuid primary key references profiles(id) on delete cascade, e int not null, lvl int not null, at timestamptz not null default now());
create table if not exists so_earn_m (month date not null, user_id uuid not null references profiles(id) on delete cascade, e int not null, primary key (month, user_id));
alter table so_earn enable row level security; alter table so_earn_m enable row level security; revoke all on so_earn, so_earn_m from public, anon, authenticated;
alter table so_earn add column if not exists xp int not null default 0;
create or replace function so_earn_run(p_force boolean default false) returns void language plpgsql security definer set search_path to 'public' as $$
declare m date := date_trunc('month', bkk_today())::date;
begin
  if not p_force and exists (select 1 from so_earn where at > now() - interval '5 minutes') and (m <= '2026-12-01' or exists (select 1 from so_earn_m where month = m)) then return; end if;
  if not pg_try_advisory_xact_lock(hashtext('so_earn')) then return; end if;
  insert into so_earn as s (user_id, e, lvl, xp, at)
    select p.id, greatest(0, (c.j ->> 'xp_part')::int + (c.j ->> 'lvl_part')::int + (c.j ->> 'ach_part')::int + coalesce((select sum(amount) from coin_tx t where t.user_id = p.id and t.kind = 'world'), 0)
        - coalesce((select sum(greatest(0, b.amount)) from xp_bonus b where b.user_id = p.id and b.at >= (c.j ->> 'since')::timestamptz), 0))::int, (c.j ->> 'lvl')::int, (c.j ->> 'xp')::int, now()
      from profiles p, lateral (select coin_state(p.id) j) c where p.tg_id is not null and not coalesce(p.locked, false)
    on conflict (user_id) do update set e = excluded.e, lvl = excluded.lvl, xp = excluded.xp, at = excluded.at;
  -- начался новый месяц: запоминаем, с чего он начался. Монеты появились в декабре 2026, поэтому декабрь считается с нуля
  if m > '2026-12-01' and not exists (select 1 from so_earn_m where month = m) then insert into so_earn_m (month, user_id, e) select m, user_id, e from so_earn on conflict do nothing; end if;
end $$;
create or replace function so_earn_of(m date) returns table(u uuid, p int, l int) language sql stable security definer set search_path to 'public' as $$
  select s.user_id, greatest(0, case when (date_trunc('month', m) + interval '1 month')::date > bkk_today() then s.e else coalesce(b.e, 0) end - coalesce(a.e, 0))::int, s.lvl
  from so_earn s join profiles q on q.id = s.user_id and q.tg_id is not null and not coalesce(q.locked, false)
    left join so_earn_m a on a.user_id = s.user_id and a.month = date_trunc('month', m)::date left join so_earn_m b on b.user_id = s.user_id and b.month = (date_trunc('month', m) + interval '1 month')::date $$;

drop function if exists so_rank(date);
create or replace function so_rank(p_m date default null) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare t date := bkk_today(); m date := date_trunc('month', coalesce(p_m, bkk_today()))::date;
begin
  if not so_on() then raise exception 'closed'; end if;
  if m > t or m < '2026-12-01' then raise exception 'bad month'; end if;
  perform so_earn_run();
  return (with f as (select row_number() over (order by p desc, l desc, u) k, * from so_earn_of(m) where p > 0)
    select jsonb_build_object('m', m, 'now', m = date_trunc('month', t)::date, 'left', greatest(0, extract(epoch from ((m + interval '1 month') at time zone 'Asia/Bangkok') - now()))::int,
      'list', (select coalesce(jsonb_agg(jsonb_build_object('u', u, 'p', p, 'l', l) order by k), '[]') from f where k <= 50 or u = auth.uid()),
      'me', jsonb_build_object('k', (select k from f where u = auth.uid()), 'sum', coalesce((select p from f where u = auth.uid()), 0)),
      'prize', case when m = date_trunc('month', t)::date or exists (select 1 from so_paid where month = m) then (select jsonb_agg(so_place_prize(k) order by k) from generate_series(1, 10) k) else '[]'::jsonb end,
      'steps', (select jsonb_agg(jsonb_build_object('n', n, 'c', so_step_prize(n), 'got', exists (select 1 from coin_tx where user_id = auth.uid() and kind = 'prize' and note = 'Копилка месяца, ' || n || ' монет, ' || to_char(m, 'MM.YYYY'))) order by n) from unnest(array[100, 300, 700, 1500, 3000]) n)));
end $$;
create or replace function so_claim(p_n int) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare m date := date_trunc('month', bkk_today())::date; c int := so_step_prize(p_n); s int;
begin
  if not so_on() then raise exception 'closed'; end if; if c is null then raise exception 'bad step'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || auth.uid()::text)); perform so_earn_run();
  select p into s from so_earn_of(m) where u = auth.uid();
  if coalesce(s, 0) < p_n then raise exception 'too early'; end if;
  insert into coin_tx (user_id, amount, kind, note) values (auth.uid(), c, 'prize', 'Копилка месяца, ' || p_n || ' монет, ' || to_char(m, 'MM.YYYY')) on conflict do nothing;
  return so_rank(null);
end $$;
-- призы за месяц: места 1–10 и незабранные ступени копилки. Один раз за месяц и только когда новая Дача открыта всем
create or replace function so_month_prizes(m date) returns int language plpgsql security definer set search_path to 'public' as $$
declare c int := 0; x int;
begin
  m := date_trunc('month', m)::date;
  if not coalesce((select on_ from app_flags where key = 'soc'), false) or not exists (select 1 from so_opened where date_trunc('month', at at time zone 'Asia/Bangkok')::date <= m) then return 0; end if;
  if bkk_today() < (m + interval '1 month')::date then raise exception 'month is not over'; end if;
  perform so_earn_run(); if not exists (select 1 from so_earn_m where month = (m + interval '1 month')::date) then raise exception 'no snapshot'; end if;
  insert into so_paid (month) values (m) on conflict do nothing; if not found then return 0; end if;
  insert into coin_tx (user_id, amount, kind, note)
    select u, so_place_prize(k::int), 'prize', 'Рейтинг месяца, ' || k || ' место, ' || to_char(m, 'MM.YYYY') from (select u, row_number() over (order by p desc, l desc, u) k from so_earn_of(m) where p > 0) t where k <= 10 on conflict do nothing;
  get diagnostics c = row_count;
  insert into coin_tx (user_id, amount, kind, note)
    select z.u, so_step_prize(q), 'prize', 'Копилка месяца, ' || q || ' монет, ' || to_char(m, 'MM.YYYY') from so_earn_of(m) z, unnest(array[100, 300, 700, 1500, 3000]) q where z.p >= q on conflict do nothing;
  get diagnostics x = row_count; c := c + x; update so_paid set n = c where month = m; return c;
end $$;
drop function if exists so_points(date);
select cron.schedule('dacha-so-earn', '1 17 * * *', $$select public.so_earn_run(true)$$);

do $$ declare f record; begin for f in select p.oid::regprocedure s, p.proname from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname in ('so_dacha_ok', 'so_dacha_set', 'so_ev_put', 'so_world', 'so_earn_run', 'so_earn_of', 'so_rank', 'so_claim', 'so_month_prizes') loop
  execute format('revoke all on function %s from public, anon, authenticated', f.s); if f.proname in ('so_dacha_set', 'so_ev_put', 'so_world', 'so_rank', 'so_claim') then execute format('grant execute on function %s to authenticated', f.s); end if; end loop; end $$;

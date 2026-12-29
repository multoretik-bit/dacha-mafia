-- 30.12.2026: рейтинг месяца с монетами за места и магазин новой Дачи. Пока доступно только через so_on() (владелец).
-- Очки «Живьём»: встреча 50, каждая победа 10, провести встречу 50 (мафия считается вечерами, а не партиями).
-- Очки «Онлайн»: монеты, собранные в World (сервер даёт не больше 200 в день), и настольные игры: партия 10, победа ещё 20, не больше 100 в день.
-- 30.12, после проверки: встречи дачников считаются по отметке организатора «Кто был» (не больше одной в день), World даёт в рейтинг до 100 очков в день,
-- игры на компанию тоже считаются, с одними и теми же людьми не больше двух партий в день, мгновенные партии не считаются, «Бункерные» только живьём.
create table if not exists public.so_visit_days (event_id uuid not null references public.cevents(id) on delete cascade, day date not null, by_ uuid, at timestamptz not null default now(), primary key (event_id, day));
create table if not exists public.so_visits (event_id uuid not null, day date not null, user_id uuid not null references public.profiles(id) on delete cascade, primary key (event_id, day, user_id), foreign key (event_id, day) references public.so_visit_days on delete cascade);
create table if not exists public.so_opened (one boolean primary key default true check (one), at timestamptz not null default now());
create table if not exists public.so_paid (month date primary key, at timestamptz not null default now(), n int);
alter table public.so_visit_days enable row level security; alter table public.so_visits enable row level security; alter table public.so_opened enable row level security; alter table public.so_paid enable row level security;
revoke all on public.so_visit_days, public.so_visits, public.so_opened, public.so_paid from public, anon, authenticated;
create or replace function public.so_points(m date) returns table(u uuid, off_ int, on_ int, meets int, wins int, led int, world int, games int)
language sql stable security definer set search_path = public as $$
  with a as (select date_trunc('month', m)::date d0, (date_trunc('month', m) + interval '1 month')::date d1),
  g as (select id, host_id, winner, ((created_at at time zone 'Asia/Bangkok') - interval '6 hours')::date d from games, a where status = 'finished' and game_month(created_at) = a.d0),
  sh as (select w.*, (w.updated_at at time zone 'Asia/Bangkok')::date d from world_games w, a where w.kind = 'shron' and w.status = 'done' and w.result = 'final' and w.state->>'ended' is null and w.state->>'mode' = 'live' and xp_real_table(w)
    and (w.updated_at at time zone 'Asia/Bangkok')::date >= a.d0 and (w.updated_at at time zone 'Asia/Bangkok')::date < a.d1),
  live as (
    select s.user_id u, 'm' || g.d k, count(distinct g.id) filter (where g.winner = s.team) w, 0 h from seats s join g on g.id = s.game_id where s.user_id is not null group by 1, 2
    union all select host_id, 'mh' || d, 0, 1 from g where host_id is not null group by host_id, d
    union all select r.user_id, 's' || e.id, coalesce(sum(r.wins), 0), 0 from sport_results r join sport_events e on e.id = r.event_id, a where e.status <> 'removed' and e.day >= a.d0 and e.day < a.d1 group by 1, 2
    union all select ss.user_id, 'sh' || e.id, 0, 1 from sport_signups ss join sport_events e on e.id = ss.event_id, a where ss.role = 'host' and e.status <> 'removed' and e.day >= a.d0 and e.day < a.d1 and exists (select 1 from sport_results r where r.event_id = e.id) group by 1, 2
    union all select p, 'b' || sh.d, sum(case when (sh.state->'alive') ? p::text then 1 else 0 end), 0 from sh, unnest(sh.players) p where sh.lobby->>p::text = 'in' and not sh_is_bot(sh.state, p) and p::text is distinct from sh.state->>'narrator' group by 1, 2
    union all select (sh.state->>'host')::uuid, 'bh' || sh.d, 0, 1 from sh where sh.state->>'host' ~ '^[0-9a-f-]{36}$' group by 1, 2
    union all select v.user_id, 'c' || v.day, 0, 0 from so_visits v join cevents e on e.id = v.event_id, a where e.status = 'approved' and v.day >= a.d0 and v.day < a.d1 group by 1, 2
    union all select e.created_by, 'ch' || e.id || date_trunc('week', v.day), 0, 1 from cevents e join so_visits v on v.event_id = e.id, a where e.status = 'approved' and v.day >= a.d0 and v.day < a.d1 and v.user_id <> e.created_by group by e.created_by, e.id, date_trunc('week', v.day) having count(distinct v.user_id) >= 3),
  l as (select u, count(*) filter (where h = 0) meets, sum(w) wins, sum(h) led from live where u is not null group by u),
  w as (select user_id u, sum(least(100, got)) c from dw_earn_day, a where day >= a.d0 and day < a.d1 group by 1),
  t as (select x.id, x.kind, x.state, x.winner, x.updated_at, (x.updated_at at time zone 'Asia/Bangkok')::date d, (select array_agg(distinct q order by q) from unnest(case when coalesce(array_length(x.players, 1), 0) > 0 then x.players else array[x.a, x.b] end) q where q is not null) pl
    from world_games x, a where x.status = 'done' and x.kind <> 'shron' and x.updated_at - x.created_at >= interval '60 seconds' and x.ver >= 6 and (x.updated_at at time zone 'Asia/Bangkok')::date >= a.d0 and (x.updated_at at time zone 'Asia/Bangkok')::date < a.d1),
  tt as (select t.*, row_number() over (partition by d, pl order by updated_at) rn from t where array_length(pl, 1) >= 2),
  o as (select u, sum(least(100, p)) c, sum(n) n from (select q u, d, count(*) n, sum(10 + case when case when kind = 'durak' then state->>'loser' is not null and state->>'loser' <> q::text when kind = 'sea2' then state->'teams'->>q::text = state->>'wt' else winner = q end then 20 else 0 end) p
    from tt, unnest(pl) q where rn <= 2 group by 1, 2) z group by u)
  select p.id, coalesce(l.meets, 0)::int * 50 + coalesce(l.wins, 0)::int * 10 + coalesce(l.led, 0)::int * 50, (coalesce(w.c, 0) + coalesce(o.c, 0))::int,
    coalesce(l.meets, 0)::int, coalesce(l.wins, 0)::int, coalesce(l.led, 0)::int, coalesce(w.c, 0)::int, coalesce(o.n, 0)::int
  from profiles p left join l on l.u = p.id left join w on w.u = p.id left join o on o.u = p.id
  where p.tg_id is not null and not coalesce(p.locked, false) and (l.u is not null or w.u is not null or o.u is not null)
$$;
-- «Кто был»: организатор отмечает пришедших на свою встречу (спрашиваем неделю)
create or replace function public.so_who() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare n timestamp := now() at time zone 'Asia/Bangkok';
begin
  if not so_on() then raise exception 'closed'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'day', day, 'title', title, 'u', us) order by day), '[]') from (
    select e.id, c.day, e.title, jsonb_agg(c.user_id order by c.created_at) us from cevents e join csignups c on c.event_id = e.id
    where e.created_by = auth.uid() and e.status = 'approved' and c.user_id <> e.created_by and c.day >= n::date - 7 and c.day + e.start_time <= n and not exists (select 1 from so_visit_days v where v.event_id = e.id and v.day = c.day)
    group by e.id, c.day, e.title) t);
end $$;
create or replace function public.so_came(p_id uuid, p_day date, p_u uuid[]) returns jsonb language plpgsql security definer set search_path = public as $$
declare e cevents; n timestamp := now() at time zone 'Asia/Bangkok';
begin
  if not so_on() then raise exception 'closed'; end if; select * into e from cevents where id = p_id;
  if not found or e.status <> 'approved' or e.created_by is distinct from auth.uid() then raise exception 'not yours'; end if;
  if p_day < n::date - 7 or p_day + e.start_time > n then raise exception 'bad day'; end if;
  insert into so_visit_days (event_id, day, by_) values (p_id, p_day, auth.uid()) on conflict do nothing; if not found then return so_who(); end if;
  insert into so_visits (event_id, day, user_id) select p_id, p_day, c.user_id from csignups c where c.event_id = p_id and c.day = p_day and c.user_id = any(coalesce(p_u, '{}')) on conflict do nothing;
  if found then insert into so_visits (event_id, day, user_id) values (p_id, p_day, auth.uid()) on conflict do nothing; end if;
  return so_who();
end $$;
create or replace function public.so_place_prize(k int) returns int language sql immutable set search_path = public as $$ select case when k = 1 then 500 when k = 2 then 300 when k = 3 then 200 when k <= 5 then 100 when k <= 10 then 50 else 0 end $$;
-- копилка месяца: очки обоих рейтингов вместе, каждую ступень забирают один раз
create or replace function public.so_step_prize(n int) returns int language sql immutable set search_path = public as $$ select case n when 100 then 20 when 300 then 50 when 700 then 100 when 1500 then 200 when 3000 then 400 end $$;

create or replace function public.so_rank(p_m date default null) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare t date := ((now() at time zone 'Asia/Bangkok') - interval '6 hours')::date; m date := date_trunc('month', coalesce(p_m, t))::date;
begin
  if not so_on() then raise exception 'closed'; end if;
  if m > t or m < '2026-10-01' then raise exception 'bad month'; end if;
  return (with s as (select * from so_points(m)),
    f as (select row_number() over (order by off_ desc, wins desc, meets desc, u) k, * from s where off_ > 0), o as (select row_number() over (order by on_ desc, games desc, u) k, * from s where on_ > 0)
    select jsonb_build_object('m', m, 'now', m = date_trunc('month', t)::date, 'left', greatest(0, extract(epoch from (((m + interval '1 month') + interval '6 hours') at time zone 'Asia/Bangkok') - now()))::int,
      'off', (select coalesce(jsonb_agg(jsonb_build_object('u', u, 'p', off_, 'n', meets, 'w', wins, 'h', led) order by k), '[]') from f where k <= 50 or u = auth.uid()),
      'on', (select coalesce(jsonb_agg(jsonb_build_object('u', u, 'p', on_, 'c', world, 'n', games) order by k), '[]') from o where k <= 50 or u = auth.uid()),
      'me', jsonb_build_object('off', (select k from f where u = auth.uid()), 'on', (select k from o where u = auth.uid()), 'sum', coalesce((select off_ + on_ from s where u = auth.uid()), 0)),
      'prize', case when m = date_trunc('month', t)::date or exists (select 1 from so_paid where month = m) then (select jsonb_agg(so_place_prize(k) order by k) from generate_series(1, 10) k) else '[]'::jsonb end,
      'steps', (select jsonb_agg(jsonb_build_object('n', n, 'c', so_step_prize(n), 'got', exists (select 1 from coin_tx where user_id = auth.uid() and kind = 'prize' and note = 'Копилка месяца, ' || n || ' очков, ' || to_char(m, 'MM.YYYY'))) order by n) from unnest(array[100, 300, 700, 1500, 3000]) n)));
end $$;
create or replace function public.so_claim(p_n int) returns jsonb language plpgsql security definer set search_path = public as $$
declare m date := date_trunc('month', (now() at time zone 'Asia/Bangkok') - interval '6 hours')::date; c int := so_step_prize(p_n); s int;
begin
  if not so_on() then raise exception 'closed'; end if; if c is null then raise exception 'bad step'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || auth.uid()::text));
  select off_ + on_ into s from so_points(m) where u = auth.uid();
  if coalesce(s, 0) < p_n then raise exception 'too early'; end if;
  insert into coin_tx (user_id, amount, kind, note) values (auth.uid(), c, 'prize', 'Копилка месяца, ' || p_n || ' очков, ' || to_char(m, 'MM.YYYY')) on conflict do nothing;
  return so_rank(null);
end $$;
-- призы за места: оба рейтинга, места 1–10, и незабранные ступени копилки. Платит один раз за месяц и только когда новая Дача открыта всем (so_open).
create or replace function public.so_month_prizes(m date) returns int language plpgsql security definer set search_path = public as $$
declare c int := 0; x int;
begin
  m := date_trunc('month', m)::date;
  if not coalesce((select on_ from app_flags where key = 'soc'), false) or not exists (select 1 from so_opened where date_trunc('month', at at time zone 'Asia/Bangkok')::date <= m) then return 0; end if;
  if now() at time zone 'Asia/Bangkok' < (m + interval '1 month') + interval '6 hours' then raise exception 'month is not over'; end if;
  insert into so_paid (month) values (m) on conflict do nothing; if not found then return 0; end if;
  insert into coin_tx (user_id, amount, kind, note)
    select u, so_place_prize(k::int), 'prize', 'Рейтинг «Живьём», ' || k || ' место, ' || to_char(m, 'MM.YYYY') from (select u, row_number() over (order by off_ desc, wins desc, meets desc, u) k from so_points(m) where off_ > 0) t where k <= 10 on conflict do nothing;
  get diagnostics c = row_count;
  insert into coin_tx (user_id, amount, kind, note)
    select u, so_place_prize(k::int), 'prize', 'Рейтинг «Онлайн», ' || k || ' место, ' || to_char(m, 'MM.YYYY') from (select u, row_number() over (order by on_ desc, games desc, u) k from so_points(m) where on_ > 0) t where k <= 10 on conflict do nothing;
  get diagnostics x = row_count; c := c + x;
  insert into coin_tx (user_id, amount, kind, note)
    select p.u, so_step_prize(q), 'prize', 'Копилка месяца, ' || q || ' очков, ' || to_char(m, 'MM.YYYY') from so_points(m) p, unnest(array[100, 300, 700, 1500, 3000]) q where p.off_ + p.on_ >= q on conflict do nothing;
  get diagnostics x = row_count; c := c + x; update so_paid set n = c where month = m; return c;
end $$;
-- открыть новую Дачу всем или закрыть: ставит флаг и запоминает, с какого месяца платить призы. Только из базы.
create or replace function public.so_open(p_on boolean) returns void language sql security definer set search_path = public as $$
  update app_flags set on_ = p_on where key = 'soc'; insert into so_opened (one) select true where p_on on conflict do nothing $$;
select cron.schedule('dacha-so-prizes', '10 0 2 * *', $$select public.so_month_prizes((date_trunc('month', now() at time zone 'Asia/Bangkok') - interval '1 month')::date)$$);

-- ===== магазин =====
create table if not exists public.so_wear (user_id uuid primary key references public.profiles(id) on delete cascade, cover text, updated_at timestamptz not null default now());
alter table public.so_wear enable row level security; revoke all on public.so_wear from public, anon, authenticated;
create or replace function public.so_price(p_item text) returns int language sql stable security definer set search_path = public as $$
  select coalesce(case p_item
    when 'cover_sea' then 200 when 'cover_sunset' then 250 when 'cover_jungle' then 250 when 'cover_blue' then 300 when 'cover_night' then 400 when 'cover_market' then 450 when 'cover_ny' then 500 when 'cover_gold' then 1500
    when 'frame_palm' then 300 when 'frame_sunset' then 450 when 'frame_mango' then 350 when 'frame_dacha' then 700 when 'frame_pearl' then 900 when 'frame_tiger' then 1000
    when 'title_beach' then 200 when 'title_bbq' then 250 when 'title_owl' then 250 when 'title_moto' then 300 when 'title_jungle' then 300 when 'title_volley' then 400 when 'title_soulp' then 450 when 'title_legend' then 2000 end,
    dw_veh_price(p_item), coin_price(p_item)) $$;
create or replace function public.so_shop() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare i text;
begin
  if not so_on() then raise exception 'closed'; end if;
  return jsonb_build_object(
    'prices', (select jsonb_object_agg(x, so_price(x)) from unnest(array['premium','tomato5','tomato10','tomato30','snow5','snow15','snow50','perk_noads','perk_look','frame_gold','frame_fire','frame_ice','frame_neon','frame_noir','frame_rainbow','title_don','title_sheriff','title_doc','title_soul','title_late','title_dark','title_king','title_luck',
      'phone_banana','phone_coco','phone_wave','phone_flip','phone_tuk','phone_ice','phone_gold','cover_sea','cover_sunset','cover_jungle','cover_blue','cover_night','cover_market','cover_ny','cover_gold','frame_palm','frame_mango','frame_sunset','frame_dacha','frame_pearl','frame_tiger',
      'title_beach','title_bbq','title_owl','title_moto','title_jungle','title_volley','title_soulp','title_legend',
      'veh_bike','veh_monkey','veh_cub','veh_trol','veh_scooter','veh_click','veh_grab','veh_osa','veh_swan','veh_saleng','veh_wc','veh_tub','veh_pcx','veh_golf','veh_sofa','veh_jetski','veh_tuktuk','veh_cross','veh_banana','veh_bigbike','veh_flam','veh_quad','veh_cafe','veh_buggy','veh_boat','veh_chop','veh_jeep','veh_pickup','veh_songthaew','veh_van','veh_samurai','veh_sport','veh_cyber','veh_bus','veh_tank','veh_plane','veh_limo','veh_ufo',
      'veh_w_club','veh_w_slap','veh_w_broom','veh_w_shovel','veh_w_pan','veh_w_disc','veh_w_rake','veh_w_sling','veh_w_volley','veh_w_gloves','veh_w_brolly','veh_w_axe','veh_w_pick','veh_w_bat','veh_w_pine','veh_w_oar','veh_w_chili','veh_w_durian','veh_w_mic','veh_w_spear','veh_w_snow','veh_w_swordf','veh_w_hammer','veh_w_ext','veh_w_fan','veh_w_coco','veh_w_bow','veh_w_blast','veh_w_trident','veh_w_katana','veh_w_saw','veh_w_guitar','veh_w_board','veh_w_neon','veh_w_anchor','veh_w_rocket','veh_w_melon','veh_w_mini','veh_w_gold']) x where so_price(x) is not null and (x not like 'veh%' or dw_on())),
    'own', (select coalesce(jsonb_agg(item), '[]') from coin_owned where user_id = auth.uid()),
    'covers', (select coalesce(jsonb_object_agg(user_id, cover), '{}') from so_wear where cover is not null));
end $$;
create or replace function public.so_buy(p_item text) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); price int := so_price(p_item); bal int;
begin
  if not so_on() then raise exception 'closed'; end if; if price is null or p_item !~ '^(cover|frame|title|veh|phone)_' or (p_item like 'veh%' and not dw_on()) then raise exception 'no such item'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || me_::text));
  if exists (select 1 from coin_owned where user_id = me_ and item = p_item) then raise exception 'already owned'; end if;
  bal := (coin_state(me_) ->> 'balance')::int; if bal < price then raise exception 'not enough coins'; end if;
  insert into coin_tx (user_id, amount, kind, item) values (me_, -price, 'buy', p_item);
  insert into coin_owned (user_id, item) values (me_, p_item);
  if p_item !~ '^veh_' then perform so_put(split_part(p_item, '_', 1), p_item); end if;
  return coin_my(null);
end $$;
create or replace function public.so_put(p_kind text, p_item text) returns void language plpgsql security definer set search_path = public as $$
begin
  if not so_on() then raise exception 'closed'; end if;
  if p_kind = 'cover' then
    if p_item is not null and not (p_item like 'cover\_%' and exists (select 1 from coin_owned where user_id = auth.uid() and item = p_item)) then raise exception 'not owned'; end if;
    insert into so_wear (user_id, cover) values (auth.uid(), p_item) on conflict (user_id) do update set cover = excluded.cover, updated_at = now();
  else perform coin_wear(p_kind, p_item); end if;
end $$;
revoke all on function public.so_points(date), public.so_rank(date), public.so_claim(int), public.so_month_prizes(date), public.so_who(), public.so_came(uuid, date, uuid[]), public.so_open(boolean), public.so_place_prize(int), public.so_step_prize(int), public.so_price(text), public.so_shop(), public.so_buy(text), public.so_put(text, text) from public, anon, authenticated;
grant execute on function public.so_rank(date), public.so_claim(int), public.so_shop(), public.so_buy(text), public.so_put(text, text), public.so_who(), public.so_came(uuid, date, uuid[]) to authenticated;

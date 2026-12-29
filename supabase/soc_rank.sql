-- 30.12.2026: рейтинг месяца с монетами за места и магазин новой Дачи. Пока доступно только через so_on() (владелец).
-- Очки «Живьём»: встреча 50, каждая победа 10, провести встречу 50 (мафия считается вечерами, а не партиями).
-- Очки «Онлайн»: монеты, собранные в World (сервер даёт не больше 200 в день), и настольные игры: партия 10, победа ещё 20, не больше 100 в день.
create or replace function public.so_points(m date) returns table(u uuid, off_ int, on_ int, meets int, wins int, led int, world int, games int)
language sql stable security definer set search_path = public as $$
  with a as (select date_trunc('month', m)::date d0, (date_trunc('month', m) + interval '1 month')::date d1, (now() at time zone 'Asia/Bangkok')::date t),
  g as (select id, host_id, winner, ((created_at at time zone 'Asia/Bangkok') - interval '6 hours')::date d from games, a where status = 'finished' and game_month(created_at) = a.d0),
  live as (
    select s.user_id u, 'm' || g.d k, count(distinct g.id) filter (where g.winner = s.team) w, 0 h from seats s join g on g.id = s.game_id where s.user_id is not null group by 1, 2
    union all select host_id, 'mh' || d, 0, 1 from g where host_id is not null group by host_id, d
    union all select r.user_id, 's' || e.id, coalesce(sum(r.wins), 0), 0 from sport_results r join sport_events e on e.id = r.event_id, a where e.status <> 'removed' and e.day >= a.d0 and e.day < a.d1 group by 1, 2
    union all select ss.user_id, 'sh' || e.id, 0, 1 from sport_signups ss join sport_events e on e.id = ss.event_id, a where ss.role = 'host' and e.status <> 'removed' and e.day >= a.d0 and e.day < a.d1 and exists (select 1 from sport_results r where r.event_id = e.id) group by 1, 2
    union all select x.user_id, 'b' || x.day, sum(x.win), 0 from sh_results() x, a where x.day >= a.d0 and x.day < a.d1 group by 1, 2
    union all select c.user_id, 'c' || c.event_id || c.day, 0, 0 from csignups c join cevents e on e.id = c.event_id, a where e.status = 'approved' and c.day >= a.d0 and c.day < a.d1 and c.day < a.t group by 1, 2
    union all select e.created_by, 'ch' || e.id || c.day, 0, 1 from cevents e join csignups c on c.event_id = e.id, a where e.status = 'approved' and c.day >= a.d0 and c.day < a.d1 and c.day < a.t and c.user_id <> e.created_by group by e.created_by, e.id, c.day having count(*) >= 3),
  l as (select u, count(*) filter (where h = 0) meets, sum(w) wins, sum(h) led from live group by u),
  w as (select user_id u, sum(got) c from dw_earn_day, a where day >= a.d0 and day < a.d1 group by 1),
  o as (select u, sum(least(100, p)) c, sum(n) n from (
      select q u, (x.updated_at at time zone 'Asia/Bangkok')::date d, count(*) n, sum(10 + case when x.winner = q then 20 else 0 end) p
      from world_games x, a, unnest(array[x.a, x.b]) q where x.status = 'done' and x.kind <> 'shron' and q is not null and x.a is not null and x.b is not null and x.a <> x.b
        and (x.updated_at at time zone 'Asia/Bangkok')::date >= a.d0 and (x.updated_at at time zone 'Asia/Bangkok')::date < a.d1 group by 1, 2) t group by u)
  select p.id, coalesce(l.meets, 0)::int * 50 + coalesce(l.wins, 0)::int * 10 + coalesce(l.led, 0)::int * 50, (coalesce(w.c, 0) + coalesce(o.c, 0))::int,
    coalesce(l.meets, 0)::int, coalesce(l.wins, 0)::int, coalesce(l.led, 0)::int, coalesce(w.c, 0)::int, coalesce(o.n, 0)::int
  from profiles p left join l on l.u = p.id left join w on w.u = p.id left join o on o.u = p.id
  where p.tg_id is not null and not coalesce(p.locked, false) and (l.u is not null or w.u is not null or o.u is not null)
$$;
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
      'prize', (select jsonb_agg(so_place_prize(k) order by k) from generate_series(1, 10) k),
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
-- призы за места: оба рейтинга, места 1–10. Работает, только когда новая Дача открыта всем.
create or replace function public.so_month_prizes(m date) returns int language plpgsql security definer set search_path = public as $$
declare n int := 0; x int;
begin
  if auth.uid() is not null and not can_grant_premium() then raise exception 'only tivishka'; end if;
  m := date_trunc('month', m)::date;
  insert into coin_tx (user_id, amount, kind, note)
    select u, so_place_prize(k::int), 'prize', 'Рейтинг «Живьём», ' || k || ' место, ' || to_char(m, 'MM.YYYY') from (select u, row_number() over (order by off_ desc, wins desc, meets desc, u) k from so_points(m) where off_ > 0) t where k <= 10 on conflict do nothing;
  get diagnostics n = row_count;
  insert into coin_tx (user_id, amount, kind, note)
    select u, so_place_prize(k::int), 'prize', 'Рейтинг «Онлайн», ' || k || ' место, ' || to_char(m, 'MM.YYYY') from (select u, row_number() over (order by on_ desc, games desc, u) k from so_points(m) where on_ > 0) t where k <= 10 on conflict do nothing;
  get diagnostics x = row_count; return n + x;
end $$;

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
    'prices', (select jsonb_object_agg(x, so_price(x)) from unnest(array['cover_sea','cover_sunset','cover_jungle','cover_blue','cover_night','cover_market','cover_ny','cover_gold','frame_palm','frame_mango','frame_sunset','frame_dacha','frame_pearl','frame_tiger',
      'title_beach','title_bbq','title_owl','title_moto','title_jungle','title_volley','title_soulp','title_legend',
      'veh_bike','veh_monkey','veh_cub','veh_trol','veh_scooter','veh_click','veh_grab','veh_osa','veh_swan','veh_saleng','veh_wc','veh_tub','veh_pcx','veh_golf','veh_sofa','veh_jetski','veh_tuktuk','veh_cross','veh_banana','veh_bigbike','veh_flam','veh_quad','veh_cafe','veh_buggy','veh_boat','veh_chop','veh_jeep','veh_pickup','veh_songthaew','veh_van','veh_samurai','veh_sport','veh_cyber','veh_bus','veh_tank','veh_plane','veh_limo','veh_ufo',
      'veh_w_club','veh_w_slap','veh_w_broom','veh_w_shovel','veh_w_pan','veh_w_disc','veh_w_rake','veh_w_sling','veh_w_volley','veh_w_gloves','veh_w_brolly','veh_w_axe','veh_w_pick','veh_w_bat','veh_w_pine','veh_w_oar','veh_w_chili','veh_w_durian','veh_w_mic','veh_w_spear','veh_w_snow','veh_w_swordf','veh_w_hammer','veh_w_ext','veh_w_fan','veh_w_coco','veh_w_bow','veh_w_blast','veh_w_trident','veh_w_katana','veh_w_saw','veh_w_guitar','veh_w_board','veh_w_neon','veh_w_anchor','veh_w_rocket','veh_w_melon','veh_w_mini','veh_w_gold']) x where so_price(x) is not null),
    'own', (select coalesce(jsonb_agg(item), '[]') from coin_owned where user_id = auth.uid()),
    'covers', (select coalesce(jsonb_object_agg(user_id, cover), '{}') from so_wear where cover is not null));
end $$;
create or replace function public.so_buy(p_item text) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); price int := so_price(p_item); bal int;
begin
  if not so_on() then raise exception 'closed'; end if; if price is null or p_item !~ '^(cover|frame|title|veh|phone)_' then raise exception 'no such item'; end if;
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
revoke all on function public.so_points(date), public.so_rank(date), public.so_claim(int), public.so_month_prizes(date), public.so_place_prize(int), public.so_step_prize(int), public.so_price(text), public.so_shop(), public.so_buy(text), public.so_put(text, text) from public, anon, authenticated;
grant execute on function public.so_rank(date), public.so_claim(int), public.so_shop(), public.so_buy(text), public.so_put(text, text) to authenticated;

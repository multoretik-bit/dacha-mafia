-- DACHA WORLD и Dacha Coins (22.12.2026): заработок в игре, транспорт, цены, снежки, отдельные возможности PREMIUM на неделю.
-- Файл можно выполнять повторно. Всё новое действует только для тех, у кого dw_on() = true; у остальных магазин и снежки прежние.
-- Нужен dacha_world.sql (dw_on, dw_players).

alter table coin_tx drop constraint if exists coin_tx_kind_check;
alter table coin_tx add constraint coin_tx_kind_check check (kind in ('start', 'gift_in', 'gift_out', 'buy', 'prize', 'adjust', 'bonus', 'world'));

create table if not exists dw_earn_day (
  user_id uuid not null references profiles(id) on delete cascade, day date not null, got int not null default 0, tx_id uuid,
  last_at timestamptz, win_at timestamptz, win_n int not null default 0, src jsonb not null default '{}'::jsonb, primary key (user_id, day));
create table if not exists dw_snow (user_id uuid primary key references profiles(id) on delete cascade, n int not null default 0 check (n >= 0), day date, used int not null default 0);
create table if not exists dw_perks (user_id uuid not null references profiles(id) on delete cascade, kind text not null check (kind in ('noads', 'look')), until_ timestamptz not null, primary key (user_id, kind));
alter table dw_earn_day enable row level security;
alter table dw_snow enable row level security;
alter table dw_perks enable row level security;
revoke all on dw_earn_day, dw_snow, dw_perks from anon, authenticated;

create or replace function dw_day() returns date language sql stable set search_path = public as $$ select (now() at time zone 'Asia/Bangkok')::date $$;
create or replace function dw_num(v jsonb, lo numeric, hi numeric) returns numeric language sql immutable set search_path = public as $$
  select case when jsonb_typeof(v) = 'number' then least(greatest(round((v #>> '{}')::numeric, 2), lo), hi) end
$$;
create or replace function dw_cars(u uuid) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(item order by created_at, item), '[]'::jsonb) from coin_owned where user_id = u and item like 'veh\_%'
$$;
create or replace function dw_veh_price(p_item text) returns int language sql immutable set search_path = public as $$
  select case p_item
    when 'veh_bike' then 60 when 'veh_scooter' then 200 when 'veh_tuktuk' then 450 when 'veh_buggy' then 700 when 'veh_boat' then 800 when 'veh_pickup' then 900 when 'veh_sport' then 1800 when 'veh_trol' then 150
    when 'veh_tub' then 350 when 'veh_flam' then 600 when 'veh_tank' then 2500 when 'veh_plane' then 3000 when 'veh_ufo' then 5000 when 'veh_jeep' then 800 when 'veh_van' then 1100 when 'veh_bus' then 2200
    when 'veh_limo' then 3500 when 'veh_banana' then 500 when 'veh_monkey' then 120 when 'veh_cub' then 140 when 'veh_click' then 220 when 'veh_osa' then 280 when 'veh_pcx' then 380 when 'veh_cross' then 480
    when 'veh_quad' then 620 when 'veh_cafe' then 650 when 'veh_chop' then 800 when 'veh_samurai' then 1600 when 'veh_cyber' then 2000 when 'veh_jetski' then 450 when 'veh_swan' then 300 when 'veh_sofa' then 420
    when 'veh_wc' then 330 when 'veh_golf' then 380 when 'veh_grab' then 240 when 'veh_bigbike' then 560 when 'veh_saleng' then 320 when 'veh_songthaew' then 950
    when 'veh_w_slap' then 20 when 'veh_w_broom' then 30 when 'veh_w_shovel' then 50 when 'veh_w_pan' then 50 when 'veh_w_volley' then 80 when 'veh_w_sling' then 70 when 'veh_w_blast' then 400 when 'veh_w_swordf' then 250
    when 'veh_w_club' then 15 when 'veh_w_rake' then 60 when 'veh_w_gloves' then 80 when 'veh_w_brolly' then 90 when 'veh_w_bat' then 110 when 'veh_w_mic' then 180 when 'veh_w_hammer' then 260 when 'veh_w_fan' then 300
    when 'veh_w_trident' then 400 when 'veh_w_katana' then 500 when 'veh_w_saw' then 600 when 'veh_w_neon' then 800 when 'veh_w_anchor' then 900 when 'veh_w_disc' then 60 when 'veh_w_pine' then 120 when 'veh_w_chili' then 150
    when 'veh_w_snow' then 250 when 'veh_w_ext' then 280 when 'veh_w_bow' then 380 when 'veh_w_rocket' then 900 when 'veh_w_mini' then 1500 when 'veh_w_axe' then 90 when 'veh_w_pick' then 90 when 'veh_w_oar' then 130
    when 'veh_w_spear' then 200 when 'veh_w_coco' then 350 when 'veh_w_durian' then 160 when 'veh_w_guitar' then 700 when 'veh_w_melon' then 1200 when 'veh_w_board' then 700 when 'veh_w_gold' then 2000 end
$$;
-- сколько снежков сейчас: 3 бесплатных на день плюс купленные
create or replace function dw_snow_left(u uuid) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('free', f, 'stock', n, 'left', f + n) from (
    select coalesce(max(n), 0) n, greatest(0, 3 - coalesce(max(used) filter (where day = dw_day()), 0)) f from dw_snow where user_id = u) x
$$;

/* ---- заработок ---- */
create or replace function dw_earn(p_n int, p_src text default null) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); cap constant int := 200; r dw_earn_day; add_ int := least(greatest(coalesce(p_n, 0), 0), 60); w_at timestamptz; w_n int; s_ text := left(regexp_replace(lower(coalesce(p_src, '')), '[^a-z0-9_]', '', 'g'), 20); d_ date := dw_day();
begin
  if not dw_on() then raise exception 'no access'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || me_::text));
  insert into dw_earn_day (user_id, day) values (me_, d_) on conflict do nothing;
  select * into r from dw_earn_day where user_id = me_ and day = d_ for update;
  if r.last_at is not null and clock_timestamp() < r.last_at + interval '5 seconds' then add_ := 0; end if;
  if r.win_at is null or clock_timestamp() >= r.win_at + interval '1 minute' then w_at := clock_timestamp(); w_n := 0; else w_at := r.win_at; w_n := r.win_n; end if;
  add_ := greatest(0, least(add_, 60 - w_n, cap - r.got));
  if add_ > 0 then
    if r.tx_id is not null then update coin_tx set amount = amount + add_ where id = r.tx_id and user_id = me_ and kind = 'world'; if not found then r.tx_id := null; end if; end if;
    if r.tx_id is null then insert into coin_tx (user_id, amount, kind, note, notified_at) values (me_, add_, 'world', 'Dacha World', now()) returning id into r.tx_id; end if;
    update dw_earn_day set got = got + add_, tx_id = r.tx_id, last_at = clock_timestamp(), win_at = w_at, win_n = w_n + add_,
      src = case when s_ = '' or (not src ? s_ and (select count(*) from jsonb_object_keys(src)) >= 20) then src else src || jsonb_build_object(s_, coalesce((src ->> s_)::int, 0) + add_) end
      where user_id = me_ and day = d_;
  end if;
  return jsonb_build_object('got', add_, 'left', cap - r.got - add_, 'balance', (coin_state(me_) ->> 'balance')::int);
end $$;

create or replace function dw_coins() returns jsonb language plpgsql stable security definer set search_path = public as $$
begin
  if not dw_on() then raise exception 'no access'; end if;
  return jsonb_build_object('balance', (coin_state(auth.uid()) ->> 'balance')::int, 'today', coalesce((select got from dw_earn_day where user_id = auth.uid() and day = dw_day()), 0), 'cap', 200, 'cars', dw_cars(auth.uid()));
end $$;

create or replace function dw_buy(p_item text) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); price int := dw_veh_price(p_item); bal int;
begin
  if not dw_on() then raise exception 'no access'; end if;
  if price is null then raise exception 'no such item'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || me_::text));
  if exists (select 1 from coin_owned where user_id = me_ and item = p_item) then raise exception 'already owned'; end if;
  bal := (coin_state(me_) ->> 'balance')::int;
  if bal < price then raise exception 'not enough coins'; end if;
  insert into coin_tx (user_id, amount, kind, item) values (me_, -price, 'buy', p_item);
  insert into coin_owned (user_id, item) values (me_, p_item);
  return jsonb_build_object('balance', bal - price, 'cars', dw_cars(me_));
end $$;

/* ---- участки ---- */
create or replace function dw_homes() returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'nick', nick, 'x', x, 'z', z, 'r', r, 'h', h)), '[]'::jsonb) from (
    select p.id, p.nick, dw_num(d.save #> '{plot,x}', -100000, 100000) x, dw_num(d.save #> '{plot,z}', -100000, 100000) z, coalesce(dw_num(d.save #> '{plot,r}', 0, 1000), 0) r,
      coalesce(dw_num(case when jsonb_typeof(d.save -> 'house') = 'object' then d.save #> '{house,lvl}' else d.save -> 'house' end, 0, 99), 0)::int h
    from dw_players d join profiles p on p.id = d.user_id
    where dw_on() and p.tg_id is not null and not coalesce(p.locked, false) and jsonb_typeof(d.save #> '{plot,x}') = 'number' and jsonb_typeof(d.save #> '{plot,z}') = 'number'
    order by (d.user_id = auth.uid()) desc, d.updated_at desc limit 300) q
$$;
create or replace function dw_home(p_id uuid) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('house', d.save -> 'house', 'home', d.save -> 'home', 'plot', d.save -> 'plot', 'build', d.save -> 'build') from dw_players d join profiles p on p.id = d.user_id where d.user_id = p_id and dw_on() and not coalesce(p.locked, false)
$$;
create or replace function dw_save(p_save jsonb, p_look jsonb, p_lvl int, p_wave int) returns void language plpgsql security definer set search_path = public as $$
begin
  if not dw_on() then raise exception 'no access'; end if;
  if p_save is null or jsonb_typeof(p_save) <> 'object' or pg_column_size(p_save) > 90000 then raise exception 'bad save'; end if;
  if p_look is null or jsonb_typeof(p_look) <> 'object' or pg_column_size(p_look) > 1500 then raise exception 'bad look'; end if;
  insert into dw_players as d (user_id, look, save, lvl, wave) values (auth.uid(), p_look, p_save, least(greatest(coalesce(p_lvl, 1), 1), 999), least(greatest(coalesce(p_wave, 0), 0), 9999))
  on conflict (user_id) do update set look = excluded.look, save = excluded.save, lvl = excluded.lvl, wave = greatest(d.wave, excluded.wave), updated_at = now();
end $$;

/* ---- цены и магазин ---- */
create or replace function coin_price(item text) returns integer language sql stable security definer set search_path = public as $$
  select case item
    when 'premium' then case when dw_on() then 6000 else 1500 end
    when 'tomato5' then 30 when 'tomato10' then 55 when 'tomato30' then 150
    when 'frame_gold' then 400 when 'frame_fire' then 600 when 'frame_ice' then 600
    when 'frame_neon' then 800 when 'frame_noir' then 800 when 'frame_rainbow' then 1200
    when 'title_don' then 500 when 'title_sheriff' then 400 when 'title_doc' then 400 when 'title_soul' then 300
    when 'title_late' then 250 when 'title_dark' then 350 when 'title_king' then 700 when 'title_luck' then 300
    when 'phone_banana' then 150 when 'phone_coco' then 250 when 'phone_wave' then 350 when 'phone_flip' then 450
    when 'phone_tuk' then 600 when 'phone_ice' then 700 when 'phone_gold' then 1500
    else case when item in ('snow5', 'snow15', 'snow50', 'perk_noads', 'perk_look') and dw_on() then
      case item when 'snow5' then 20 when 'snow15' then 50 when 'snow50' then 140 else 500 end end
  end
$$;
create or replace function coin_shop() returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_agg(jsonb_build_object('item', k, 'price', p)) from (select k, coin_price(k) p
  from unnest(array['premium', 'tomato5', 'tomato10', 'tomato30', 'snow5', 'snow15', 'snow50', 'perk_noads', 'perk_look',
                    'frame_gold', 'frame_fire', 'frame_ice', 'frame_neon', 'frame_noir', 'frame_rainbow',
                    'title_don', 'title_sheriff', 'title_doc', 'title_soul', 'title_late', 'title_dark', 'title_king', 'title_luck',
                    'phone_banana', 'phone_coco', 'phone_wave', 'phone_flip', 'phone_tuk', 'phone_ice', 'phone_gold']) k) x where p is not null
$$;

create or replace function coin_my(u uuid default null) returns jsonb language plpgsql stable security definer set search_path = public as $$
declare who uuid := coalesce(u, auth.uid()); pr profiles; j jsonb;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if who <> auth.uid() and not can_grant_premium() then raise exception 'not allowed'; end if;
  select * into pr from profiles where id = who;
  j := coin_state(who) || jsonb_build_object('frame', pr.coin_frame, 'title', pr.coin_title, 'phone', pr.coin_phone, 'tomatoes', pr.tomatoes,
    'owned', coalesce((select jsonb_agg(item) from coin_owned where user_id = who and item not like 'veh\_%'), '[]'));
  if who = auth.uid() and dw_on() then
    j := j || jsonb_build_object('dw', true, 'prices', (select jsonb_object_agg(x ->> 'item', x -> 'price') from jsonb_array_elements(coin_shop()) x), 'snow', dw_snow_left(who),
      'world', jsonb_build_object('today', coalesce((select got from dw_earn_day where user_id = who and day = dw_day()), 0), 'cap', 200),
      'perks', (select coalesce(jsonb_object_agg(kind, until_), '{}'::jsonb) from dw_perks where user_id = who and until_ > now()));
  end if;
  return j;
end $$;

create or replace function coin_buy(item text, to_ uuid default null) returns jsonb language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); price int := coin_price(item); bal int; who uuid := coalesce(to_, auth.uid()); n int;
begin
  if me_ is null then raise exception 'login'; end if;
  if price is null then raise exception 'no such item'; end if;
  if who <> me_ and item <> 'premium' then raise exception 'gift only premium'; end if;
  if who <> me_ and not exists (select 1 from profiles where id = who and tg_id is not null) then raise exception 'bad receiver'; end if;
  perform pg_advisory_xact_lock(hashtext('coin:' || me_::text));
  if (item like 'frame_%' or item like 'title_%' or item like 'phone_%') and exists (select 1 from coin_owned o where o.user_id = me_ and o.item = coin_buy.item) then raise exception 'already owned'; end if;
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
  elsif item like 'snow%' then
    n := substr(item, 5)::int;
    insert into dw_snow as s (user_id, n) values (me_, n) on conflict (user_id) do update set n = s.n + excluded.n;
  elsif item like 'perk\_%' then
    insert into dw_perks as k (user_id, kind, until_) values (me_, substr(item, 6), now() + interval '7 days')
      on conflict (user_id, kind) do update set until_ = greatest(k.until_, now()) + interval '7 days';
  else
    insert into coin_owned (user_id, item) values (me_, item) on conflict do nothing;
    if item like 'frame_%' then update profiles set coin_frame = item where id = me_;
    elsif item like 'phone_%' then update profiles set coin_phone = item where id = me_;
    else update profiles set coin_title = item where id = me_; end if;
  end if;
  return coin_my(null);
end $$;

/* ---- снежки: 3 бесплатных в день, дальше из запаса ---- */
create or replace function poke_send(to_ uuid, kind_ text) returns uuid language plpgsql security definer set search_path = public as $$
declare id_ uuid; s dw_snow;
begin
  perform social_check(to_);
  if (select count(*) from pokes where from_id = auth.uid() and created_at > now() - interval '1 minute') >= 12 then raise exception 'too fast'; end if;
  if (select count(*) from pokes where from_id = auth.uid() and to_id = to_ and seen_at is null and created_at > now() - interval '1 day') >= 10 then raise exception 'wait seen'; end if;
  if kind_ = 'snow' and dw_on() then
    insert into dw_snow (user_id) values (auth.uid()) on conflict do nothing;
    select * into s from dw_snow where user_id = auth.uid() for update;
    if s.day is distinct from dw_day() then s.used := 0; end if;
    if s.used < 3 then update dw_snow set day = dw_day(), used = s.used + 1 where user_id = auth.uid();
    elsif s.n > 0 then update dw_snow set n = n - 1 where user_id = auth.uid();
    else raise exception 'no snowballs'; end if;
  end if;
  insert into pokes (from_id, to_id, kind) values (auth.uid(), to_, kind_) returning id into id_;
  return id_;
end $$;

/* ---- возможности на неделю ---- */
create or replace function dw_perk_list() returns table (id uuid, kind text) language sql stable security definer set search_path = public as $$
  select user_id, kind from dw_perks where until_ > now() and auth.uid() is not null and (kind = 'look' or user_id = auth.uid())
$$;

revoke all on function dw_day(), dw_num(jsonb, numeric, numeric), dw_cars(uuid), dw_veh_price(text), dw_snow_left(uuid) from public, anon, authenticated;
revoke all on function dw_earn(int, text), dw_coins(), dw_buy(text), dw_homes(), dw_home(uuid), dw_save(jsonb, jsonb, int, int), dw_perk_list(),
  coin_price(text), coin_shop(), coin_my(uuid), coin_buy(text, uuid), poke_send(uuid, text) from public, anon;
grant execute on function dw_earn(int, text), dw_coins(), dw_buy(text), dw_homes(), dw_home(uuid), dw_save(jsonb, jsonb, int, int), dw_perk_list(),
  coin_price(text), coin_shop(), coin_my(uuid), coin_buy(text, uuid), poke_send(uuid, text) to authenticated;

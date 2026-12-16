-- 16.12.2026 Взаимодействие на профиле: телефоны (личные сообщения), снежок / «дай пять» / «чокнуться»
-- Пока закрыто для всех, кроме владельца и тех, кому он сам написал/кинул: social_on().
-- Открыть всем:  update app_flags set on_ = true where key = 'social';

create table if not exists public.app_flags (key text primary key, on_ boolean not null default false);
alter table public.app_flags enable row level security;
insert into app_flags (key, on_) values ('social', false) on conflict do nothing;

alter table public.profiles add column if not exists coin_phone text;

create table if not exists public.pokes (
  id uuid primary key default gen_random_uuid(),
  from_id uuid not null references profiles(id) on delete cascade,
  to_id uuid not null references profiles(id) on delete cascade,
  kind text not null check (kind in ('snow', 'five', 'cheers')),
  created_at timestamptz not null default now(),
  seen_at timestamptz, notified_at timestamptz
);
create index if not exists pokes_to on pokes (to_id, created_at desc);
create index if not exists pokes_from on pokes (from_id, created_at desc);
alter table public.pokes enable row level security;
drop policy if exists "pokes mine" on public.pokes;
create policy "pokes mine" on public.pokes for select to authenticated using (to_id = auth.uid() or from_id = auth.uid());

create table if not exists public.phone_blocks (
  user_id uuid not null references profiles(id) on delete cascade,
  peer_id uuid not null references profiles(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, peer_id)
);
alter table public.phone_blocks enable row level security;
drop policy if exists "blocks mine" on public.phone_blocks;
create policy "blocks mine" on public.phone_blocks for select to authenticated using (user_id = auth.uid());

revoke all on public.app_flags, public.pokes, public.phone_blocks from anon, authenticated;
grant select on public.pokes, public.phone_blocks to authenticated;

do $$ begin
  if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'pokes') then
    alter publication supabase_realtime add table public.pokes;
  end if;
end $$;

-- личные сообщения телефона: dm_messages без game_id и не старше запуска (старая закрытая личка не всплывает)
create or replace function public.phone_since() returns timestamptz language sql immutable as $$ select '2026-12-16 00:00:00+07'::timestamptz $$;

create or replace function public.social_on() returns boolean language sql stable security definer set search_path to 'public' as $$
  select has_world() and (
    coalesce((select on_ from app_flags where key = 'social'), false)
    or can_grant_premium()
    or exists (select 1 from dm_messages where to_id = auth.uid() and game_id is null and created_at >= phone_since())
    or exists (select 1 from pokes where to_id = auth.uid()))
$$;

-- общая проверка: кому и от кого можно
create or replace function public.social_check(to_ uuid) returns void language plpgsql stable security definer set search_path to 'public' as $$
begin
  if not social_on() then raise exception 'closed'; end if;
  if to_ is null or to_ = auth.uid() or not exists (select 1 from profiles where id = to_ and tg_id is not null and not coalesce(locked, false)) then raise exception 'bad person'; end if;
  if exists (select 1 from phone_blocks where user_id = to_ and peer_id = auth.uid()) then raise exception 'blocked'; end if;
  if exists (select 1 from phone_blocks where user_id = auth.uid() and peer_id = to_) then raise exception 'you blocked'; end if;
end $$;

create or replace function public.phone_send(to_ uuid, body_ text) returns uuid language plpgsql security definer set search_path to 'public' as $$
declare id_ uuid; t text := left(trim(coalesce(body_, '')), 500);
begin
  perform social_check(to_);
  if t = '' then raise exception 'empty'; end if;
  if (select count(*) from dm_messages where from_id = auth.uid() and created_at > now() - interval '1 minute') >= 20 then raise exception 'too fast'; end if;
  -- человеку, который ещё ни разу не ответил, — не больше 5 сообщений подряд
  if not exists (select 1 from dm_messages where from_id = to_ and to_id = auth.uid() and game_id is null and created_at >= phone_since())
     and (select count(*) from dm_messages where from_id = auth.uid() and to_id = to_ and game_id is null and created_at >= phone_since()) >= 5 then raise exception 'wait answer'; end if;
  insert into dm_messages (from_id, to_id, body) values (auth.uid(), to_, t) returning id into id_;
  return id_;
end $$;

create or replace function public.phone_threads() returns table(peer uuid, last_body text, last_at timestamptz, last_from uuid, unread integer)
language sql stable security definer set search_path to 'public' as $$
  with m as (
    select case when from_id = auth.uid() then to_id else from_id end as p, body, created_at, from_id, to_id, read_at
    from dm_messages where (from_id = auth.uid() or to_id = auth.uid()) and game_id is null and created_at >= phone_since()
  )
  select distinct on (m.p) m.p, m.body, m.created_at, m.from_id,
    (select count(*) from m m2 where m2.p = m.p and m2.to_id = auth.uid() and m2.read_at is null)::int
  from m order by m.p, m.created_at desc
$$;

create or replace function public.phone_chat(peer uuid) returns table(id uuid, from_id uuid, to_id uuid, body text, created_at timestamptz, read_at timestamptz)
language sql stable security definer set search_path to 'public' as $$
  select d.id, d.from_id, d.to_id, d.body, d.created_at, d.read_at from dm_messages d
  where d.game_id is null and d.created_at >= phone_since()
    and ((d.from_id = auth.uid() and d.to_id = peer) or (d.from_id = peer and d.to_id = auth.uid()))
  order by d.created_at desc limit 100
$$;

create or replace function public.phone_read(peer uuid) returns void language sql security definer set search_path to 'public' as $$
  update dm_messages set read_at = now() where to_id = auth.uid() and from_id = peer and game_id is null and read_at is null
$$;

create or replace function public.phone_block(peer uuid, on_ boolean) returns void language plpgsql security definer set search_path to 'public' as $$
begin
  if auth.uid() is null or peer is null or peer = auth.uid() then raise exception 'bad person'; end if;
  if on_ then insert into phone_blocks (user_id, peer_id) values (auth.uid(), peer) on conflict do nothing;
  else delete from phone_blocks where user_id = auth.uid() and peer_id = peer; end if;
end $$;

create or replace function public.poke_send(to_ uuid, kind_ text) returns uuid language plpgsql security definer set search_path to 'public' as $$
declare id_ uuid;
begin
  perform social_check(to_);
  if (select count(*) from pokes where from_id = auth.uid() and created_at > now() - interval '1 minute') >= 12 then raise exception 'too fast'; end if;
  if (select count(*) from pokes where from_id = auth.uid() and to_id = to_ and seen_at is null and created_at > now() - interval '1 day') >= 10 then raise exception 'wait seen'; end if;
  insert into pokes (from_id, to_id, kind) values (auth.uid(), to_, kind_) returning id into id_;
  return id_;
end $$;

create or replace function public.poke_seen(ids uuid[]) returns void language sql security definer set search_path to 'public' as $$
  update pokes set seen_at = now() where to_id = auth.uid() and id = any(ids) and seen_at is null
$$;

-- ---------- телефоны в магазине Dacha Coins ----------
create or replace function public.coin_price(item text) returns integer language sql immutable as $function$
  select case item
    when 'premium' then 1500
    when 'tomato5' then 30 when 'tomato10' then 55 when 'tomato30' then 150
    when 'frame_gold' then 400 when 'frame_fire' then 600 when 'frame_ice' then 600
    when 'frame_neon' then 800 when 'frame_noir' then 800 when 'frame_rainbow' then 1200
    when 'title_don' then 500 when 'title_sheriff' then 400 when 'title_doc' then 400 when 'title_soul' then 300
    when 'title_late' then 250 when 'title_dark' then 350 when 'title_king' then 700 when 'title_luck' then 300
    when 'phone_banana' then 150 when 'phone_coco' then 250 when 'phone_wave' then 350 when 'phone_flip' then 450
    when 'phone_tuk' then 600 when 'phone_ice' then 700 when 'phone_gold' then 1500
  end
$function$;

create or replace function public.coin_shop() returns jsonb language sql immutable as $function$
  select jsonb_agg(jsonb_build_object('item', k, 'price', public.coin_price(k)))
  from unnest(array['premium', 'tomato5', 'tomato10', 'tomato30', 'frame_gold', 'frame_fire', 'frame_ice', 'frame_neon', 'frame_noir', 'frame_rainbow',
                    'title_don', 'title_sheriff', 'title_doc', 'title_soul', 'title_late', 'title_dark', 'title_king', 'title_luck',
                    'phone_banana', 'phone_coco', 'phone_wave', 'phone_flip', 'phone_tuk', 'phone_ice', 'phone_gold']) k
$function$;

create or replace function public.coin_my(u uuid default null::uuid) returns jsonb language plpgsql stable security definer set search_path to 'public' as $function$
declare who uuid := coalesce(u, auth.uid()); pr profiles;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if who <> auth.uid() and not can_grant_premium() then raise exception 'not allowed'; end if;
  select * into pr from profiles where id = who;
  return coin_state(who) || jsonb_build_object('frame', pr.coin_frame, 'title', pr.coin_title, 'phone', pr.coin_phone, 'tomatoes', pr.tomatoes,
    'owned', coalesce((select jsonb_agg(item) from coin_owned where user_id = who), '[]'));
end $function$;

create or replace function public.coin_buy(item text, to_ uuid default null::uuid) returns jsonb language plpgsql security definer set search_path to 'public' as $function$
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
  else
    insert into coin_owned (user_id, item) values (me_, item) on conflict do nothing;
    if item like 'frame_%' then update profiles set coin_frame = item where id = me_;
    elsif item like 'phone_%' then update profiles set coin_phone = item where id = me_;
    else update profiles set coin_title = item where id = me_; end if;
  end if;
  return coin_my(null);
end $function$;

create or replace function public.coin_wear(kind text, item text) returns void language plpgsql security definer set search_path to 'public' as $function$
declare me_ uuid := auth.uid();
begin
  if me_ is null then raise exception 'login'; end if;
  if item is not null and not exists (select 1 from coin_owned o where o.user_id = me_ and o.item = coin_wear.item and o.item like kind || '_%') then raise exception 'not owned'; end if;
  if kind = 'frame' then update profiles set coin_frame = item where id = me_;
  elsif kind = 'title' then update profiles set coin_title = item where id = me_;
  elsif kind = 'phone' then update profiles set coin_phone = item where id = me_;
  else raise exception 'bad kind'; end if;
end $function$;

-- новые функции по умолчанию открыты всем — закрываем от невошедших; social_check — внутренняя
revoke execute on function public.phone_since(), public.social_on(), public.social_check(uuid), public.phone_send(uuid, text), public.phone_threads(), public.phone_chat(uuid),
  public.phone_read(uuid), public.phone_block(uuid, boolean), public.poke_send(uuid, text), public.poke_seen(uuid[]) from public, anon;
grant execute on function public.phone_since(), public.social_on(), public.phone_send(uuid, text), public.phone_threads(), public.phone_chat(uuid),
  public.phone_read(uuid), public.phone_block(uuid, boolean), public.poke_send(uuid, text), public.poke_seen(uuid[]) to authenticated, service_role;
revoke execute on function public.social_check(uuid) from authenticated;

-- 30.12 Дача-соцсеть: лента, странички, режимы World, маршруты. Пока видит только владелец (флаг app_flags 'soc').
insert into app_flags (key, on_) values ('soc', false) on conflict (key) do nothing;
create or replace function so_on() returns boolean language sql stable security definer set search_path to 'public' as $$
  select auth.uid() is not null and exists (select 1 from profiles where id = auth.uid() and tg_id is not null and not coalesce(locked, false))
    and (coalesce(can_grant_premium(), false) or coalesce((select on_ from app_flags where key = 'soc'), false)) $$;

create table if not exists so_posts (
  id uuid primary key default gen_random_uuid(), user_id uuid not null references profiles(id) on delete cascade,
  body text not null default '' check (length(body) <= 2000), media jsonb not null default '[]', data jsonb not null default '{}',
  day date not null default bkk_today(), created_at timestamptz not null default now(), removed boolean not null default false);
create index if not exists so_posts_at on so_posts (created_at desc) where not removed;
create index if not exists so_posts_user on so_posts (user_id, created_at desc) where not removed;
create table if not exists so_likes (post_id uuid not null references so_posts(id) on delete cascade, user_id uuid not null references profiles(id) on delete cascade, kind text not null default 'heart' check (kind in ('heart', 'lol', 'tomato')), created_at timestamptz not null default now(), primary key (post_id, user_id));
create table if not exists so_comments (id uuid primary key default gen_random_uuid(), post_id uuid not null references so_posts(id) on delete cascade, user_id uuid not null references profiles(id) on delete cascade, body text not null check (length(body) between 1 and 500), created_at timestamptz not null default now());
create index if not exists so_comments_post on so_comments (post_id, created_at);
create table if not exists so_votes (post_id uuid not null references so_posts(id) on delete cascade, user_id uuid not null references profiles(id) on delete cascade, opt int not null, primary key (post_id, user_id));
create table if not exists so_modes (id uuid primary key default gen_random_uuid(), user_id uuid not null references profiles(id) on delete cascade, title text not null check (length(title) between 2 and 40), kind text not null check (kind in ('race', 'loot', 'hold', 'hunt', 'food')), cfg jsonb not null, plays int not null default 0, created_at timestamptz not null default now(), removed boolean not null default false);
create table if not exists so_runs (mode text not null, user_id uuid not null references profiles(id) on delete cascade, best numeric not null, plays int not null default 1, updated_at timestamptz not null default now(), primary key (mode, user_id));
create table if not exists so_routes (id uuid primary key default gen_random_uuid(), user_id uuid not null references profiles(id) on delete cascade, title text not null check (length(title) between 2 and 60), pts jsonb not null, created_at timestamptz not null default now(), removed boolean not null default false);
do $$ declare t text; begin foreach t in array array['so_posts','so_likes','so_comments','so_votes','so_modes','so_runs','so_routes'] loop
  execute format('alter table %I enable row level security', t); execute format('revoke all on %I from anon, authenticated', t); end loop; end $$;

-- один пост так, как его видит зовущий
create or replace function so_json(p so_posts) returns jsonb language sql stable security definer set search_path to 'public' as $$
  select jsonb_build_object('id', p.id, 'u', p.user_id, 'text', p.body, 'media', p.media, 'data', p.data, 'day', p.day, 'at', p.created_at,
    'likes', (select count(*) from so_likes l where l.post_id = p.id), 'kinds', (select coalesce(jsonb_object_agg(kind, n), '{}') from (select kind, count(*) n from so_likes where post_id = p.id group by kind) k),
    'mine', (select kind from so_likes l where l.post_id = p.id and l.user_id = auth.uid()),
    'who', (select coalesce(jsonb_agg(user_id), '[]') from (select user_id from so_likes where post_id = p.id order by created_at desc limit 3) w),
    'com', (select count(*) from so_comments c where c.post_id = p.id),
    'last', (select jsonb_build_object('u', c.user_id, 't', left(c.body, 140)) from so_comments c where c.post_id = p.id order by c.created_at desc limit 1),
    'votes', case when p.data ? 'poll' then (select coalesce(jsonb_object_agg(opt, n), '{}') from (select opt, count(*) n from so_votes where post_id = p.id group by opt) v) end,
    'vote', case when p.data ? 'poll' then (select opt from so_votes v where v.post_id = p.id and v.user_id = auth.uid()) end) $$;
create or replace function so_feed(p_day date default null, p_user uuid default null, p_before timestamptz default null, p_place text default null) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if;
  return (select coalesce(jsonb_agg(so_json(p) order by p.created_at desc), '[]') from (select * from so_posts where not removed and (p_day is null or day = p_day) and (p_user is null or user_id = p_user)
    and (p_before is null or created_at < p_before) and (p_place is null or data -> 'place' ->> 'id' = p_place) order by created_at desc limit 20) p); end $$;
create or replace function so_days(d0 date, d1 date) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if;
  return (select coalesce(jsonb_object_agg(day, n), '{}') from (select day, count(*) n from so_posts where not removed and day between d0 and d1 group by day) x); end $$;
create or replace function so_post(p jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); r so_posts; m jsonb; d jsonb := '{}'; t text := btrim(coalesce(p ->> 'text', '')); o jsonb;
begin if not so_on() then raise exception 'closed'; end if;
  if (select count(*) from so_posts where user_id = me_ and created_at > now() - interval '1 hour') >= 20 then raise exception 'too fast'; end if;
  select coalesce(jsonb_agg(jsonb_build_object('u', x ->> 'u', 't', case when x ->> 't' = 'vid' then 'vid' else 'img' end, 'w', least(greatest(coalesce((x ->> 'w')::int, 1), 1), 9999), 'h', least(greatest(coalesce((x ->> 'h')::int, 1), 1), 9999))), '[]') into m
    from (select x from jsonb_array_elements(coalesce(p -> 'media', '[]')) x limit 6) q where x ->> 'u' like 'https://uiaxlwlllrbulirhtdlo.supabase.co/storage/v1/object/public/posts/' || me_ || '/%';
  if p -> 'place' ->> 'n' is not null then d := d || jsonb_build_object('place', jsonb_build_object('id', left(p -> 'place' ->> 'id', 40), 'n', left(p -> 'place' ->> 'n', 60), 'la', (p -> 'place' ->> 'la')::float, 'ln', (p -> 'place' ->> 'ln')::float)); end if;
  if jsonb_typeof(p -> 'poll') = 'array' then select jsonb_agg(left(btrim(v), 60)) into o from (select v from jsonb_array_elements_text(p -> 'poll') v where btrim(v) <> '' limit 6) q; if jsonb_array_length(o) >= 2 then d := d || jsonb_build_object('poll', o); end if; end if;
  if p ->> 'mode' is not null then d := d || jsonb_build_object('mode', left(p ->> 'mode', 40)); end if;
  if p ->> 'route' is not null then d := d || jsonb_build_object('route', left(p ->> 'route', 40)); end if;
  if t = '' and m = '[]' and not d ? 'poll' and not d ? 'mode' and not d ? 'route' then raise exception 'empty'; end if;
  insert into so_posts (user_id, body, media, data) values (me_, left(t, 2000), m, d) returning * into r; return so_json(r); end $$;
create or replace function so_del(p_id uuid) returns void language plpgsql security definer set search_path to 'public' as $$
begin update so_posts set removed = true where id = p_id and (user_id = auth.uid() or coalesce(can_grant_premium(), false)); if not found then raise exception 'not yours'; end if; end $$;
create or replace function so_like(p_id uuid, p_kind text default 'heart') returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare r so_posts;
begin if not so_on() then raise exception 'closed'; end if; select * into r from so_posts where id = p_id and not removed; if not found then raise exception 'gone'; end if;
  if p_kind is null then delete from so_likes where post_id = p_id and user_id = auth.uid(); else insert into so_likes (post_id, user_id, kind) values (p_id, auth.uid(), p_kind) on conflict (post_id, user_id) do update set kind = excluded.kind; end if; return so_json(r); end $$;
create or replace function so_vote(p_id uuid, p_opt int) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare r so_posts;
begin if not so_on() then raise exception 'closed'; end if; select * into r from so_posts where id = p_id and not removed and data ? 'poll'; if not found or p_opt < 0 or p_opt >= jsonb_array_length(r.data -> 'poll') then raise exception 'gone'; end if;
  insert into so_votes (post_id, user_id, opt) values (p_id, auth.uid(), p_opt) on conflict (post_id, user_id) do update set opt = excluded.opt; return so_json(r); end $$;
create or replace function so_talk(p_id uuid) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if; return (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'u', user_id, 't', body, 'at', created_at) order by created_at), '[]') from (select * from so_comments where post_id = p_id order by created_at desc limit 200) c); end $$;
create or replace function so_say(p_id uuid, p_text text) returns jsonb language plpgsql security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if; if not exists (select 1 from so_posts where id = p_id and not removed) then raise exception 'gone'; end if;
  if (select count(*) from so_comments where user_id = auth.uid() and created_at > now() - interval '1 minute') >= 12 then raise exception 'too fast'; end if;
  insert into so_comments (post_id, user_id, body) values (p_id, auth.uid(), left(btrim(p_text), 500)); return so_talk(p_id); end $$;
create or replace function so_unsay(p_id uuid) returns void language plpgsql security definer set search_path to 'public' as $$
begin delete from so_comments c where c.id = p_id and (c.user_id = auth.uid() or coalesce(can_grant_premium(), false) or exists (select 1 from so_posts p where p.id = c.post_id and p.user_id = auth.uid())); end $$;

-- режимы World: свои и чужие, рекорды
create or replace function so_modes_() returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if;
  return jsonb_build_object('modes', (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'u', user_id, 'title', title, 'kind', kind, 'cfg', cfg, 'plays', plays, 'at', created_at) order by plays desc, created_at desc), '[]') from (select * from so_modes where not removed order by plays desc, created_at desc limit 100) m),
    'runs', (select coalesce(jsonb_object_agg(mode, l), '{}') from (select mode, jsonb_agg(jsonb_build_object('u', user_id, 'b', best, 'n', plays) order by best) l from (select *, row_number() over (partition by mode order by best) rn, row_number() over (partition by mode order by best desc) rd from so_runs) r where rn <= 20 or rd <= 20 or user_id = auth.uid() group by mode) x)); end $$;
create or replace function so_mode_save(p_title text, p_kind text, p_cfg jsonb) returns uuid language plpgsql security definer set search_path to 'public' as $$
declare i uuid;
begin if not so_on() then raise exception 'closed'; end if; if length(p_cfg::text) > 3000 or jsonb_typeof(p_cfg -> 'p') <> 'array' or jsonb_array_length(p_cfg -> 'p') not between 1 and 12 then raise exception 'bad mode'; end if;
  if (select count(*) from so_modes where user_id = auth.uid() and not removed) >= 20 then raise exception 'too many'; end if;
  insert into so_modes (user_id, title, kind, cfg) values (auth.uid(), btrim(p_title), p_kind, p_cfg) returning id into i; return i; end $$;
create or replace function so_mode_del(p_id uuid) returns void language plpgsql security definer set search_path to 'public' as $$
begin update so_modes set removed = true where id = p_id and (user_id = auth.uid() or coalesce(can_grant_premium(), false)); if not found then raise exception 'not yours'; end if; end $$;
-- p_low: лучше меньше (время) или больше (очки)
create or replace function so_run(p_mode text, p_val numeric, p_low boolean) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare old numeric; begin if not so_on() then raise exception 'closed'; end if; if p_mode !~ '^[a-z0-9-]{2,40}$' or p_val is null or p_val < 0 or p_val > 100000 then raise exception 'bad run'; end if;
  select best into old from so_runs where mode = p_mode and user_id = auth.uid();
  insert into so_runs as r (mode, user_id, best) values (p_mode, auth.uid(), p_val) on conflict (mode, user_id) do update set plays = r.plays + 1, updated_at = now(), best = case when p_low then least(r.best, excluded.best) else greatest(r.best, excluded.best) end;
  if p_mode ~ '^[0-9a-f-]{36}$' then update so_modes set plays = plays + 1 where id = p_mode::uuid; end if;
  return jsonb_build_object('old', old, 'top', (select coalesce(jsonb_agg(jsonb_build_object('u', user_id, 'b', best) order by case when p_low then best else -best end), '[]') from (select * from so_runs where mode = p_mode order by case when p_low then best else -best end limit 10) t)); end $$;

create or replace function so_routes_() returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if; return (select coalesce(jsonb_agg(jsonb_build_object('id', id, 'u', user_id, 'title', title, 'pts', pts) order by created_at desc), '[]') from (select * from so_routes where not removed order by created_at desc limit 100) r); end $$;
create or replace function so_route_save(p_title text, p_pts jsonb) returns uuid language plpgsql security definer set search_path to 'public' as $$
declare i uuid; begin if not so_on() then raise exception 'closed'; end if; if jsonb_typeof(p_pts) <> 'array' or jsonb_array_length(p_pts) not between 2 and 12 or length(p_pts::text) > 3000 then raise exception 'bad route'; end if;
  if (select count(*) from so_routes where user_id = auth.uid() and not removed) >= 20 then raise exception 'too many'; end if;
  insert into so_routes (user_id, title, pts) values (auth.uid(), btrim(p_title), p_pts) returning id into i; return i; end $$;
create or replace function so_route_del(p_id uuid) returns void language plpgsql security definer set search_path to 'public' as $$
begin update so_routes set removed = true where id = p_id and (user_id = auth.uid() or coalesce(can_grant_premium(), false)); if not found then raise exception 'not yours'; end if; end $$;

do $$ declare f record; begin for f in select p.oid::regprocedure s, p.proname from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'so\_%' loop
  execute format('revoke all on function %s from public, anon, authenticated', f.s); if f.proname <> 'so_json' then execute format('grant execute on function %s to authenticated', f.s); end if; end loop; end $$;

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types) values ('posts', 'posts', true, 20971520, array['image/jpeg','image/png','image/webp','image/gif','video/mp4','video/quicktime','video/webm']) on conflict (id) do nothing;
drop policy if exists "soc uploads own media" on storage.objects;
create policy "soc uploads own media" on storage.objects for insert to authenticated with check (bucket_id = 'posts' and (storage.foldername(name))[1] = auth.uid()::text and so_on());

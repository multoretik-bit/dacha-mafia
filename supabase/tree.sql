-- 21.12.2026 Ёлка желаний: каждый вешает одну игрушку, дарит любому дачнику пожелание под ёлку.
-- Пожелание видит только получатель и только с полуночи 01.01.2027 по Пхукету. Пока открыто владельцу: tree_on().
-- Открыть всем:  update app_flags set on_ = true where key = 'tree';

insert into app_flags (key, on_) values ('tree', false) on conflict do nothing;

create table if not exists public.tree_toys (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references profiles(id) on delete cascade,
  kind text not null check (kind in ('ball', 'drop', 'icicle', 'star', 'bell', 'cone', 'heart', 'lantern', 'pineapple', 'coconut', 'palm', 'flamingo', 'tuktuk', 'flipflops', 'surf', 'house', 'mask', 'tomato', 'globe', 'ticket')),
  size smallint not null check (size between 1 and 3),
  c1 text not null check (c1 ~ '^#[0-9A-Fa-f]{6}$'),
  c2 text not null check (c2 ~ '^#[0-9A-Fa-f]{6}$'),
  pat text not null default 'none' check (pat in ('none', 'stripe', 'dots', 'snow', 'zig')),
  x real not null, y real not null,
  created_at timestamptz not null default now(),
  moved_at timestamptz not null default now()
);
create index if not exists tree_toys_user on tree_toys (user_id);
alter table public.tree_toys enable row level security;

create table if not exists public.tree_gifts (
  id uuid primary key default gen_random_uuid(),
  from_id uuid not null references profiles(id) on delete cascade,
  to_id uuid not null references profiles(id) on delete cascade,
  body text not null check (length(body) between 1 and 400),
  wrap text not null check (wrap ~ '^#[0-9A-Fa-f]{6}$'),
  ribbon text not null check (ribbon ~ '^#[0-9A-Fa-f]{6}$'),
  anon boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  opened_at timestamptz, notified_at timestamptz,
  unique (from_id, to_id)
);
create index if not exists tree_gifts_to on tree_gifts (to_id);
alter table public.tree_gifts enable row level security;

create or replace function public.tree_open_at() returns timestamptz language sql immutable as $$ select '2027-01-01 00:00:00+07'::timestamptz $$;
create or replace function public.tree_close_at() returns timestamptz language sql immutable as $$ select '2027-01-01 00:00:00+07'::timestamptz $$;

create or replace function public.tree_on() returns boolean language sql stable security definer set search_path to 'public' as $$
  select has_world() and (coalesce((select on_ from app_flags where key = 'tree'), false) or can_grant_premium())
$$;

drop policy if exists "tree toys read" on public.tree_toys;
create policy "tree toys read" on public.tree_toys for select to authenticated using (tree_on());
revoke all on public.tree_toys, public.tree_gifts from anon, authenticated;
grant select on public.tree_toys to authenticated;

do $$ begin
  if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'tree_toys') then
    alter publication supabase_realtime add table public.tree_toys;
  end if;
end $$;

-- чем больше игрушек, тем ближе их можно вешать, дальше и внахлёст: места хватает всем (то же в trK на сайте)
create or replace function public.tree_scale(n bigint) returns double precision language sql immutable as $$ select greatest(0.2, least(1, 45.0 / greatest(n, 1)))::double precision $$;

-- контур ёлки по рисунку tree/scene.webp в координатах 400×600: высота → полуширина (из исходники карт/tree/geo.json)
create or replace function public.tree_inside(x real, y real) returns boolean language sql immutable as $$
  with p(i, py, pw) as (values (1, 113.6, 30.4), (2, 135.8, 59.9), (3, 158.1, 52.2), (4, 180.4, 64.5), (5, 202.6, 93.5), (6, 224.9, 72.9), (7, 247.2, 86.0), (8, 269.4, 116.9), (9, 291.7, 105.1), (10, 314.0, 95.4), (11, 336.2, 97.1), (12, 358.5, 129.9), (13, 380.8, 110.0), (14, 403.0, 123.9), (15, 425.3, 169.0), (16, 447.6, 162.4), (17, 469.8, 139.4))
  select coalesce((select abs(x - 199.5) <= a.pw + (b.pw - a.pw) * (y - a.py) / (b.py - a.py) from p a join p b on b.i = a.i + 1 where y >= a.py and y <= b.py order by a.i limit 1), false)
$$;

create or replace function public.tree_hang(kind_ text, size_ int, c1_ text, c2_ text, pat_ text, x_ real, y_ real, id_ uuid default null) returns uuid
language plpgsql security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); r_ real := case size_ when 1 then 10 when 2 then 13 else 16 end; out_ uuid; k_ double precision;
begin
  if not tree_on() then raise exception 'closed'; end if;
  if now() >= tree_close_at() then raise exception 'too late'; end if;
  if not tree_inside(x_, y_) then raise exception 'not on tree'; end if;
  perform pg_advisory_xact_lock(hashtext('tree'));
  if id_ is not null and not exists (select 1 from tree_toys where id = id_ and user_id = me_) then raise exception 'not yours'; end if;
  if id_ is null and exists (select 1 from tree_toys where user_id = me_) then raise exception 'three max'; end if;   -- одна игрушка на человека
  select tree_scale(count(*) + case when id_ is null then 1 else 0 end) into k_ from tree_toys;
  if exists (select 1 from tree_toys t where t.id is distinct from id_
      and sqrt(power(t.x - x_, 2) + power(t.y - y_, 2)) < 0.8 * k_ * (r_ + case t.size when 1 then 10 when 2 then 13 else 16 end)) then raise exception 'busy place'; end if;
  if id_ is null then
    insert into tree_toys (user_id, kind, size, c1, c2, pat, x, y) values (me_, kind_, size_, c1_, c2_, pat_, x_, y_) returning id into out_;
  else
    update tree_toys set kind = kind_, size = size_, c1 = c1_, c2 = c2_, pat = pat_, x = x_, y = y_, moved_at = now() where id = id_ returning id into out_;
  end if;
  return out_;
end $$;

-- снять свою; владелец может снять любую
create or replace function public.tree_unhang(id_ uuid) returns void language plpgsql security definer set search_path to 'public' as $$
begin
  if not tree_on() then raise exception 'closed'; end if;
  delete from tree_toys where id = id_ and (user_id = auth.uid() or can_grant_premium());
  if not found then raise exception 'not yours'; end if;
end $$;

create or replace function public.tree_gift_send(to_ uuid, body_ text, wrap_ text, ribbon_ text, anon_ boolean default false) returns uuid
language plpgsql security definer set search_path to 'public' as $$
declare t text := left(trim(coalesce(body_, '')), 400); id_ uuid;
begin
  if not tree_on() then raise exception 'closed'; end if;
  if now() >= tree_close_at() then raise exception 'too late'; end if;
  if t = '' then raise exception 'empty'; end if;
  if to_ is null or to_ = auth.uid() or not exists (select 1 from profiles where id = to_ and tg_id is not null and not coalesce(locked, false)) then raise exception 'bad person'; end if;
  if (select count(*) from tree_gifts where from_id = auth.uid() and updated_at > now() - interval '1 minute') >= 10 then raise exception 'too fast'; end if;
  insert into tree_gifts (from_id, to_id, body, wrap, ribbon, anon) values (auth.uid(), to_, t, wrap_, ribbon_, coalesce(anon_, false))
  on conflict (from_id, to_id) do update set body = excluded.body, wrap = excluded.wrap, ribbon = excluded.ribbon, anon = excluded.anon, updated_at = now()
  returning id into id_;
  return id_;
end $$;

-- забрать свой подарок можно только пока его не открыли
create or replace function public.tree_gift_drop(to_ uuid) returns void language plpgsql security definer set search_path to 'public' as $$
begin
  delete from tree_gifts where from_id = auth.uid() and to_id = to_ and opened_at is null;
  if not found then raise exception 'cannot'; end if;
end $$;

-- всё, что нужно экрану: игрушки читаются из таблицы, подарки — только здесь
create or replace function public.tree_state() returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); open_ boolean := now() >= tree_open_at();
begin
  if not tree_on() then return jsonb_build_object('on', false); end if;
  return jsonb_build_object('on', true, 'open', open_, 'open_at', tree_open_at(), 'close_at', tree_close_at(), 'now', now(),
    'total', (select count(*) from tree_gifts),
    'under', coalesce((select jsonb_agg(jsonb_build_object('w', wrap, 'r', ribbon, 'me', to_id = me_) order by created_at)
       from (select * from tree_gifts order by (to_id = me_) desc, created_at desc limit 40) g), '[]'),
    'mine', coalesce((select jsonb_agg(jsonb_build_object('id', id, 'w', wrap, 'r', ribbon, 'at', created_at, 'opened', opened_at,
        'body', case when open_ then body end, 'from', case when open_ and not anon then from_id end) order by created_at)
       from tree_gifts where to_id = me_), '[]'),
    'sent', coalesce((select jsonb_agg(jsonb_build_object('to', to_id, 'w', wrap, 'r', ribbon, 'body', body, 'anon', anon, 'opened', opened_at is not null) order by updated_at desc)
       from tree_gifts where from_id = me_), '[]'));
end $$;

create or replace function public.tree_gift_open(id_ uuid) returns void language sql security definer set search_path to 'public' as $$
  update tree_gifts set opened_at = now() where id = id_ and to_id = auth.uid() and opened_at is null and now() >= tree_open_at()
$$;

revoke execute on function public.tree_open_at(), public.tree_close_at(), public.tree_on(), public.tree_inside(real, real), public.tree_scale(bigint), public.tree_hang(text, int, text, text, text, real, real, uuid),
  public.tree_unhang(uuid), public.tree_gift_send(uuid, text, text, text, boolean), public.tree_gift_drop(uuid), public.tree_state(), public.tree_gift_open(uuid) from public, anon;
grant execute on function public.tree_open_at(), public.tree_close_at(), public.tree_on(), public.tree_inside(real, real), public.tree_scale(bigint), public.tree_hang(text, int, text, text, text, real, real, uuid),
  public.tree_unhang(uuid), public.tree_gift_send(uuid, text, text, text, boolean), public.tree_gift_drop(uuid), public.tree_state(), public.tree_gift_open(uuid) to authenticated, service_role;

-- в полночь 1 января по Пхукету (17:00 UTC 31.12) бот пишет всем, кому лежат подарки (функция сама молчит, если флаг выключен или дата не та):
-- select cron.schedule('dacha-tree-open', '0 17 31 12 *', $$ select net.http_post(url := '.../functions/v1/tg', headers := '{"Content-Type": "application/json"}'::jsonb,
--   body := jsonb_build_object('action', 'tree_open_notify', 'key', (select value from public.app_secrets where name = 'cron_key'))); $$);

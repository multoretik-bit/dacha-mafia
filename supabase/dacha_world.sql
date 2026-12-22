-- DACHA WORLD, игра (22.12.2026): сохранения, доступ, рейтинг, домики. Валюта игры (жемчуг) с Dacha Coins не связана.
-- Доступ: @tivishka, те, кому он открыл (dw_access), или все после app_flags 'dworld' = true.
create table if not exists dw_players (
  user_id uuid primary key references profiles(id) on delete cascade,
  look jsonb not null default '{}'::jsonb,
  save jsonb not null default '{}'::jsonb,
  lvl int not null default 1,
  wave int not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create table if not exists dw_access (user_id uuid primary key references profiles(id) on delete cascade, created_at timestamptz not null default now());
alter table dw_players enable row level security;
alter table dw_access enable row level security;
revoke all on dw_players, dw_access from anon, authenticated;

create or replace function dw_on() returns boolean language sql stable security definer set search_path = public as $$
  select auth.uid() is not null and exists (select 1 from profiles where id = auth.uid() and tg_id is not null and not coalesce(locked, false))
    and (coalesce(can_grant_premium(), false) or exists (select 1 from dw_access where user_id = auth.uid()) or coalesce((select on_ from app_flags where key = 'dworld'), false))
$$;

create or replace function dw_open() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare g boolean := coalesce(can_grant_premium(), false); r dw_players;
begin
  if not dw_on() then return jsonb_build_object('ok', false); end if;
  select * into r from dw_players where user_id = auth.uid();
  return jsonb_build_object('ok', true, 'open', coalesce((select on_ from app_flags where key = 'dworld'), false), 'save', r.save, 'look', r.look,
    'people', (select coalesce(jsonb_agg(x), '[]'::jsonb) from (
      select p.id, p.nick, d.look, d.lvl as lv, case when g then a.user_id is not null end as acc
      from profiles p left join dw_players d on d.user_id = p.id left join dw_access a on a.user_id = p.id
      where p.tg_id is not null and not coalesce(p.locked, false) order by (d.user_id is not null) desc, p.nick limit 250) x));
end $$;

create or replace function dw_save(p_save jsonb, p_look jsonb, p_lvl int, p_wave int) returns void language plpgsql security definer set search_path = public as $$
begin
  if not dw_on() then raise exception 'no access'; end if;
  if p_save is null or jsonb_typeof(p_save) <> 'object' or pg_column_size(p_save) > 40000 then raise exception 'bad save'; end if;
  if p_look is null or jsonb_typeof(p_look) <> 'object' or pg_column_size(p_look) > 1500 then raise exception 'bad look'; end if;
  insert into dw_players as d (user_id, look, save, lvl, wave) values (auth.uid(), p_look, p_save, least(greatest(coalesce(p_lvl, 1), 1), 999), least(greatest(coalesce(p_wave, 0), 0), 9999))
  on conflict (user_id) do update set look = excluded.look, save = excluded.save, lvl = excluded.lvl, wave = greatest(d.wave, excluded.wave), updated_at = now();
end $$;

create or replace function dw_home(p_id uuid) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('house', d.save -> 'house', 'home', d.save -> 'home') from dw_players d join profiles p on p.id = d.user_id where d.user_id = p_id and dw_on() and not coalesce(p.locked, false)
$$;

create or replace function dw_top() returns table (id uuid, nick text, lvl int, wave int) language sql stable security definer set search_path = public as $$
  select p.id, p.nick, d.lvl, d.wave from dw_players d join profiles p on p.id = d.user_id where dw_on() and not coalesce(p.locked, false) and (d.wave > 0 or d.lvl > 1) order by d.wave desc, d.lvl desc, d.updated_at limit 30
$$;

create or replace function dw_grant(p_id uuid, p_on boolean) returns void language plpgsql security definer set search_path = public as $$
begin
  if not coalesce(can_grant_premium(), false) then raise exception 'no access'; end if;
  if p_on then insert into dw_access (user_id) values (p_id) on conflict do nothing; else delete from dw_access where user_id = p_id; end if;
end $$;

revoke all on function dw_on(), dw_open(), dw_save(jsonb, jsonb, int, int), dw_home(uuid), dw_top(), dw_grant(uuid, boolean) from public, anon;
grant execute on function dw_on(), dw_open(), dw_save(jsonb, jsonb, int, int), dw_home(uuid), dw_top(), dw_grant(uuid, boolean) to authenticated;

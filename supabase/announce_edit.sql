-- 18.11.2026: разосланные анонсы можно править; ведущий даты назначается из анонса и из «изменить».
-- announces / announce_msgs пишет и читает только функция tg (service role); людям доступа нет.
create table if not exists public.announces (
  id uuid primary key default gen_random_uuid(),
  game text not null,
  event_id uuid,
  text text not null default '',
  has_media boolean not null default false,
  created_by uuid references public.profiles(id) on delete set null,
  created_at timestamptz not null default now(),
  edited_at timestamptz
);
create index if not exists announces_game_at on public.announces (game, created_at desc);
create table if not exists public.announce_msgs (
  announce_id uuid not null references public.announces(id) on delete cascade,
  chat_id bigint not null,
  message_id bigint not null,
  caption boolean not null default false,
  primary key (announce_id, chat_id, message_id)
);
alter table public.announces enable row level security;
alter table public.announce_msgs enable row level security;
revoke all on public.announces, public.announce_msgs from anon, authenticated, public;

-- ведущий даты: выбранный становится ведущим, прежние ведущие этой даты снимаются (как игроки они не записывались)
create or replace function public.set_date_host(g text, e uuid, u uuid)
returns void language plpgsql security definer set search_path to 'public' as $$
begin
  if g = 'mafia' then
    if not can_host() then raise exception 'hosts only'; end if;
    if not exists (select 1 from events where id = e) then raise exception 'no date'; end if;
    delete from signups where event_id = e and role = 'host' and user_id is distinct from u;
    if u is not null then insert into signups (event_id, user_id, role) values (e, u, 'host') on conflict (event_id, user_id) do update set role = 'host'; end if;
  elsif g in ('volley', 'foot', 'bunker') then
    if not can_sport_host(g) then raise exception 'hosts only'; end if;
    if not exists (select 1 from sport_events where id = e and sport = g) then raise exception 'no date'; end if;
    delete from sport_signups where event_id = e and role = 'host' and user_id is distinct from u;
    if u is not null then insert into sport_signups (event_id, user_id, role) values (e, u, 'host') on conflict (event_id, user_id) do update set role = 'host'; end if;
  else raise exception 'bad game'; end if;
end $$;
revoke all on function public.set_date_host(text, uuid, uuid) from public, anon;
grant execute on function public.set_date_host(text, uuid, uuid) to authenticated;

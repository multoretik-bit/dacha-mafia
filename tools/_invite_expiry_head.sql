-- 24.11.2026: приглашение в игру живёт 10 минут. Не ответил — оно сгорает: в приложении пропадает,
-- принять его уже нельзя (game_answer → 'expired'), бот удаляет своё сообщение с кнопкой.
-- Шахматы/шашки/морской бой: вызов → declined, result 'expired'. Столы (дурак, Ривер, магнат, 2 на 2): человек → lobby 'expired'
-- (собравший может позвать другого на его место); ждать больше некого — стол начинается с теми, кто сел (как раньше), или не собирается.
-- Стол, который так и не собрали за час, закрывается. «Ривер, собрать заранее» не сгорает — у него своё время.
-- Время приглашения каждого — world_games.lobby_at {uid: время}, ставит триггер при каждом новом 'invited'.
-- Чистит pg_cron раз в минуту: invites_sweep() и функция tg (invite_cleanup) через pg_net — она удаляет сообщения бота.
alter table public.world_games add column if not exists lobby_at jsonb not null default '{}'::jsonb;

create or replace function public.wg_lobby_at() returns trigger language plpgsql as $$
declare k text;
begin
  for k in select key from jsonb_each_text(coalesce(new.lobby, '{}'::jsonb)) where value = 'invited' loop
    if tg_op = 'INSERT' or coalesce(old.lobby->>k, '') <> 'invited' then
      new.lobby_at := coalesce(new.lobby_at, '{}'::jsonb) || jsonb_build_object(k, now());
    end if;
  end loop;
  return new;
end $$;
drop trigger if exists wg_lobby_at on public.world_games;
create trigger wg_lobby_at before insert or update of lobby on public.world_games for each row execute function public.wg_lobby_at();

-- ждёт ли u ответа на приглашение прямо сейчас
create or replace function public.invite_live(r world_games, u uuid) returns boolean language sql stable as $$
  select case
    when r.kind = 'poker' and coalesce((r.opts->>'plan')::boolean, false) then r.status = 'invite' and coalesce(r.lobby->>u::text, '') = 'invited'
    when r.kind in ('chess', 'checkers', 'sea') then r.status = 'invite' and r.b = u and r.created_at > now() - interval '10 minutes'
    else r.status in ('invite', 'active') and coalesce(r.lobby->>u::text, '') = 'invited'
      and coalesce((r.lobby_at->>u::text)::timestamptz, r.created_at) > now() - interval '10 minutes'
  end
$$;

create or replace function public.invites_sweep() returns int language plpgsql security definer set search_path to 'public' as $$
declare r world_games; n int := 0; m int; k text; lb jsonb; ps uuid[]; ch boolean;
begin
  -- сначала: стол, который так и не собрали за час, закрывается (а не начинается сам, когда сгорят последние приглашения)
  update world_games set status = 'declined', result = 'expired', ver = ver + 1, updated_at = now()
    where status = 'invite' and kind in ('durak', 'poker', 'magnat', 'sea2') and not coalesce((opts->>'plan')::boolean, false) and created_at < now() - interval '60 minutes';
  get diagnostics m = row_count;
  update world_games set status = 'declined', result = 'expired', ver = ver + 1, updated_at = now()
    where kind in ('chess', 'checkers', 'sea') and status = 'invite' and created_at < now() - interval '10 minutes';
  get diagnostics n = row_count;
  for r in select * from world_games where kind in ('durak', 'poker', 'magnat', 'sea2') and status in ('invite', 'active')
             and lobby::text like '%"invited"%' and not (kind = 'poker' and coalesce((opts->>'plan')::boolean, false)) for update skip locked loop
    lb := r.lobby; ps := r.players; ch := false;
    for k in select key from jsonb_each_text(r.lobby) where value = 'invited' loop
      if coalesce((r.lobby_at->>k)::timestamptz, r.created_at) < now() - interval '10 minutes' then
        lb := lb || jsonb_build_object(k, 'expired'); ch := true;
        if r.status = 'active' then ps := array_remove(ps, k::uuid); end if;   -- Ривер уже идёт: его просто нет за столом
      end if;
    end loop;
    if ch then
      update world_games set lobby = lb, players = ps, ver = ver + 1 where id = r.id; n := n + 1;
      if r.status = 'invite' and not exists (select 1 from jsonb_each_text(lb) where value = 'invited') then perform gm_begin(r.id); end if;
    end if;
  end loop;
  return n + m;
end $$;
revoke all on function public.invites_sweep() from public, anon;
grant execute on function public.invites_sweep() to authenticated;

-- сообщения бота с приглашениями: что убрать (сгорело или стол закрыли), а что просто забыть (человек принял)
create table if not exists public.game_invite_msgs (
  game_id uuid not null references public.world_games(id) on delete cascade,
  user_id uuid not null references public.profiles(id) on delete cascade,
  chat_id bigint not null,
  message_id bigint not null,
  sent_at timestamptz not null default now(),
  primary key (game_id, user_id, message_id)
);
alter table public.game_invite_msgs enable row level security;
revoke all on public.game_invite_msgs from anon, authenticated, public;

create or replace function public.invite_msgs_due() returns table (game_id uuid, user_id uuid, chat_id bigint, message_id bigint, drop_it boolean)
language sql stable security definer set search_path to 'public' as $$
  select m.game_id, m.user_id, m.chat_id, m.message_id,
    not (coalesce(w.lobby->>m.user_id::text, '') = 'in' or (w.kind in ('chess', 'checkers', 'sea') and w.b = m.user_id and w.status in ('active', 'done')))
  from game_invite_msgs m join world_games w on w.id = m.game_id
  where not invite_live(w, m.user_id) or m.sent_at < now() - interval '47 hours'
$$;
revoke all on function public.invite_msgs_due() from public, anon, authenticated;

-- ключ, с которым pg_cron зовёт функцию tg (лежит только в базе, людям не виден)
create table if not exists public.app_secrets (name text primary key, value text not null);
alter table public.app_secrets enable row level security;
revoke all on public.app_secrets from anon, authenticated, public;

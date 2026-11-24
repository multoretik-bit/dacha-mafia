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

-- ---------- текущие версии из базы + 'expired' ----------
CREATE OR REPLACE FUNCTION public.game_answer(g uuid, ok boolean)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; me_ uuid := auth.uid();
begin
  select * into r from world_games where id = g for update;
  if not found then raise exception 'not your invite'; end if;
  -- 24.11: на приглашение отвечают 10 минут — потом оно сгорает (и бот убирает своё сообщение)
  if ok and not invite_live(r, me_) and (coalesce(r.lobby->>me_::text, '') in ('invited', 'expired')
     or (r.kind in ('chess', 'checkers', 'sea') and r.status in ('invite', 'declined') and r.b = me_)) then raise exception 'expired'; end if;
  if r.kind in ('chess', 'checkers', 'sea') then
    if r.status <> 'invite' or r.b <> me_ then raise exception 'not your invite'; end if;
    if r.kind = 'sea' then
      update world_games set status = case when ok then 'active' else 'declined' end, turn = null,
        state = case when ok then jsonb_build_object('phase', 'place', 'ready', '{}'::jsonb) else state end, ver = ver + 1, updated_at = now() where id = g;
      return;
    end if;
    update world_games set status = case when ok then 'active' else 'declined' end, turn = case when ok then r.a else null end, updated_at = now() where id = g;
    return;
  end if;
  if coalesce(r.lobby->>me_::text, '') <> 'invited' then raise exception 'not your invite'; end if;
  if r.status = 'active' then
    -- «Ривер» is already on: sit down from the next hand with a full stack
    if r.kind <> 'poker' then raise exception 'already started'; end if;
    if ok then
      update world_games set lobby = lobby || jsonb_build_object(me_::text, 'in'),
        state = jsonb_set(state, array['chips', me_::text], to_jsonb(coalesce((state->>'stack')::int, 500)))
          || jsonb_build_object('log', (select left(coalesce(nullif(nick, ''), 'Дачник'), 18) from profiles where id = me_) || ' садится за стол — со следующей раздачи'),
        ver = ver + 1, updated_at = case when state->>'street' = 'result' then updated_at else now() end where id = g;
    else
      update world_games set lobby = lobby || jsonb_build_object(me_::text, 'declined'), players = array_remove(players, me_), ver = ver + 1 where id = g;
    end if;
    return;
  end if;
  if r.status <> 'invite' then raise exception 'not your invite'; end if;
  update world_games set lobby = lobby || jsonb_build_object(me_::text, case when ok then 'in' else 'declined' end), ver = ver + 1, updated_at = now() where id = g;
  select * into r from world_games where id = g;
  -- «Ривер»: two at the table — we start; durak: when everybody answered (or the host presses «начать»)
  if (r.kind = 'poker' and (select count(*) from jsonb_each_text(r.lobby) where value = 'in') >= 2)
     or not exists (select 1 from jsonb_each_text(r.lobby) where value = 'invited') then perform gm_begin(g); end if;
end $function$;

CREATE OR REPLACE FUNCTION public.game_add(g uuid, opps uuid[])
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; u uuid; lb jsonb; ps uuid[]; me_ uuid := auth.uid();
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind not in ('durak', 'poker', 'magnat') or not (r.status = 'invite' or (r.status = 'active' and r.kind = 'poker')) then raise exception 'not your game'; end if;
  if not (r.a = me_ or (r.kind = 'poker' and coalesce(r.lobby->>me_::text, '') = 'in')) then raise exception 'not your game'; end if;
  lb := r.lobby; ps := r.players;
  foreach u in array coalesce(opps, '{}') loop
    if u is null or (u = any(ps) and coalesce(lb->>u::text, '') not in ('declined', 'expired')) or not exists (select 1 from profiles where id = u and tg_id is not null) then continue; end if;
    if not u = any(ps) then ps := ps || u; end if;
    lb := lb || jsonb_build_object(u::text, 'invited');
  end loop;
  if array_length(ps, 1) > (case when r.kind = 'magnat' then 6 else 8 end) then raise exception 'too many players'; end if;
  update world_games set players = ps, lobby = lb, ver = ver + 1 where id = g;
end $function$;

CREATE OR REPLACE FUNCTION public.game_swap(g uuid, out_ uuid, in_ uuid)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare r world_games; lb jsonb; ps uuid[]; me_ uuid := auth.uid();
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind not in ('durak', 'poker', 'magnat', 'sea2') or not (r.status = 'invite' or (r.status = 'active' and r.kind = 'poker')) then raise exception 'not your game'; end if;
  if not (r.a = me_ or (r.kind = 'poker' and coalesce(r.lobby->>me_::text, '') = 'in')) then raise exception 'not your game'; end if;
  if out_ is null or out_ = r.a or coalesce(r.lobby->>out_::text, 'invited') not in ('invited', 'declined', 'expired') then raise exception 'already seated'; end if;
  -- в 2 на 2 место пустым не бывает: только замена
  if r.kind = 'sea2' and in_ is null then raise exception 'cannot invite'; end if;
  lb := r.lobby - out_::text; ps := array_remove(r.players, out_);
  if in_ is not null then
    if (in_ = any(ps) and coalesce(lb->>in_::text, '') not in ('declined', 'expired')) or not exists (select 1 from profiles where id = in_ and tg_id is not null) then raise exception 'cannot invite'; end if;
    if not in_ = any(ps) then
      -- the newcomer takes the same place in the circle (в 2 на 2 — и ту же команду)
      ps := array(select case when p = out_ then in_ else p end from unnest(r.players) with ordinality t(p, i) order by i);
    end if;
    lb := lb || jsonb_build_object(in_::text, 'invited');
  end if;
  if array_length(ps, 1) > (case when r.kind = 'magnat' then 6 when r.kind = 'sea2' then 4 else 8 end) then raise exception 'too many players'; end if;
  update world_games set players = ps, lobby = lb, ver = ver + 1 where id = g;
end $function$;

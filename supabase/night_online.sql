-- 16.12.2026: онлайн-игрок в мафии. Ночной ход отправляется с телефона, ведущий видит его в пульте и отвечает на проверки.
-- Пока только @tivishka. Открыть всем:  insert into app_flags values ('night', true) on conflict (key) do update set on_ = true;
create table if not exists public.night_moves (
  id uuid primary key default gen_random_uuid(),
  game_id uuid not null references public.games(id) on delete cascade,
  round int not null,
  seat int not null,
  user_id uuid not null references public.profiles(id) on delete cascade,
  kind text not null check (kind in ('maf','don','kom','pat','doc','kur','man','pri','own')),
  target int,                 -- место игрока; пусто = пропускает ход
  sent_at timestamptz not null default now(),
  seen_at timestamptz,        -- ход показан ведущему
  answer text check (answer in ('mafia','clean','kom','notkom','fail')),
  answered_at timestamptz,
  unique (game_id, round, seat, kind)
);
alter table public.night_moves enable row level security;
drop policy if exists "night moves: own and host" on public.night_moves;
create policy "night moves: own and host" on public.night_moves for select to authenticated using (user_id = auth.uid() or public.is_host(game_id));
revoke all on public.night_moves from anon, authenticated;
grant select on public.night_moves to authenticated;

create or replace function public.night_on(p uuid) returns boolean language sql stable security definer set search_path to 'public' as $$
  select p is not null and (coalesce((select on_ from app_flags where key = 'night'), false)
    or exists (select 1 from profiles where id = p and lower(tg_username) = 'tivishka'));
$$;

-- какие ходы есть у места
create or replace function public.night_kinds(role_id text, team text) returns text[] language sql immutable set search_path to 'public' as $$
  select array_remove(array[
    case when team = 'mafia' then 'maf' end,
    case when role_id in ('don','kom','pat','doc','kur','man','pri') then role_id end,
    case when role_id like 'c\_%' then 'own' end], null);
$$;

create or replace function public.night_state(g uuid) returns jsonb language sql stable security definer set search_path to 'public' as $$
  select jsonb_build_object(
    'on', night_on(auth.uid()),
    'mine', coalesce((select jsonb_agg(to_jsonb(m) order by m.round, m.sent_at) from night_moves m where m.game_id = g and m.user_id = auth.uid()), '[]'),
    'host', case when is_host(g) then jsonb_build_object(
      'online', coalesce((select jsonb_agg(s.seat order by s.seat) from seats s where s.game_id = g and night_on(s.user_id)), '[]'),
      'moves', coalesce((select jsonb_agg(to_jsonb(m) order by m.round, m.sent_at) from night_moves m where m.game_id = g), '[]')) end);
$$;

create or replace function public.night_move(g uuid, k text, t int) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); gm games; st seats; old_ night_moves;
begin
  if me_ is null then raise exception 'login'; end if;
  if not night_on(me_) then raise exception 'closed'; end if;
  select * into gm from games where id = g for share;
  if gm.id is null or gm.status <> 'live' then raise exception 'Игра уже закончилась'; end if;
  select * into st from seats where game_id = g and user_id = me_ limit 1;
  if st.id is null then raise exception 'Тебя нет в этой игре'; end if;
  if gm.phase is distinct from 'night' then raise exception 'Сейчас не ночь'; end if;
  if st.alive is false then raise exception 'Ты уже выбыл'; end if;
  if not (k = any (night_kinds(st.role_id, st.team))) then raise exception 'У твоей роли нет такого хода'; end if;
  if t is not null then
    if not exists (select 1 from seats where game_id = g and seat = t and alive is not false) then raise exception 'Этот игрок уже выбыл'; end if;
    if t = st.seat and k in ('don','kom','pat','kur','man') then raise exception 'Себя выбрать нельзя'; end if;
    if t = st.seat and k = 'doc' and exists (select 1 from night_moves where game_id = g and seat = st.seat and kind = 'doc' and target = t and round < gm.round) then
      raise exception 'Себя можно лечить один раз за игру'; end if;
  end if;
  select * into old_ from night_moves where game_id = g and round = gm.round and seat = st.seat and kind = k for update;
  if old_.answer is not null then raise exception 'Ведущий уже ответил'; end if;
  insert into night_moves (game_id, round, seat, user_id, kind, target) values (g, gm.round, st.seat, me_, k, t)
  on conflict (game_id, round, seat, kind) do update set target = excluded.target, user_id = excluded.user_id, sent_at = now(), seen_at = null
    where night_moves.answer is null;
  return night_state(g);
end $$;

create or replace function public.night_seen(ids uuid[]) returns void language sql security definer set search_path to 'public' as $$
  update night_moves set seen_at = now() where id = any (ids) and seen_at is null and is_host(game_id);
$$;

-- ответ на проверку: правду берёт сервер из раздачи; ok = false — ход не сработал (была любовница)
create or replace function public.night_answer(m uuid, ok boolean) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare mv night_moves; tg seats;
begin
  select * into mv from night_moves where id = m for update;
  if mv.id is null or not is_host(mv.game_id) then raise exception 'Отвечает только ведущий'; end if;
  if mv.kind not in ('kom','pat','don') or mv.target is null then raise exception 'На этот ход ответ не нужен'; end if;
  select * into tg from seats where game_id = mv.game_id and seat = mv.target;
  update night_moves set seen_at = coalesce(seen_at, now()), answered_at = now(), answer = case when not ok then 'fail'
    when mv.kind = 'don' then case when tg.role_id = 'kom' then 'kom' else 'notkom' end
    when tg.team = 'mafia' then 'mafia' else 'clean' end where id = m;
  return night_state(mv.game_id);
end $$;

revoke execute on function public.night_on(uuid), public.night_kinds(text, text), public.night_state(uuid), public.night_move(uuid, text, int), public.night_seen(uuid[]), public.night_answer(uuid, boolean) from public, anon, authenticated;
grant execute on function public.night_state(uuid), public.night_move(uuid, text, int), public.night_seen(uuid[]), public.night_answer(uuid, boolean) to authenticated, service_role;

do $$ begin
  if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'night_moves') then
    alter publication supabase_realtime add table public.night_moves; end if;
end $$;

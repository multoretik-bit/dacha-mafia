-- DACHA 06.12: «Нарды» (длинные) — онлайн вдвоём.
-- Доска в state.p: 24 пункта в абсолютных координатах, плюс = белые (a), минус = чёрные (b); state.off = [белые, чёрные] выброшено.
-- Белые идут 0 → 23 (голова 0, дом 18–23), чёрные — со сдвигом 12 (голова 12, дом 6–11).
-- Кости бросает только сервер (nardy_roll), ход проверяется: чужие шашки на месте, своих 15, путь короче не больше, чем дали кости.
alter table world_games drop constraint if exists world_games_kind_check;
alter table world_games add constraint world_games_kind_check check (kind in ('chess', 'checkers', 'durak', 'poker', 'shron', 'sea', 'magnat', 'sea2', 'nardy'));

create or replace function nardy_init() returns jsonb language sql immutable as $$
  select jsonb_build_object('p', (select jsonb_agg(case when i = 0 then 15 when i = 12 then -15 else 0 end order by i) from generate_series(0, 23) i),
    'off', jsonb_build_array(0, 0), 'ft', jsonb_build_array(1, 1))
$$;

-- бросок костей: только тот, чей ход, и только один раз за ход
create or replace function nardy_roll(g uuid) returns jsonb language plpgsql security definer set search_path = public as $$
declare r world_games; d jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or auth.uid() not in (r.a, r.b) or r.kind <> 'nardy' then raise exception 'not your game'; end if;
  if r.status <> 'active' then raise exception 'game over'; end if;
  if r.turn <> auth.uid() then raise exception 'not your turn'; end if;
  if r.state ? 'dice' then return r.state->'dice'; end if;
  d := jsonb_build_array(1 + floor(random() * 6)::int, 1 + floor(random() * 6)::int);
  update world_games set state = state || jsonb_build_object('dice', d), ver = ver + 1, updated_at = now() where id = g;
  return d;
end $$;

create or replace function nardy_move(g uuid, st jsonb, v int) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); other uuid; mw boolean; ps jsonb; os jsonb; i int; x int; y int; t int;
  myc int := 0; pip0 int := 0; pip1 int := 0; offm int; offm0 int; offo int; offo0 int; total int; d jsonb; ft jsonb; mi int; mars boolean;
begin
  select * into r from world_games where id = g for update;
  if not found or me_ not in (r.a, r.b) or r.kind <> 'nardy' then raise exception 'not your game'; end if;
  if r.status <> 'active' then raise exception 'game over'; end if;
  if r.turn <> me_ then raise exception 'not your turn'; end if;
  if r.ver <> v then raise exception 'stale'; end if;
  if not (r.state ? 'dice') then raise exception 'roll first'; end if;
  if st is null or pg_column_size(st) > 4000 then raise exception 'bad state'; end if;
  mw := me_ = r.a; mi := case when mw then 0 else 1 end;
  ps := st->'p'; os := r.state->'p';
  if jsonb_typeof(ps) is distinct from 'array' or jsonb_array_length(ps) <> 24 or jsonb_typeof(st->'off') is distinct from 'array' then raise exception 'bad state'; end if;
  for i in 0..23 loop
    x := (ps->>i)::int; y := (os->>i)::int;
    t := case when mw then i else (i + 12) % 24 end;          -- место на моём пути
    if mw then
      if least(x, 0) <> least(y, 0) then raise exception 'bad state'; end if;   -- чужие шашки не трогаем
      myc := myc + greatest(x, 0); pip0 := pip0 + greatest(y, 0) * (24 - t); pip1 := pip1 + greatest(x, 0) * (24 - t);
    else
      if greatest(x, 0) <> greatest(y, 0) then raise exception 'bad state'; end if;
      myc := myc + greatest(-x, 0); pip0 := pip0 + greatest(-y, 0) * (24 - t); pip1 := pip1 + greatest(-x, 0) * (24 - t);
    end if;
  end loop;
  offm := (st->'off'->>mi)::int; offm0 := (r.state->'off'->>mi)::int;
  offo := (st->'off'->>(1 - mi))::int; offo0 := (r.state->'off'->>(1 - mi))::int;
  if offo <> offo0 or offm < offm0 or myc + offm <> 15 then raise exception 'bad state'; end if;
  d := r.state->'dice'; total := (d->>0)::int + (d->>1)::int; if d->>0 = d->>1 then total := total * 2; end if;
  if pip1 > pip0 or pip0 - pip1 > total then raise exception 'bad move'; end if;
  ft := coalesce(r.state->'ft', '[1,1]'::jsonb); ft := jsonb_set(ft, array[mi::text], '0'::jsonb);
  st := jsonb_build_object('p', ps, 'off', st->'off', 'ft', ft, 'ld', d, 'by', case when mw then 'w' else 'b' end,
    'last', coalesce(st->'last', '[]'::jsonb), 'n', coalesce((r.state->>'n')::int, 0) + 1);
  other := case when mw then r.b else r.a end;
  if offm < 15 then
    update world_games set state = st, ver = ver + 1, turn = other, updated_at = now() where id = g;
    return;
  end if;
  mars := offo = 0;   -- соперник не выбросил ни одной — марс, победа вдвойне
  update world_games set state = st || jsonb_build_object('mars', mars), ver = ver + 1, turn = null, status = 'done',
    result = case when mars then 'mars' else 'win' end, winner = me_, updated_at = now() where id = g;
  perform world_xp(me_, case when mars then 45 else 30 end); perform world_xp(other, 10);
end $$;

revoke all on function nardy_roll(uuid) from public, anon;
grant execute on function nardy_roll(uuid) to authenticated;
revoke all on function nardy_move(uuid, jsonb, int) from public, anon, authenticated;
revoke all on function nardy_init() from public, anon;

CREATE OR REPLACE FUNCTION public.game_answer(g uuid, ok boolean)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; me_ uuid := auth.uid(); da int; db int;
begin
  select * into r from world_games where id = g for update;
  if not found then raise exception 'not your invite'; end if;
  -- 24.11: на приглашение отвечают 10 минут — потом оно сгорает (и бот убирает своё сообщение)
  if ok and not invite_live(r, me_) and (coalesce(r.lobby->>me_::text, '') in ('invited', 'expired')
     or (r.kind in ('chess', 'checkers', 'nardy', 'sea') and r.status in ('invite', 'declined') and r.b = me_)) then raise exception 'expired'; end if;
  if r.kind in ('chess', 'checkers', 'nardy', 'sea') then
    if r.status <> 'invite' or r.b <> me_ then raise exception 'not your invite'; end if;
    if r.kind = 'sea' then
      update world_games set status = case when ok then 'active' else 'declined' end, turn = null,
        state = case when ok then jsonb_build_object('phase', 'place', 'ready', '{}'::jsonb) else state end, ver = ver + 1, updated_at = now() where id = g;
      return;
    end if;
    if r.kind = 'nardy' and ok then
      loop da := 1 + floor(random() * 6)::int; db := 1 + floor(random() * 6)::int; exit when da <> db; end loop;
      update world_games set status = 'active', turn = case when da > db then r.a else r.b end,
        state = nardy_init() || jsonb_build_object('start', jsonb_build_array(da, db)), ver = ver + 1, updated_at = now() where id = g;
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

CREATE OR REPLACE FUNCTION public.game_move(g uuid, st jsonb, v integer, fin text DEFAULT NULL::text, win uuid DEFAULT NULL::uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; other uuid;
begin
  select * into r from world_games where id = g for update;
  if not found or auth.uid() not in (r.a, r.b) then raise exception 'not your game'; end if;
  if r.kind = 'durak' then raise exception 'use durak_play'; end if;
  if r.kind = 'sea' then raise exception 'use sea_fire'; end if;
  if r.kind = 'nardy' then perform nardy_move(g, st, v); return; end if;
  if r.kind not in ('chess', 'checkers') then raise exception 'bad kind'; end if;
  if r.status <> 'active' then raise exception 'game over'; end if;
  if r.turn <> auth.uid() then raise exception 'not your turn'; end if;
  if r.ver <> v then raise exception 'stale'; end if;
  if st is null or pg_column_size(st) > 8000 then raise exception 'bad state'; end if;
  other := case when auth.uid() = r.a then r.b else r.a end;
  if fin is null then
    update world_games set state = st, ver = ver + 1, turn = other, updated_at = now() where id = g;
  else
    if fin not in ('win', 'draw') or (fin = 'win' and win not in (r.a, r.b)) then raise exception 'bad result'; end if;
    update world_games set state = st, ver = ver + 1, turn = null, status = 'done', result = fin, winner = case when fin = 'win' then win end, updated_at = now() where id = g;
    if fin = 'win' then perform world_xp(win, 30); perform world_xp(case when win = r.a then r.b else r.a end, 10);
    else perform world_xp(r.a, 15); perform world_xp(r.b, 15); end if;
  end if;
end $function$;

CREATE OR REPLACE FUNCTION public.game_resign(g uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; w uuid; me_ uuid := auth.uid(); p uuid; st jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or not (me_ = r.a or me_ = r.b or me_ = any(r.players)) or r.status not in ('active', 'invite') then raise exception 'not your game'; end if;
  if r.status = 'invite' then
    if r.kind in ('chess', 'checkers', 'nardy', 'sea') or me_ = r.a then update world_games set status = 'declined', updated_at = now() where id = g; return; end if;
    update world_games set lobby = lobby || jsonb_build_object(me_::text, 'declined'), ver = ver + 1, updated_at = now() where id = g;
    if not exists (select 1 from jsonb_each_text((select lobby from world_games where id = g)) where value = 'invited') then perform gm_begin(g); end if;
    return;
  end if;
  -- 2 на 2: сдался один — проиграла его команда
  if r.kind = 'sea2' then perform sea2_end(g, 1 - (r.state->'teams'->>me_::text)::int, 'resign', me_); return; end if;
  if r.kind in ('chess', 'checkers', 'nardy', 'sea') then
    w := case when me_ = r.a then r.b else r.a end;
    update world_games set status = 'done', result = 'resign', winner = w, turn = null, ver = ver + 1, updated_at = now(),
      state = case when r.kind = 'sea' then state || jsonb_build_object('fleets', sea_fleets(g)) else state end where id = g;
    perform world_xp(w, 30); perform world_xp(me_, 5); return;
  end if;
  if r.kind = 'magnat' then
    st := mg_quit(r.state, me_, 'сдаётся — участки уходят банку');
    if r.turn = me_ then st := st || '{"phase":"next"}'::jsonb; end if;
    perform mg_commit(g, st, coalesce(r.turn, me_), r.turn = me_);
    return;
  end if;
  if r.kind = 'durak' then
    update world_games set status = 'done', result = 'resign', state = state || jsonb_build_object('loser', me_),
      winner = (select q from unnest(r.players) q where q <> me_ limit 1), turn = null, ver = ver + 1, updated_at = now() where id = g;
    foreach p in array r.players loop perform world_xp(p, case when p = me_ then 5 else 20 end); end loop;
    return;
  end if;
  if coalesce(r.lobby->>me_::text, 'in') = 'invited' then perform game_answer(g, false); return; end if;
  perform pk_leave(g, me_, 'ушёл из-за стола');
end $function$;

CREATE OR REPLACE FUNCTION public.game_timeout(g uuid)
 RETURNS boolean
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; w uuid; st jsonb; t uuid; p uuid; rd jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or not (auth.uid() = r.a or auth.uid() = r.b or auth.uid() = any(r.players)) or r.status <> 'active' then return false; end if;
  if r.kind = 'sea2' then return sea2_timeout(g); end if;
  if r.kind = 'poker' and r.state->>'street' = 'result' then
    if r.updated_at > now() - interval '4 seconds' then return false; end if;
    perform pk_deal(g); return true;
  end if;
  -- «Дачный магнат»: a minute of silence — the server makes the move for him (three times — he is out)
  if r.kind = 'magnat' then
    if r.turn is null or r.updated_at > now() - interval '1 minute' then return false; end if;
    perform mg_do(g, r.turn, 'auto'); return true;
  end if;
  if r.kind = 'sea' and r.state->>'phase' = 'place' then
    if r.updated_at > now() - interval '3 minutes' then return false; end if;
    rd := coalesce(r.state->'ready', '{}'::jsonb);
    if (rd ? r.a::text) = (rd ? r.b::text) then
      update world_games set status = 'declined', turn = null, ver = ver + 1, updated_at = now() where id = g; return true;
    end if;
    w := case when rd ? r.a::text then r.a else r.b end;
    update world_games set status = 'done', result = 'timeout', winner = w, turn = null, ver = ver + 1, updated_at = now(),
      state = state || jsonb_build_object('fleets', sea_fleets(g)) where id = g;
    perform world_xp(w, 30); perform world_xp(case when w = r.a then r.b else r.a end, 5);
    return true;
  end if;
  if r.turn is null or r.updated_at > now() - interval '1 minute' then return false; end if;
  t := r.turn; st := r.state;
  if r.kind in ('chess', 'checkers', 'nardy', 'sea') then
    w := case when t = r.a then r.b else r.a end;
    update world_games set status = 'done', result = 'timeout', winner = w, turn = null, ver = ver + 1, updated_at = now(),
      state = case when r.kind = 'sea' then state || jsonb_build_object('fleets', sea_fleets(g)) else state end where id = g;
    perform world_xp(w, 30); perform world_xp(case when w = r.a then r.b else r.a end, 5);
  elsif r.kind = 'durak' then
    if t = (st->>'def')::uuid or jsonb_array_length(st->'table') = 0 then
      update world_games set status = 'done', result = 'timeout', state = state || jsonb_build_object('loser', t),
        winner = (select q from unnest(r.players) q where q <> t limit 1), turn = null, ver = ver + 1, updated_at = now() where id = g;
      foreach p in array r.players loop perform world_xp(p, case when p = t then 5 else 20 end); end loop;
    else
      update world_games set state = state || jsonb_build_object('passed', coalesce(state->'passed', '[]'::jsonb) || to_jsonb(t::text)) where id = g;
      perform dk_settle(g);
    end if;
  else
    perform pk_leave(g, t, 'не походил за минуту — выбыл');
  end if;
  return true;
end $function$;

CREATE OR REPLACE FUNCTION public.games_rating()
 RETURNS TABLE(user_id uuid, kind text, played integer, wins integer)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select p, g.kind, count(*)::int,
    count(*) filter (where case when g.kind = 'durak' then g.state->>'loser' is not null and g.state->>'loser' <> p::text
      when g.kind = 'sea2' then g.state->'teams'->>p::text = g.state->>'wt' else g.winner = p end)::int
  from world_games g, unnest(case when coalesce(array_length(g.players, 1), 0) > 0 then g.players else array[g.a, g.b] end) p
  where g.status = 'done' and g.kind in ('chess', 'checkers', 'nardy', 'durak', 'poker', 'sea', 'magnat', 'sea2') and p is not null
  group by p, g.kind
$function$;

CREATE OR REPLACE FUNCTION public.invite_live(r world_games, u uuid)
 RETURNS boolean
 LANGUAGE sql
 STABLE
AS $function$
  select case
    when r.kind = 'poker' and coalesce((r.opts->>'plan')::boolean, false) then r.status = 'invite' and coalesce(r.lobby->>u::text, '') = 'invited'
    when r.kind in ('chess', 'checkers', 'nardy', 'sea') then r.status = 'invite' and r.b = u and r.created_at > now() - interval '10 minutes'
    else r.status in ('invite', 'active') and coalesce(r.lobby->>u::text, '') = 'invited'
      and coalesce((r.lobby_at->>u::text)::timestamptz, r.created_at) > now() - interval '10 minutes'
  end
$function$;

CREATE OR REPLACE FUNCTION public.invite_msgs_due()
 RETURNS TABLE(game_id uuid, user_id uuid, chat_id bigint, message_id bigint, drop_it boolean)
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select m.game_id, m.user_id, m.chat_id, m.message_id,
    not (coalesce(w.lobby->>m.user_id::text, '') = 'in' or (w.kind in ('chess', 'checkers', 'nardy', 'sea') and w.b = m.user_id and w.status in ('active', 'done')))
  from game_invite_msgs m join world_games w on w.id = m.game_id
  where not invite_live(w, m.user_id) or m.sent_at < now() - interval '47 hours'
$function$;

CREATE OR REPLACE FUNCTION public.invites_sweep()
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; n int := 0; m int; k text; lb jsonb; ps uuid[]; ch boolean;
begin
  -- сначала: стол, который так и не собрали за час, закрывается (а не начинается сам, когда сгорят последние приглашения)
  update world_games set status = 'declined', result = 'expired', ver = ver + 1, updated_at = now()
    where status = 'invite' and kind in ('durak', 'poker', 'magnat', 'sea2') and not coalesce((opts->>'plan')::boolean, false) and created_at < now() - interval '60 minutes';
  get diagnostics m = row_count;
  update world_games set status = 'declined', result = 'expired', ver = ver + 1, updated_at = now()
    where kind in ('chess', 'checkers', 'nardy', 'sea') and status = 'invite' and created_at < now() - interval '10 minutes';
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
end $function$;

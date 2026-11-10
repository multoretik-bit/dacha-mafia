-- 10.11.2026: «Морской бой» в DACHA WORLD — партия на двоих.
-- Флот каждого лежит в sea_fleet: видна только своя строка, соперник узнаёт о кораблях лишь по выстрелам.
-- state: phase place|fire, ready {uid:true}, shots {uid:{"клетка":"m|h|k|o"}} — выстрелы этого игрока по чужому полю,
-- sunk {uid:[[клетки]]} — какие чужие корабли он потопил, last {by,c,res}, first — кто стрелял первым, fleets — оба флота после конца.
-- Попал — стреляешь ещё; вокруг потопленного корабля клетки отмечаются сами (o). 3 минуты на расстановку, минута на ход.
alter table world_games drop constraint if exists world_games_kind_check;
alter table world_games add constraint world_games_kind_check check (kind in ('chess', 'checkers', 'durak', 'poker', 'shron', 'sea'));

create table if not exists sea_fleet (
  game_id uuid not null references world_games(id) on delete cascade,
  user_id uuid not null references profiles(id) on delete cascade,
  ships jsonb not null,
  primary key (game_id, user_id)
);
alter table sea_fleet enable row level security;
drop policy if exists "own fleet" on sea_fleet;
create policy "own fleet" on sea_fleet for select using (user_id = auth.uid());
revoke all on sea_fleet from anon;
revoke insert, update, delete on sea_fleet from authenticated;
grant select on sea_fleet to authenticated;

-- 10 ships 4,3,3,2,2,2,1,1,1,1: straight, inside 10×10, not touching even by a corner
create or replace function sea_check(ships jsonb) returns boolean language plpgsql immutable as $$
declare s jsonb; cells int[]; allc int[] := '{}'; sizes int[] := '{}'; c int; o int; n int; i int; horiz boolean;
begin
  if ships is null or jsonb_typeof(ships) <> 'array' or jsonb_array_length(ships) <> 10 then return false; end if;
  for s in select value from jsonb_array_elements(ships) loop
    if jsonb_typeof(s) <> 'array' then return false; end if;
    if exists (select 1 from jsonb_array_elements(s) v where jsonb_typeof(v) <> 'number') then return false; end if;
    cells := array(select (v)::numeric::int from jsonb_array_elements_text(s) v order by 1);
    n := coalesce(array_length(cells, 1), 0);
    if n < 1 or n > 4 then return false; end if;
    if exists (select 1 from unnest(cells) q where q < 0 or q > 99) then return false; end if;
    horiz := n = 1 or cells[2] - cells[1] = 1;
    for i in 2..n loop
      if horiz and (cells[i] - cells[i - 1] <> 1 or cells[i] / 10 <> cells[1] / 10) then return false; end if;
      if not horiz and cells[i] - cells[i - 1] <> 10 then return false; end if;
    end loop;
    foreach c in array cells loop
      foreach o in array allc loop
        if abs(c / 10 - o / 10) <= 1 and abs(c % 10 - o % 10) <= 1 then return false; end if;
      end loop;
    end loop;
    allc := allc || cells; sizes := sizes || n;
  end loop;
  return (select array_agg(z order by z desc) from unnest(sizes) z) = array[4, 3, 3, 2, 2, 2, 1, 1, 1, 1];
end $$;

create or replace function sea_fleets(g uuid) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_object_agg(user_id::text, ships), '{}'::jsonb) from sea_fleet where game_id = g
$$;
revoke all on function sea_fleets(uuid) from public, anon, authenticated;

create or replace function sea_place(g uuid, ships jsonb) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; first_ uuid;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'sea' or me_ is null or me_ not in (r.a, r.b) then raise exception 'not your game'; end if;
  if r.status <> 'active' or coalesce(r.state->>'phase', '') <> 'place' then raise exception 'not now'; end if;
  if coalesce(r.state->'ready', '{}'::jsonb) ? me_::text then raise exception 'already'; end if;
  if not sea_check(ships) then raise exception 'bad fleet'; end if;
  insert into sea_fleet (game_id, user_id, ships) values (g, me_, ships)
    on conflict (game_id, user_id) do update set ships = excluded.ships;
  st := r.state || jsonb_build_object('ready', coalesce(r.state->'ready', '{}'::jsonb) || jsonb_build_object(me_::text, true));
  if (st->'ready') ? r.a::text and (st->'ready') ? r.b::text then
    first_ := case when random() < 0.5 then r.a else r.b end;
    st := st || jsonb_build_object('phase', 'fire', 'first', first_, 'n', 0,
      'shots', jsonb_build_object(r.a::text, '{}'::jsonb, r.b::text, '{}'::jsonb),
      'sunk', jsonb_build_object(r.a::text, '[]'::jsonb, r.b::text, '[]'::jsonb));
    update world_games set state = st, turn = first_, ver = ver + 1, updated_at = now() where id = g;
  else
    -- the placing clock keeps running for the other one
    update world_games set state = st, ver = ver + 1 where id = g;
  end if;
end $$;

-- one shot: m — мимо, h — ранил (стреляй ещё), k — потопил; returns the result
create or replace function sea_fire(g uuid, c int) returns text language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); opp uuid; st jsonb; sh jsonb; fl jsonb; s jsonb; ship jsonb; res text; x int; nb int;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'sea' or me_ is null or me_ not in (r.a, r.b) then raise exception 'not your game'; end if;
  if r.status <> 'active' or coalesce(r.state->>'phase', '') <> 'fire' then raise exception 'not now'; end if;
  if r.turn is distinct from me_ then raise exception 'not your turn'; end if;
  if c is null or c < 0 or c > 99 then raise exception 'bad target'; end if;
  opp := case when me_ = r.a then r.b else r.a end;
  st := r.state; sh := coalesce(st->'shots'->me_::text, '{}'::jsonb);
  if sh ? c::text then raise exception 'already'; end if;
  select ships into fl from sea_fleet where game_id = g and user_id = opp;
  for s in select value from jsonb_array_elements(coalesce(fl, '[]'::jsonb)) loop
    if s @> jsonb_build_array(c) then ship := s; end if;
  end loop;
  if ship is null then
    res := 'm'; sh := sh || jsonb_build_object(c::text, 'm');
  else
    sh := sh || jsonb_build_object(c::text, 'h');
    if exists (select 1 from jsonb_array_elements_text(ship) v where not sh ? v) then
      res := 'h';
    else
      res := 'k';
      for x in select v::int from jsonb_array_elements_text(ship) v loop sh := sh || jsonb_build_object(x::text, 'k'); end loop;
      for x in select v::int from jsonb_array_elements_text(ship) v loop
        for nb in select (x / 10 + dr) * 10 + (x % 10 + dc) from generate_series(-1, 1) dr, generate_series(-1, 1) dc
                  where x / 10 + dr between 0 and 9 and x % 10 + dc between 0 and 9 loop
          if not sh ? nb::text then sh := sh || jsonb_build_object(nb::text, 'o'); end if;
        end loop;
      end loop;
      st := jsonb_set(st, array['sunk', me_::text], coalesce(st->'sunk'->me_::text, '[]'::jsonb) || jsonb_build_array(ship));
    end if;
  end if;
  st := jsonb_set(st, array['shots', me_::text], sh)
    || jsonb_build_object('last', jsonb_build_object('by', me_, 'c', c, 'res', res), 'n', coalesce((st->>'n')::int, 0) + 1);
  if jsonb_array_length(coalesce(st->'sunk'->me_::text, '[]'::jsonb)) >= 10 then
    st := st || jsonb_build_object('fleets', sea_fleets(g));
    update world_games set state = st, status = 'done', result = 'win', winner = me_, turn = null, ver = ver + 1, updated_at = now() where id = g;
    perform world_xp(me_, 30); perform world_xp(opp, 10);
  else
    update world_games set state = st, turn = case when res = 'm' then opp else me_ end, ver = ver + 1, updated_at = now() where id = g;
  end if;
  return res;
end $$;

revoke all on function sea_place(uuid, jsonb) from public, anon;
revoke all on function sea_fire(uuid, int) from public, anon;
grant execute on function sea_place(uuid, jsonb) to authenticated;
grant execute on function sea_fire(uuid, int) to authenticated;

-- accepting a sea invite opens the placing phase
create or replace function game_answer(g uuid, ok boolean)
returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid();
begin
  select * into r from world_games where id = g for update;
  if not found then raise exception 'not your invite'; end if;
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
end $$;

create or replace function game_resign(g uuid)
returns void language plpgsql security definer set search_path = public as $$
declare r world_games; w uuid; me_ uuid := auth.uid(); p uuid;
begin
  select * into r from world_games where id = g for update;
  if not found or not (me_ = r.a or me_ = r.b or me_ = any(r.players)) or r.status not in ('active', 'invite') then raise exception 'not your game'; end if;
  if r.status = 'invite' then
    if r.kind in ('chess', 'checkers', 'sea') or me_ = r.a then update world_games set status = 'declined', updated_at = now() where id = g; return; end if;
    update world_games set lobby = lobby || jsonb_build_object(me_::text, 'declined'), ver = ver + 1, updated_at = now() where id = g;
    if not exists (select 1 from jsonb_each_text((select lobby from world_games where id = g)) where value = 'invited') then perform gm_begin(g); end if;
    return;
  end if;
  if r.kind in ('chess', 'checkers', 'sea') then
    w := case when me_ = r.a then r.b else r.a end;
    update world_games set status = 'done', result = 'resign', winner = w, turn = null, ver = ver + 1, updated_at = now(),
      state = case when r.kind = 'sea' then state || jsonb_build_object('fleets', sea_fleets(g)) else state end where id = g;
    perform world_xp(w, 30); perform world_xp(me_, 5); return;
  end if;
  if r.kind = 'durak' then
    update world_games set status = 'done', result = 'resign', state = state || jsonb_build_object('loser', me_),
      winner = (select q from unnest(r.players) q where q <> me_ limit 1), turn = null, ver = ver + 1, updated_at = now() where id = g;
    foreach p in array r.players loop perform world_xp(p, case when p = me_ then 5 else 20 end); end loop;
    return;
  end if;
  -- «Ривер»: a guest who has not sat down yet just leaves the list
  if coalesce(r.lobby->>me_::text, 'in') = 'invited' then perform game_answer(g, false); return; end if;
  perform pk_leave(g, me_, 'ушёл из-за стола');
end $$;

create or replace function game_timeout(g uuid)
returns boolean language plpgsql security definer set search_path = public as $$
declare r world_games; w uuid; st jsonb; t uuid; p uuid; rd jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or not (auth.uid() = r.a or auth.uid() = r.b or auth.uid() = any(r.players)) or r.status <> 'active' then return false; end if;
  if r.kind = 'poker' and r.state->>'street' = 'result' then
    if r.updated_at > now() - interval '4 seconds' then return false; end if;
    perform pk_deal(g); return true;
  end if;
  -- «Морской бой»: 3 minutes to place the fleet; whoever did not — loses (nobody did — the game is off)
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
  if r.kind in ('chess', 'checkers', 'sea') then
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
      -- a thrower does not have to throw: a minute of silence is a pass
      update world_games set state = state || jsonb_build_object('passed', coalesce(state->'passed', '[]'::jsonb) || to_jsonb(t::text)) where id = g;
      perform dk_settle(g);
    end if;
  else
    perform pk_leave(g, t, 'не походил за минуту — выбыл');
  end if;
  return true;
end $$;

-- chess-style move sending is not for the sea: shots go only through sea_fire
create or replace function game_move(g uuid, st jsonb, v int, fin text default null, win uuid default null)
returns void language plpgsql security definer set search_path = public as $$
declare r world_games; other uuid;
begin
  select * into r from world_games where id = g for update;
  if not found or auth.uid() not in (r.a, r.b) then raise exception 'not your game'; end if;
  if r.kind = 'durak' then raise exception 'use durak_play'; end if;
  if r.kind = 'sea' then raise exception 'use sea_fire'; end if;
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
end $$;

-- 21.11.2026: «Морской бой 2 на 2» — отдельный режим (kind 'sea2').
-- Две команды по двое. У команды одно поле 14×14 (клетка = ряд·14 + столбец, 0…195) и два обычных флота —
-- каждый расставляет свой (4,3,3,2,2,2,1,1,1,1), корабли не касаются ни своих, ни кораблей напарника.
-- Ходы (с 21.11 вечера): через одного — игрок одной команды, потом игрок другой (state.order = A1, B1, A2, B2); попал — стреляешь ещё.
-- Побеждает команда, потопившая все 20 кораблей. Команды по местам: players[1..2] — собравший и его напарник, [3..4] — соперники.
-- state: phase place|fire, ready {uid:true}, teams {uid:0|1}, order [4 uid], shots {"0":{клетка:m|h|k|o}, "1":{…}} — выстрелы команды
-- по чужому полю, sunk {"0":[[клетки]], "1":[…]}, last {by,c,res,t}, n, afk {uid:N} (3 пропуска подряд — команда проиграла), wt — победившая команда.
alter table world_games drop constraint if exists world_games_kind_check;
alter table world_games add constraint world_games_kind_check check (kind in ('chess', 'checkers', 'durak', 'poker', 'shron', 'sea', 'magnat', 'sea2'));

-- один флот на поле 14×14, не касается сам себя и кораблей напарника (other — его флот или null)
create or replace function public.sea2_check(ships jsonb, other jsonb) returns boolean language plpgsql immutable as $$
declare s jsonb; cells int[]; allc int[] := '{}'; mate int[] := '{}'; sizes int[] := '{}'; c int; o int; n int; i int; horiz boolean;
begin
  if ships is null or jsonb_typeof(ships) <> 'array' or jsonb_array_length(ships) <> 10 then return false; end if;
  if other is not null and jsonb_typeof(other) = 'array' then
    mate := array(select (v)::numeric::int from jsonb_array_elements(other) e, jsonb_array_elements_text(e.value) v);
  end if;
  for s in select value from jsonb_array_elements(ships) loop
    if jsonb_typeof(s) <> 'array' then return false; end if;
    if exists (select 1 from jsonb_array_elements(s) v where jsonb_typeof(v) <> 'number') then return false; end if;
    cells := array(select (v)::numeric::int from jsonb_array_elements_text(s) v order by 1);
    n := coalesce(array_length(cells, 1), 0);
    if n < 1 or n > 4 then return false; end if;
    if exists (select 1 from unnest(cells) q where q < 0 or q > 195) then return false; end if;
    horiz := n = 1 or cells[2] - cells[1] = 1;
    for i in 2..n loop
      if horiz and (cells[i] - cells[i - 1] <> 1 or cells[i] / 14 <> cells[1] / 14) then return false; end if;
      if not horiz and cells[i] - cells[i - 1] <> 14 then return false; end if;
    end loop;
    foreach c in array cells loop
      foreach o in array allc || mate loop
        if abs(c / 14 - o / 14) <= 1 and abs(c % 14 - o % 14) <= 1 then return false; end if;
      end loop;
    end loop;
    allc := allc || cells; sizes := sizes || n;
  end loop;
  return (select array_agg(z order by z desc) from unnest(sizes) z) = array[4, 3, 3, 2, 2, 2, 1, 1, 1, 1];
end $$;

-- кто стреляет после u (по кругу order)
create or replace function public.sea2_after(st jsonb, u uuid) returns uuid language sql immutable as $$
  select (st->'order'->>(((select q.i - 1 from jsonb_array_elements_text(st->'order') with ordinality q(v, i) where q.v = u::text limit 1) + 1)
    % jsonb_array_length(st->'order'))::int)::uuid
$$;

-- все за столом: команды по местам, расстановка
create or replace function public.sea2_start(g uuid) returns void language plpgsql security definer set search_path to 'public' as $$
declare r world_games; t jsonb := '{}'::jsonb; p uuid; i int;
begin
  select * into r from world_games where id = g;
  if coalesce(array_length(r.players, 1), 0) <> 4 or exists (select 1 from unnest(r.players) q where coalesce(r.lobby->>q::text, '') <> 'in') then return; end if;
  for i in 1..4 loop t := t || jsonb_build_object(r.players[i]::text, case when i <= 2 then 0 else 1 end); end loop;
  update world_games set status = 'active', b = null, turn = null, ver = ver + 1, updated_at = now(),
    state = jsonb_build_object('phase', 'place', 'ready', '{}'::jsonb, 'teams', t) where id = g;
end $$;

-- конец партии: победила команда wt; quitter — сдавшийся (ему +5 вместо +10)
create or replace function public.sea2_end(g uuid, wt int, res text, quitter uuid default null) returns void language plpgsql security definer set search_path to 'public' as $$
declare r world_games; p uuid; w uuid;
begin
  select * into r from world_games where id = g;
  select q into w from unnest(r.players) with ordinality x(q, i) where (r.state->'teams'->>q::text)::int = wt order by i limit 1;
  update world_games set status = 'done', result = res, winner = w, turn = null, ver = ver + 1, updated_at = now(),
    state = state || jsonb_build_object('wt', wt, 'fleets', sea_fleets(g)) where id = g;
  foreach p in array r.players loop
    perform world_xp(p, case when (r.state->'teams'->>p::text)::int = wt then 30 when p = quitter then 5 else 10 end);
  end loop;
end $$;

create or replace function public.sea2_place(g uuid, ships jsonb) returns void language plpgsql security definer set search_path to 'public' as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; tm int; mate uuid; other jsonb; t0 uuid[]; t1 uuid[]; ord uuid[];
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'sea2' or me_ is null or not me_ = any(r.players) then raise exception 'not your game'; end if;
  if r.status <> 'active' or coalesce(r.state->>'phase', '') <> 'place' then raise exception 'not now'; end if;
  if coalesce(r.state->'ready', '{}'::jsonb) ? me_::text then raise exception 'already'; end if;
  tm := (r.state->'teams'->>me_::text)::int;
  select q into mate from unnest(r.players) q where q <> me_ and (r.state->'teams'->>q::text)::int = tm;
  select f.ships into other from sea_fleet f where f.game_id = g and f.user_id = mate;
  if not sea2_check(ships, other) then
    raise exception '%', case when other is not null and sea2_check(ships, null) then 'touches mate' else 'bad fleet' end;
  end if;
  insert into sea_fleet (game_id, user_id, ships) values (g, me_, ships) on conflict (game_id, user_id) do update set ships = excluded.ships;
  st := r.state || jsonb_build_object('ready', coalesce(r.state->'ready', '{}'::jsonb) || jsonb_build_object(me_::text, true));
  if (select count(*) from jsonb_object_keys(st->'ready')) >= 4 then
    t0 := array(select q from unnest(r.players) with ordinality x(q, i) where (st->'teams'->>q::text)::int = 0 order by i);
    t1 := array(select q from unnest(r.players) with ordinality x(q, i) where (st->'teams'->>q::text)::int = 1 order by i);
    -- через одного: первая команда по жребию, дальше команды чередуются
    ord := case when random() < 0.5 then array[t0[1], t1[1], t0[2], t1[2]] else array[t1[1], t0[1], t1[2], t0[2]] end;
    st := st || jsonb_build_object('phase', 'fire', 'first', (st->'teams'->>ord[1]::text)::int, 'order', to_jsonb(ord), 'n', 0, 'afk', '{}'::jsonb,
      'shots', jsonb_build_object('0', '{}'::jsonb, '1', '{}'::jsonb), 'sunk', jsonb_build_object('0', '[]'::jsonb, '1', '[]'::jsonb));
    update world_games set state = st, turn = ord[1], ver = ver + 1, updated_at = now() where id = g;
  else
    update world_games set state = st, ver = ver + 1 where id = g;   -- часы расстановки идут дальше
  end if;
end $$;

-- флоты моей команды (мой и напарника): видно только своим
create or replace function public.sea2_ours(g uuid) returns jsonb language sql stable security definer set search_path to 'public' as $$
  select coalesce(jsonb_object_agg(f.user_id::text, f.ships), '{}'::jsonb) from sea_fleet f join world_games w on w.id = f.game_id
  where f.game_id = g and w.kind = 'sea2' and auth.uid() = any(w.players)
    and w.state->'teams'->>f.user_id::text = w.state->'teams'->>auth.uid()::text
$$;

create or replace function public.sea2_fire(g uuid, c int) returns text language plpgsql security definer set search_path to 'public' as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; tm int; sh jsonb; fl jsonb; s jsonb; ship jsonb; res text; x int; nb int;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'sea2' or me_ is null or not me_ = any(r.players) then raise exception 'not your game'; end if;
  if r.status <> 'active' or coalesce(r.state->>'phase', '') <> 'fire' then raise exception 'not now'; end if;
  if r.turn is distinct from me_ then raise exception 'not your turn'; end if;
  if c is null or c < 0 or c > 195 then raise exception 'bad target'; end if;
  st := r.state; tm := (st->'teams'->>me_::text)::int; sh := coalesce(st->'shots'->tm::text, '{}'::jsonb);
  if sh ? c::text then raise exception 'already'; end if;
  select coalesce(jsonb_agg(e.value), '[]'::jsonb) into fl from sea_fleet f, jsonb_array_elements(f.ships) e
    where f.game_id = g and (st->'teams'->>f.user_id::text)::int <> tm;
  for s in select value from jsonb_array_elements(fl) loop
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
        for nb in select (x / 14 + dr) * 14 + (x % 14 + dc) from generate_series(-1, 1) dr, generate_series(-1, 1) dc
                  where x / 14 + dr between 0 and 13 and x % 14 + dc between 0 and 13 loop
          if not sh ? nb::text then sh := sh || jsonb_build_object(nb::text, 'o'); end if;
        end loop;
      end loop;
      st := jsonb_set(st, array['sunk', tm::text], coalesce(st->'sunk'->tm::text, '[]'::jsonb) || jsonb_build_array(ship));
    end if;
  end if;
  st := jsonb_set(jsonb_set(st, array['shots', tm::text], sh), array['afk', me_::text], '0'::jsonb)
    || jsonb_build_object('last', jsonb_build_object('by', me_, 'c', c, 'res', res, 't', tm), 'n', coalesce((st->>'n')::int, 0) + 1);
  if jsonb_array_length(coalesce(st->'sunk'->tm::text, '[]'::jsonb)) >= 20 then
    update world_games set state = st where id = g;
    perform sea2_end(g, tm, 'win');
  else
    update world_games set state = st, turn = case when res = 'm' then sea2_after(st, me_) else me_ end, ver = ver + 1, updated_at = now() where id = g;
  end if;
  return res;
end $$;

-- 4 минуты на расстановку: не расставила команда — проиграла (обе — партия отменена);
-- минута без выстрела — ход переходит дальше, 3 пропуска подряд — команда проиграла
create or replace function public.sea2_timeout(g uuid) returns boolean language plpgsql security definer set search_path to 'public' as $$
declare r world_games; rd jsonb; bad0 boolean; bad1 boolean; t uuid; k int;
begin
  select * into r from world_games where id = g for update;
  if r.state->>'phase' = 'place' then
    if r.updated_at > now() - interval '4 minutes' then return false; end if;
    rd := coalesce(r.state->'ready', '{}'::jsonb);
    bad0 := exists (select 1 from unnest(r.players) q where (r.state->'teams'->>q::text)::int = 0 and not rd ? q::text);
    bad1 := exists (select 1 from unnest(r.players) q where (r.state->'teams'->>q::text)::int = 1 and not rd ? q::text);
    if bad0 and bad1 then update world_games set status = 'declined', turn = null, ver = ver + 1, updated_at = now() where id = g; return true; end if;
    if not bad0 and not bad1 then return false; end if;
    perform sea2_end(g, case when bad0 then 1 else 0 end, 'timeout'); return true;
  end if;
  if r.turn is null or r.updated_at > now() - interval '1 minute' then return false; end if;
  t := r.turn; k := coalesce((r.state->'afk'->>t::text)::int, 0) + 1;
  if k >= 3 then perform sea2_end(g, 1 - (r.state->'teams'->>t::text)::int, 'timeout'); return true; end if;
  update world_games set state = jsonb_set(state, array['afk', t::text], to_jsonb(k)) || jsonb_build_object('skip', jsonb_build_object('by', t, 'n', coalesce((state->>'n')::int, 0))),
    turn = sea2_after(r.state, t), ver = ver + 1, updated_at = now() where id = g;
  return true;
end $$;

revoke all on function public.sea2_check(jsonb, jsonb), public.sea2_after(jsonb, uuid), public.sea2_start(uuid), public.sea2_end(uuid, int, text, uuid), public.sea2_timeout(uuid) from public, anon, authenticated;
revoke all on function public.sea2_place(uuid, jsonb), public.sea2_fire(uuid, int), public.sea2_ours(uuid) from public, anon;
grant execute on function public.sea2_place(uuid, jsonb), public.sea2_fire(uuid, int), public.sea2_ours(uuid) to authenticated;

-- ---------- общие функции игр: текущие версии из базы + 'sea2' ----------
CREATE OR REPLACE FUNCTION public.game_create(k text, opps uuid[], o jsonb DEFAULT '{}'::jsonb)
 RETURNS uuid LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare id_ uuid; me_ uuid := auth.uid(); ps uuid[]; lb jsonb; stack int; mins int; u uuid; md text; mate uuid;
begin
  if not has_world() then raise exception 'no access'; end if;
  if k not in ('durak', 'poker', 'magnat', 'sea2') then raise exception 'bad kind'; end if;
  ps := array(select distinct x from unnest(opps) x where x is not null and x <> me_);
  if coalesce(array_length(ps, 1), 0) < 1 then raise exception 'bad opponent'; end if;
  if array_length(ps, 1) > (case when k = 'magnat' then 5 else 7 end) then raise exception 'too many players'; end if;
  if exists (select 1 from unnest(ps) x where not exists (select 1 from profiles where id = x and tg_id is not null)) then raise exception 'bad opponent'; end if;
  if (select count(*) from world_games where a = me_ and status = 'invite' and created_at > now() - interval '1 hour') >= 10 then raise exception 'too many'; end if;
  if k = 'sea2' then
    -- ровно трое: напарник встаёт вторым местом, соперники — третьим и четвёртым
    mate := nullif(o->>'mate', '')::uuid;
    if array_length(ps, 1) <> 3 or mate is null or not mate = any(ps) then raise exception 'need three'; end if;
    ps := array[mate] || array(select x from unnest(ps) x where x <> mate);
  end if;
  lb := jsonb_build_object(me_::text, 'in');
  foreach u in array ps loop lb := lb || jsonb_build_object(u::text, 'invited'); end loop;
  stack := coalesce((o->>'stack')::int, 500); if stack not in (300, 500, 1000, 2000) then stack := 500; end if;
  mins := coalesce((o->>'mins')::int, 0); if mins not in (0, 30, 45, 60, 90) then mins := 0; end if;
  md := o->>'mode';
  insert into world_games (kind, a, b, players, lobby, opts)
  values (k, me_, case when array_length(ps, 1) = 1 then ps[1] end, array[me_] || ps, lb,
    case when k = 'poker' and md = 'cash' then jsonb_build_object('stack', stack, 'mode', 'cash', 'grow', false, 'rebuy', true)
      when k = 'poker' and md = 'tour' then jsonb_build_object('stack', stack, 'mode', 'tour', 'grow', true, 'rebuy', true, 'rebuys', 3)
      when k = 'poker' then jsonb_build_object('stack', stack, 'grow', coalesce((o->>'grow')::boolean, true), 'rebuy', coalesce((o->>'rebuy')::boolean, true))
      when k = 'magnat' then jsonb_build_object('mins', mins)
      when k = 'durak' and coalesce((o->>'cheat')::boolean, false) then jsonb_build_object('cheat', true)
      when k = 'sea2' then jsonb_build_object('mate', mate)
      else '{}'::jsonb end)
  returning id into id_;
  return id_;
end $function$;

CREATE OR REPLACE FUNCTION public.gm_begin(g uuid)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare r world_games; ps uuid[]; keep uuid[];
begin
  select * into r from world_games where id = g;
  -- 2 на 2 начинается только вчетвером: кто отказался — собравший зовёт другого на его место
  if r.kind = 'sea2' then perform sea2_start(g); return; end if;
  ps := array(select p from unnest(r.players) with ordinality t(p, i) where r.lobby->>p::text = 'in' order by i);
  if coalesce(array_length(ps, 1), 0) < 2 then
    update world_games set status = 'declined', turn = null, updated_at = now() where id = g; return;
  end if;
  keep := case when r.kind = 'poker' then array(select p from unnest(r.players) with ordinality t(p, i) where coalesce(r.lobby->>p::text, '') in ('in', 'invited') order by i) else ps end;
  update world_games set players = keep, status = 'active', b = case when array_length(keep, 1) = 2 then keep[2] else null end, updated_at = now() where id = g;
  if r.kind = 'durak' then perform durak_deal(g); elsif r.kind = 'magnat' then perform mg_start(g); else perform pk_start(g); end if;
end $function$;

CREATE OR REPLACE FUNCTION public.game_start(g uuid)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare r world_games;
begin
  select * into r from world_games where id = g for update;
  if not found or r.a <> auth.uid() or r.status <> 'invite' or r.kind not in ('durak', 'poker', 'magnat', 'sea2') then raise exception 'not your game'; end if;
  if (select count(*) from jsonb_each_text(r.lobby) where value = 'in') < (case when r.kind = 'sea2' then 4 else 2 end) then raise exception 'need two'; end if;
  perform gm_begin(g);
end $function$;

CREATE OR REPLACE FUNCTION public.game_swap(g uuid, out_ uuid, in_ uuid)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare r world_games; lb jsonb; ps uuid[]; me_ uuid := auth.uid();
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind not in ('durak', 'poker', 'magnat', 'sea2') or not (r.status = 'invite' or (r.status = 'active' and r.kind = 'poker')) then raise exception 'not your game'; end if;
  if not (r.a = me_ or (r.kind = 'poker' and coalesce(r.lobby->>me_::text, '') = 'in')) then raise exception 'not your game'; end if;
  if out_ is null or out_ = r.a or coalesce(r.lobby->>out_::text, 'invited') not in ('invited', 'declined') then raise exception 'already seated'; end if;
  -- в 2 на 2 место пустым не бывает: только замена
  if r.kind = 'sea2' and in_ is null then raise exception 'cannot invite'; end if;
  lb := r.lobby - out_::text; ps := array_remove(r.players, out_);
  if in_ is not null then
    if (in_ = any(ps) and coalesce(lb->>in_::text, '') <> 'declined') or not exists (select 1 from profiles where id = in_ and tg_id is not null) then raise exception 'cannot invite'; end if;
    if not in_ = any(ps) then
      -- the newcomer takes the same place in the circle (в 2 на 2 — и ту же команду)
      ps := array(select case when p = out_ then in_ else p end from unnest(r.players) with ordinality t(p, i) order by i);
    end if;
    lb := lb || jsonb_build_object(in_::text, 'invited');
  end if;
  if array_length(ps, 1) > (case when r.kind = 'magnat' then 6 when r.kind = 'sea2' then 4 else 8 end) then raise exception 'too many players'; end if;
  update world_games set players = ps, lobby = lb, ver = ver + 1 where id = g;
end $function$;

CREATE OR REPLACE FUNCTION public.game_resign(g uuid)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare r world_games; w uuid; me_ uuid := auth.uid(); p uuid; st jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or not (me_ = r.a or me_ = r.b or me_ = any(r.players)) or r.status not in ('active', 'invite') then raise exception 'not your game'; end if;
  if r.status = 'invite' then
    if r.kind in ('chess', 'checkers', 'sea') or me_ = r.a then update world_games set status = 'declined', updated_at = now() where id = g; return; end if;
    update world_games set lobby = lobby || jsonb_build_object(me_::text, 'declined'), ver = ver + 1, updated_at = now() where id = g;
    if not exists (select 1 from jsonb_each_text((select lobby from world_games where id = g)) where value = 'invited') then perform gm_begin(g); end if;
    return;
  end if;
  -- 2 на 2: сдался один — проиграла его команда
  if r.kind = 'sea2' then perform sea2_end(g, 1 - (r.state->'teams'->>me_::text)::int, 'resign', me_); return; end if;
  if r.kind in ('chess', 'checkers', 'sea') then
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
 RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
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
      update world_games set state = state || jsonb_build_object('passed', coalesce(state->'passed', '[]'::jsonb) || to_jsonb(t::text)) where id = g;
      perform dk_settle(g);
    end if;
  else
    perform pk_leave(g, t, 'не походил за минуту — выбыл');
  end if;
  return true;
end $function$;

-- ходы «целым состоянием» — только шахматы и шашки (остальные игры ходят своими функциями на сервере)
CREATE OR REPLACE FUNCTION public.game_move(g uuid, st jsonb, v integer, fin text DEFAULT NULL::text, win uuid DEFAULT NULL::uuid)
 RETURNS void LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare r world_games; other uuid;
begin
  select * into r from world_games where id = g for update;
  if not found or auth.uid() not in (r.a, r.b) then raise exception 'not your game'; end if;
  if r.kind = 'durak' then raise exception 'use durak_play'; end if;
  if r.kind = 'sea' then raise exception 'use sea_fire'; end if;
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

CREATE OR REPLACE FUNCTION public.games_rating()
 RETURNS TABLE(user_id uuid, kind text, played integer, wins integer) LANGUAGE sql STABLE SECURITY DEFINER SET search_path TO 'public'
AS $function$
  select p, g.kind, count(*)::int,
    count(*) filter (where case when g.kind = 'durak' then g.state->>'loser' is not null and g.state->>'loser' <> p::text
      when g.kind = 'sea2' then g.state->'teams'->>p::text = g.state->>'wt' else g.winner = p end)::int
  from world_games g, unnest(case when coalesce(array_length(g.players, 1), 0) > 0 then g.players else array[g.a, g.b] end) p
  where g.status = 'done' and g.kind in ('chess', 'checkers', 'durak', 'poker', 'sea', 'magnat', 'sea2') and p is not null
  group by p, g.kind
$function$;

-- 21.11 (вечер): союзники видят корабли друг друга, пока расставляют. Черновик лежит в sea_fleet
-- (видно только своей команде через sea2_ours), ver +1 — у напарника обновляется поле; часы расстановки не трогаем.
create or replace function public.sea2_draft(g uuid, ships jsonb) returns void language plpgsql security definer set search_path to 'public' as $$
declare r world_games; me_ uuid := auth.uid(); tm int; mate uuid; other jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'sea2' or me_ is null or not me_ = any(r.players) then raise exception 'not your game'; end if;
  if r.status <> 'active' or coalesce(r.state->>'phase', '') <> 'place' or coalesce(r.state->'ready', '{}'::jsonb) ? me_::text then raise exception 'not now'; end if;
  tm := (r.state->'teams'->>me_::text)::int;
  select q into mate from unnest(r.players) q where q <> me_ and (r.state->'teams'->>q::text)::int = tm;
  select f.ships into other from sea_fleet f where f.game_id = g and f.user_id = mate;
  if not sea2_check(ships, other) then
    raise exception '%', case when other is not null and sea2_check(ships, null) then 'touches mate' else 'bad fleet' end;
  end if;
  insert into sea_fleet (game_id, user_id, ships) values (g, me_, ships) on conflict (game_id, user_id) do update set ships = excluded.ships;
  update world_games set ver = ver + 1 where id = g;
end $$;
revoke all on function public.sea2_draft(uuid, jsonb) from public, anon;
grant execute on function public.sea2_draft(uuid, jsonb) to authenticated;

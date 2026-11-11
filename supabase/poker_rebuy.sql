-- 11.11.2026: «Ривер» — докупка, свои правила стола и приглашения от любого за столом.
-- opts.grow: блайнды растут каждые 10 раздач (по умолчанию да); opts.rebuy: можно докупиться (по умолчанию да).
-- Кончились фишки (или ушёл из-за стола) — «докупиться» на стартовый стек: сядешь со следующей раздачи. state.buy {uid: сколько всего купил}.
-- Фишки остались у одного, а кто-то вылетел — стол не закрывается сразу: street 'wait', минута на докупку.

create or replace function pk_wait(g uuid, w uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; st jsonb;
begin
  select * into r from world_games where id = g;
  st := r.state;
  if coalesce((r.opts->>'rebuy')::boolean, true) and exists (select 1 from unnest(r.players) q
      where q is distinct from w and coalesce(r.lobby->>q::text, 'in') = 'in' and st->'chips' ? q::text and gm_int(st->'chips', q) = 0 and not q = any(gm_uids(st->'out'))) then
    update world_games set state = st || jsonb_build_object('street', 'wait', 'live', '[]'::jsonb, 'allin', '[]'::jsonb, 'bet', '{}'::jsonb, 'contrib', '{}'::jsonb, 'pot', 0,
      'log', 'Фишки остались у одного. Минута на докупку — потом стол закроется'), turn = null, ver = ver + 1, updated_at = now() where id = g;
  else
    perform pk_finish(g, w);
  end if;
end $$;
revoke all on function pk_wait(uuid, uuid) from public, anon, authenticated;

create or replace function pk_deal(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; st jsonb; ch jsonb; seats uuid[]; outp uuid[]; dealer uuid; sbp uuid; bbp uuid; sb int; bb int; hand int; deck text[]; k int := 0; p uuid;
        bet jsonb := '{}'; allin uuid[] := '{}'; x int; canact uuid[]; first_ uuid; grow boolean;
begin
  select * into r from world_games where id = g;
  st := r.state; ch := st->'chips'; outp := gm_uids(st->'out');
  seats := array(select q from unnest(r.players) q where gm_int(ch, q) > 0 and not q = any(outp));
  if coalesce(array_length(seats, 1), 0) <= 1 then perform pk_wait(g, seats[1]); return; end if;
  hand := coalesce((st->>'hand')::int, 0) + 1;
  dealer := gm_next(r.players, (st->>'dealer')::uuid, seats);
  grow := coalesce((r.opts->>'grow')::boolean, true);
  sb := coalesce((st->>'base')::int, 5) * case when grow then (1 << least(6, (hand - 1) / 10)) else 1 end; bb := sb * 2;
  if array_length(seats, 1) = 2 then sbp := dealer; bbp := gm_next(r.players, dealer, seats);
  else sbp := gm_next(r.players, dealer, seats); bbp := gm_next(r.players, sbp, seats); end if;
  deck := gm_deck52();
  delete from durak_hands where game_id = g;
  foreach p in array seats loop insert into durak_hands values (g, p, deck[k * 2 + 1 : k * 2 + 2]); k := k + 1; end loop;
  insert into durak_deck values (g, deck[k * 2 + 1 : k * 2 + 5]) on conflict (game_id) do update set cards = excluded.cards;
  x := least(sb, gm_int(ch, sbp)); ch := jsonb_set(ch, array[sbp::text], to_jsonb(gm_int(ch, sbp) - x)); bet := bet || jsonb_build_object(sbp::text, x);
  x := least(bb, gm_int(ch, bbp)); ch := jsonb_set(ch, array[bbp::text], to_jsonb(gm_int(ch, bbp) - x)); bet := bet || jsonb_build_object(bbp::text, x);
  foreach p in array seats loop if gm_int(ch, p) = 0 then allin := allin || p; end if; end loop;
  canact := array(select q from unnest(seats) q where not q = any(allin));
  first_ := case when array_length(seats, 1) = 2 then dealer else gm_next(r.players, bbp, canact) end;
  if first_ = any(allin) then first_ := gm_next(r.players, first_, canact); end if;
  st := st || jsonb_build_object('hand', hand, 'dealer', dealer, 'sbp', sbp, 'bbp', bbp, 'sb', sb, 'bb', bb, 'chips', ch, 'bet', bet, 'contrib', bet,
    'live', to_jsonb(seats), 'allin', to_jsonb(allin), 'acted', '[]'::jsonb, 'cur', bb, 'minr', bb, 'pot', 0, 'board', '[]'::jsonb,
    'street', 'pre', 'seats', to_jsonb(seats), 'log', 'Раздача №' || hand || ' · блайнды ' || sb || '/' || bb);
  update world_games set state = st, turn = first_, ver = ver + 1, updated_at = now() where id = g;
  perform pk_advance(g, null);
end $$;
revoke all on function pk_deal(uuid) from public, anon, authenticated;

create or replace function pk_leave(g uuid, u uuid, why text) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; st jsonb; outp uuid[]; seats uuid[]; live uuid[]; ch jsonb; x int; share int; rem int; p uuid;
begin
  select * into r from world_games where id = g;
  st := r.state; outp := gm_uids(st->'out'); if not u = any(outp) then outp := outp || u; end if;
  live := array_remove(gm_uids(st->'live'), u); ch := coalesce(st->'chips', '{}');
  x := gm_int(ch, u); ch := jsonb_set(ch, array[u::text], '0'::jsonb);
  seats := array(select q from unnest(r.players) q where (gm_int(ch, q) > 0 or (q = any(live) and st->>'street' not in ('result', 'wait'))) and not q = any(outp));
  if x > 0 and coalesce(array_length(seats, 1), 0) > 0 then
    share := x / array_length(seats, 1); rem := x - share * array_length(seats, 1);
    foreach p in array seats loop ch := jsonb_set(ch, array[p::text], to_jsonb(gm_int(ch, p) + share + case when p = seats[1] then rem else 0 end)); end loop;
  end if;
  st := st || jsonb_build_object('live', to_jsonb(live), 'out', to_jsonb(outp), 'chips', ch,
    'la', jsonb_build_object('u', u, 'a', 'leave', 'x', 0, 'i', coalesce((st->'la'->>'i')::int, 0) + 1),
    'log', (select left(coalesce(nullif(nick, ''), 'Дачник'), 18) from profiles where id = u) || ' ' || why);
  update world_games set state = st where id = g;
  if coalesce(array_length(seats, 1), 0) <= 1 then
    -- the last one standing takes what is on the table
    if seats[1] is not null then
      update world_games set state = jsonb_set(state || jsonb_build_object('pot', 0, 'bet', '{}'::jsonb), array['chips', seats[1]::text], to_jsonb(gm_int(state->'chips', seats[1]) + coalesce((state->>'pot')::int, 0)
        + (select coalesce(sum(value::int), 0) from jsonb_each_text(coalesce(state->'bet', '{}'))))) || jsonb_build_object('contrib', '{}'::jsonb) where id = g;
    end if;
    if st->>'street' = 'wait' and seats[1] is null then perform pk_finish(g, null); return; end if;
    perform pk_wait(g, seats[1]); return;
  end if;
  if st->>'street' not in ('result', 'wait') then perform pk_advance(g, case when r.turn = u then u else null end); end if;
end $$;
revoke all on function pk_leave(uuid, uuid, text) from public, anon, authenticated;

-- out of chips (or left the table) — buy the starting stack again, cards come with the next hand
create or replace function poker_rebuy(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; stack int; seats uuid[];
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'poker' or r.status <> 'active' or me_ is null or not me_ = any(r.players) or coalesce(r.lobby->>me_::text, 'in') <> 'in' then raise exception 'not your game'; end if;
  if not coalesce((r.opts->>'rebuy')::boolean, true) then raise exception 'no rebuy'; end if;
  st := r.state;
  if gm_int(st->'chips', me_) > 0 and not me_ = any(gm_uids(st->'out')) then raise exception 'still has chips'; end if;
  if me_ = any(gm_uids(st->'live')) and st->>'street' not in ('result', 'wait') then raise exception 'in hand'; end if;
  stack := coalesce((st->>'stack')::int, (r.opts->>'stack')::int, 500);
  st := jsonb_set(st, array['chips', me_::text], to_jsonb(stack))
    || jsonb_build_object('out', to_jsonb(array_remove(gm_uids(st->'out'), me_)),
      'buy', coalesce(st->'buy', '{}'::jsonb) || jsonb_build_object(me_::text, coalesce((st->'buy'->>me_::text)::int, stack) + stack),
      'la', jsonb_build_object('u', me_, 'a', 'rebuy', 'x', stack, 'i', coalesce((st->'la'->>'i')::int, 0) + 1),
      'log', (select left(coalesce(nullif(nick, ''), 'Дачник'), 18) from profiles where id = me_) || ' докупается на ' || stack || ' — сядет со следующей раздачи');
  update world_games set state = st, ver = ver + 1 where id = g;
  if st->>'street' = 'wait' then
    seats := array(select q from unnest(r.players) q where gm_int(st->'chips', q) > 0 and not q = any(gm_uids(st->'out')));
    if array_length(seats, 1) >= 2 then perform pk_deal(g); end if;
  end if;
end $$;
revoke all on function poker_rebuy(uuid) from public, anon;
grant execute on function poker_rebuy(uuid) to authenticated;

-- the next hand after the showdown; a minute of waiting for a rebuy — then the table closes
create or replace function poker_next(g uuid) returns boolean language plpgsql security definer set search_path = public as $$
declare r world_games; w uuid;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'poker' or not (auth.uid() = any(r.players)) or r.status <> 'active' then return false; end if;
  if r.state->>'street' = 'wait' then
    -- somebody sat down meanwhile (a late guest) — deal
    if (select count(*) from unnest(r.players) q where gm_int(r.state->'chips', q) > 0 and not q = any(gm_uids(r.state->'out'))) >= 2 then perform pk_deal(g); return true; end if;
    if r.updated_at > now() - interval '1 minute' then return false; end if;
    w := (select q from unnest(r.players) q where gm_int(r.state->'chips', q) > 0 and not q = any(gm_uids(r.state->'out')) limit 1);
    perform pk_finish(g, w); return true;
  end if;
  if r.state->>'street' <> 'result' or r.updated_at > now() - interval '4 seconds' then return false; end if;
  perform pk_deal(g);
  return true;
end $$;

-- anybody at the table may call friends, not only the one who set it up
create or replace function game_add(g uuid, opps uuid[]) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; u uuid; lb jsonb; ps uuid[]; me_ uuid := auth.uid();
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind not in ('durak', 'poker', 'magnat') or not (r.status = 'invite' or (r.status = 'active' and r.kind = 'poker')) then raise exception 'not your game'; end if;
  if not (r.a = me_ or (r.kind = 'poker' and coalesce(r.lobby->>me_::text, '') = 'in')) then raise exception 'not your game'; end if;
  lb := r.lobby; ps := r.players;
  foreach u in array coalesce(opps, '{}') loop
    if u is null or (u = any(ps) and coalesce(lb->>u::text, '') <> 'declined') or not exists (select 1 from profiles where id = u and tg_id is not null) then continue; end if;
    if not u = any(ps) then ps := ps || u; end if;
    lb := lb || jsonb_build_object(u::text, 'invited');
  end loop;
  if array_length(ps, 1) > (case when r.kind = 'magnat' then 6 else 8 end) then raise exception 'too many players'; end if;
  update world_games set players = ps, lobby = lb, ver = ver + 1 where id = g;
end $$;

create or replace function game_create(k text, opps uuid[], o jsonb default '{}'::jsonb)
returns uuid language plpgsql security definer set search_path = public as $$
declare id_ uuid; me_ uuid := auth.uid(); ps uuid[]; lb jsonb; stack int; mins int; u uuid;
begin
  if not has_world() then raise exception 'no access'; end if;
  if k not in ('durak', 'poker', 'magnat') then raise exception 'bad kind'; end if;
  ps := array(select distinct x from unnest(opps) x where x is not null and x <> me_);
  if coalesce(array_length(ps, 1), 0) < 1 then raise exception 'bad opponent'; end if;
  if array_length(ps, 1) > (case when k = 'magnat' then 5 else 7 end) then raise exception 'too many players'; end if;
  if exists (select 1 from unnest(ps) x where not exists (select 1 from profiles where id = x and tg_id is not null)) then raise exception 'bad opponent'; end if;
  if (select count(*) from world_games where a = me_ and status = 'invite' and created_at > now() - interval '1 hour') >= 10 then raise exception 'too many'; end if;
  lb := jsonb_build_object(me_::text, 'in');
  foreach u in array ps loop lb := lb || jsonb_build_object(u::text, 'invited'); end loop;
  stack := coalesce((o->>'stack')::int, 500); if stack not in (300, 500, 1000, 2000) then stack := 500; end if;
  mins := coalesce((o->>'mins')::int, 0); if mins not in (0, 30, 45, 60, 90) then mins := 0; end if;
  insert into world_games (kind, a, b, players, lobby, opts)
  values (k, me_, case when array_length(ps, 1) = 1 then ps[1] end, array[me_] || ps, lb,
    case when k = 'poker' then jsonb_build_object('stack', stack, 'grow', coalesce((o->>'grow')::boolean, true), 'rebuy', coalesce((o->>'rebuy')::boolean, true))
      when k = 'magnat' then jsonb_build_object('mins', mins) else '{}'::jsonb end)
  returning id into id_;
  return id_;
end $$;

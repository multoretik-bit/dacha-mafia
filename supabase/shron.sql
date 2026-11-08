-- 08.11.2026: «Схрон» — дискуссионная игра на 4–16 человек (свой набор карт, shron/deck.json).
-- Партия = world_games (kind 'shron'): у всех общий state, скрытое лежит отдельно:
--   shron_hands  — карты игрока, видна только своя строка;
--   shron_secret — остаток колоды, голоса и будущие угрозы, без политик вообще (только функции ниже).
-- Открытая карта копируется в state.open, поэтому чужие закрытые карты не приходят на телефон никогда.

alter table world_games drop constraint if exists world_games_kind_check;
alter table world_games add constraint world_games_kind_check check (kind in ('chess', 'checkers', 'durak', 'poker', 'shron'));

create table if not exists shron_hands (
  game_id uuid not null references world_games(id) on delete cascade,
  user_id uuid not null references profiles(id) on delete cascade,
  cards jsonb not null default '{}',
  primary key (game_id, user_id)
);
alter table shron_hands enable row level security;
drop policy if exists "own hand" on shron_hands;
create policy "own hand" on shron_hands for select using (user_id = auth.uid());

create table if not exists shron_secret (
  game_id uuid primary key references world_games(id) on delete cascade,
  deck jsonb not null default '{}',
  votes jsonb not null default '{}',
  threats jsonb not null default '[]'
);
alter table shron_secret enable row level security;
revoke all on shron_secret from anon, authenticated;
revoke all on shron_hands from anon;
grant select on shron_hands to authenticated;

/* ============================== helpers ============================== */
create or replace function sh_cats() returns text[] language sql immutable as $$ select array['prof', 'bio', 'health', 'hobby', 'bag', 'fact'] $$;

create or replace function sh_secs(st jsonb, what text) returns int language sql immutable as $$
  select case when st->>'mode' = 'live'
    then case what when 'intro' then 300 when 'turn' then 90 when 'talk' then 180 when 'vote' then 60 else 60 end
    else case what when 'intro' then 45 when 'turn' then 60 when 'talk' then 120 when 'vote' then 60 else 45 end end
$$;

create or replace function sh_dl(st jsonb, what text) returns jsonb language sql stable as $$
  select st || jsonb_build_object('dl', extract(epoch from now())::bigint + sh_secs(st, what))
$$;

-- a line in the table's feed (the phones animate new entries by their number)
create or replace function sh_ev(st jsonb, e jsonb) returns jsonb language plpgsql immutable as $$
declare n_ int := coalesce((st->>'n')::int, 0) + 1; f jsonb;
begin
  f := coalesce(st->'feed', '[]'::jsonb) || jsonb_build_array(e || jsonb_build_object('n', n_));
  while jsonb_array_length(f) > 80 loop f := f - 0; end loop;
  return st || jsonb_build_object('n', n_, 'feed', f);
end $$;

create or replace function sh_save(g uuid, st jsonb, t uuid) returns void language sql security definer set search_path = public as $$
  update world_games set state = st, turn = t, ver = ver + 1, updated_at = now() where id = g
$$;

create or replace function sh_bio() returns text language plpgsql volatile as $$
declare a int;
begin
  a := case when random() < 0.72 then 18 + floor(random() * 28)::int else 46 + floor(random() * 30)::int end;
  return (case when random() < 0.5 then 'm' else 'f' end) || a || (array['a','b','c','d','e','f'])[1 + floor(random() * 6)::int];
end $$;

create or replace function sh_shuffled(j jsonb) returns jsonb language sql volatile as $$
  select coalesce(jsonb_agg(x order by random()), '[]'::jsonb) from jsonb_array_elements(j) x
$$;

-- the next card of a deck (bio is generated)
create or replace function sh_draw(g uuid, c text) returns text language plpgsql security definer set search_path = public as $$
declare d jsonb; v text;
begin
  if c = 'bio' then return sh_bio(); end if;
  select deck into d from shron_secret where game_id = g for update;
  if jsonb_array_length(coalesce(d->c, '[]'::jsonb)) = 0 then
    -- the deck ran out: take any card of this kind again
    return (select x from jsonb_array_elements_text(sh_data()->c) x order by random() limit 1);
  end if;
  v := d->c->>0;
  update shron_secret set deck = jsonb_set(deck, array[c], (d->c) - 0) where game_id = g;
  return v;
end $$;

create or replace function sh_hand(g uuid, u uuid) returns jsonb language sql stable security definer set search_path = public as $$
  select coalesce((select cards from shron_hands where game_id = g and user_id = u), '{}'::jsonb)
$$;

-- put a card into a hand; if that slot is open on the table, the table shows the new card
create or replace function sh_set(g uuid, st jsonb, u uuid, c text, v text) returns jsonb language plpgsql security definer set search_path = public as $$
begin
  update shron_hands set cards = jsonb_set(cards, array[c], to_jsonb(v)) where game_id = g and user_id = u;
  if coalesce(st->'open'->u::text, '{}'::jsonb) ? c then
    st := jsonb_set(st, array['open', u::text, c], to_jsonb(v));
  end if;
  return st;
end $$;

create or replace function sh_open(g uuid, st jsonb, u uuid, c text) returns jsonb language plpgsql security definer set search_path = public as $$
declare v text := sh_hand(g, u)->>c;
begin
  if v is null then return st; end if;
  return jsonb_set(st, array['open', u::text], coalesce(st->'open'->u::text, '{}'::jsonb) || jsonb_build_object(c, v));
end $$;

create or replace function sh_closed(st jsonb, u uuid) returns text[] language sql immutable as $$
  select coalesce(array(select c from unnest(sh_cats()) c where not coalesce(st->'open'->u::text, '{}'::jsonb) ? c), '{}')
$$;

create or replace function sh_is_host(r world_games, u uuid) returns boolean language sql immutable as $$
  select coalesce((r.state->>'host')::uuid, r.a) = u
$$;

/* ============================== lobby ============================== */
create or replace function sh_create(o jsonb default '{}') returns uuid language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); id_ uuid; code_ text; tries int := 0; m text; ms text;
begin
  if not has_world() then raise exception 'no access'; end if;
  if (select count(*) from world_games where a = me_ and status = 'invite' and created_at > now() - interval '1 hour') >= 10 then raise exception 'too many'; end if;
  m := case when o->>'mode' = 'online' then 'online' else 'live' end;
  ms := case when o->>'mission' = 'revive' then 'revive' else 'survive' end;
  loop
    code_ := lpad(floor(random() * 10000)::int::text, 4, '0'); tries := tries + 1;
    exit when not exists (select 1 from world_games where kind = 'shron' and status in ('invite', 'active') and state->>'code' = code_);
    if tries > 50 then raise exception 'no code'; end if;
  end loop;
  insert into world_games (kind, a, b, players, lobby, opts, state)
  values ('shron', me_, null, array[me_], jsonb_build_object(me_::text, 'in'), '{}'::jsonb,
    jsonb_build_object('code', code_, 'mode', m, 'mission', ms, 'trumps', coalesce((o->>'trumps')::boolean, true), 'host', me_, 'phase', 'lobby'))
  returning id into id_;
  return id_;
end $$;

create or replace function sh_join(code_ text) returns uuid language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); r world_games;
begin
  if not has_world() then raise exception 'no access'; end if;
  select * into r from world_games where kind = 'shron' and status = 'invite' and state->>'code' = trim(code_) order by created_at desc limit 1 for update;
  if not found then raise exception 'no table'; end if;
  if me_ = any(r.players) and r.lobby->>me_::text = 'in' then return r.id; end if;
  if (select count(*) from jsonb_each_text(r.lobby) where value = 'in') >= 16 then raise exception 'table full'; end if;
  update world_games set players = case when me_ = any(players) then players else players || me_ end,
    lobby = lobby || jsonb_build_object(me_::text, 'in'), ver = ver + 1, updated_at = now() where id = r.id;
  return r.id;
end $$;

create or replace function sh_invite(g uuid, uids uuid[]) returns uuid[] language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); r world_games; u uuid; added uuid[] := '{}';
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or r.status <> 'invite' or not me_ = any(r.players) then raise exception 'not your game'; end if;
  if coalesce(array_length(r.players, 1), 0) + coalesce(array_length(uids, 1), 0) > 24 then raise exception 'table full'; end if;
  foreach u in array uids loop
    if u <> me_ and not u = any(r.players) and exists (select 1 from profiles where id = u and tg_id is not null) then
      r.players := r.players || u; r.lobby := r.lobby || jsonb_build_object(u::text, 'invited'); added := added || u;
    end if;
  end loop;
  update world_games set players = r.players, lobby = r.lobby, ver = ver + 1, updated_at = now() where id = g;
  return added;
end $$;

create or replace function sh_answer(g uuid, ok boolean) returns void language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); r world_games;
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or r.status <> 'invite' or not me_ = any(r.players) then raise exception 'not your game'; end if;
  if ok and (select count(*) from jsonb_each_text(r.lobby) where value = 'in') >= 16 then raise exception 'table full'; end if;
  update world_games set lobby = lobby || jsonb_build_object(me_::text, case when ok then 'in' else 'declined' end), ver = ver + 1, updated_at = now() where id = g;
end $$;

-- the host starts when at least 4 are in
create or replace function sh_start(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); r world_games; ps uuid[]; n int; st jsonb; d jsonb; D_ jsonb := sh_data(); c text; h jsonb; u uuid; i int; sh jsonb; th jsonb; pool jsonb; cat_ text; plan_ int[];
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or r.status <> 'invite' then raise exception 'not your game'; end if;
  if not sh_is_host(r, me_) then raise exception 'host only'; end if;
  ps := array(select p from unnest(r.players) with ordinality t(p, o) where r.lobby->>p::text = 'in' order by o);
  n := coalesce(array_length(ps, 1), 0);
  if n < 4 then raise exception 'need four'; end if;
  if n > 16 then raise exception 'table full'; end if;
  -- the seats go in a random order: who speaks first is not who created the table
  ps := array(select p from unnest(ps) p order by random());
  plan_ := case when n = 4 then array[0,0,0,1,1] when n in (5, 6) then array[0,0,1,1,1] when n in (7, 8) then array[0,1,1,1,1] when n in (9, 10) then array[0,1,1,1,2]
                when n in (11, 12) then array[0,1,1,2,2] when n in (13, 14) then array[0,1,2,2,2] else array[0,2,2,2,2] end;
  d := '{}'::jsonb;
  foreach c in array array['prof', 'health', 'hobby', 'bag', 'fact', 'trump'] loop d := d || jsonb_build_object(c, sh_shuffled(D_->c)); end loop;
  delete from shron_hands where game_id = g;
  for i in 1..n loop
    h := jsonb_build_object('bio', sh_bio());
    foreach c in array array['prof', 'health', 'hobby', 'bag', 'fact'] loop
      h := h || jsonb_build_object(c, d->c->>0); d := jsonb_set(d, array[c], (d->c) - 0);
    end loop;
    if coalesce((r.state->>'trumps')::boolean, true) then h := h || jsonb_build_object('trump', d->'trump'->>0); d := jsonb_set(d, array['trump'], (d->'trump') - 0); end if;
    insert into shron_hands (game_id, user_id, cards) values (g, ps[i], h);
  end loop;
  -- five rooms of the shelter (always at least one good and one bad) and four threats for the chronicle
  loop
    sh := (select jsonb_agg(x) from (select x from jsonb_array_elements(D_->'sh') x order by random() limit 5) z);
    exit when exists (select 1 from jsonb_array_elements_text(sh) x where x in (select jsonb_array_elements_text(D_->'sh_good')))
      and exists (select 1 from jsonb_array_elements_text(sh) x where x not in (select jsonb_array_elements_text(D_->'sh_good')));
  end loop;
  th := (select jsonb_agg(x) from (select x from jsonb_array_elements(D_->'th') x order by random() limit 4) z);
  cat_ := (select x from jsonb_array_elements_text(D_->'cat') x order by random() limit 1);
  insert into shron_secret (game_id, deck, votes, threats) values (g, d, '{}'::jsonb, th)
    on conflict (game_id) do update set deck = excluded.deck, votes = '{}'::jsonb, threats = excluded.threats;
  st := r.state || jsonb_build_object('phase', 'intro', 'round', 0, 'seats', floor(n / 2.0)::int, 'plan', to_jsonb(plan_), 'order', to_jsonb(ps), 'alive', to_jsonb(ps), 'out', '[]'::jsonb, 'left', '[]'::jsonb,
    'cat', cat_, 'sh', sh, 'shOpen', 0, 'open', '{}'::jsonb, 'used', '[]'::jsonb, 'deals', '[]'::jsonb, 'dealt', '[]'::jsonb, 'done', '[]'::jsonb, 'voted', '[]'::jsonb, 'cand', '[]'::jsonb, 'mods', '{}'::jsonb, 'rv', false, 'skip', false, 'rev', false, 'ex', 0, 'dropped', 0, 'n', 0, 'feed', '[]'::jsonb);
  st := sh_dl(st, 'intro');
  update world_games set players = ps, status = 'active', state = st, turn = null, ver = ver + 1, updated_at = now() where id = g;
end $$;

/* ============================== flow ============================== */
create or replace function sh_need(st jsonb) returns int language plpgsql immutable as $$
declare a int := jsonb_array_length(st->'alive'); s int := (st->>'seats')::int; rd int := (st->>'round')::int;
begin
  if a <= s then return 0; end if;
  if rd >= 5 then return a - s; end if;
  if coalesce((st->>'skip')::boolean, false) then return 0; end if;
  return least((st->'plan'->>(rd - 1))::int, a - s);
end $$;

create or replace function sh_turn(g uuid, st jsonb, u uuid) returns void language plpgsql security definer set search_path = public as $$
begin
  st := st || jsonb_build_object('phase', 'reveal', 'rev', coalesce(array_length(sh_closed(st, u), 1), 0) = 0);
  perform sh_save(g, sh_dl(st, 'turn'), u);
end $$;

create or replace function sh_go_round(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
declare rd int := coalesce((st->>'round')::int, 0) + 1; ord uuid[] := gm_uids(st->'order'); n int := array_length(ord, 1); first_ uuid;
begin
  st := st || jsonb_build_object('round', rd, 'shOpen', least(rd, 5), 'done', '[]'::jsonb, 'deals', '[]'::jsonb, 'dealt', '[]'::jsonb, 'mods', '{}'::jsonb, 'cand', '[]'::jsonb, 'rv', false, 'skip', false, 'ex', 0);
  st := sh_ev(st, jsonb_build_object('k', 'round', 'r', rd, 'id', st->'sh'->>(least(rd, 5) - 1)));
  first_ := gm_next(ord, ord[((rd - 2 + n) % n) + 1], gm_uids(st->'alive'));
  perform sh_turn(g, st, first_);
end $$;

create or replace function sh_end_round(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
begin
  if (st->>'round')::int >= 5 then perform sh_finish(g, st); else perform sh_go_round(g, st); end if;
end $$;

create or replace function sh_begin_vote(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
begin
  if jsonb_array_length(st->'alive') <= (st->>'seats')::int then perform sh_end_round(g, st); return; end if;
  update shron_secret set votes = '{}'::jsonb where game_id = g;
  st := st || jsonb_build_object('phase', 'vote', 'voted', '[]'::jsonb);
  perform sh_save(g, sh_dl(st, 'vote'), null);
end $$;

create or replace function sh_after_reveal(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
declare need_ int := sh_need(st);
begin
  if need_ <= 0 then perform sh_end_round(g, st); return; end if;
  st := st || jsonb_build_object('phase', 'talk', 'ex', need_, 'rev', false);
  perform sh_save(g, sh_dl(st, 'talk'), null);
end $$;

create or replace function sh_after_turn(g uuid, st jsonb, cur uuid) returns void language plpgsql security definer set search_path = public as $$
declare nx uuid;
begin
  if not coalesce(st->'done', '[]'::jsonb) ? cur::text then st := st || jsonb_build_object('done', coalesce(st->'done', '[]'::jsonb) || to_jsonb(cur::text)); end if;
  nx := gm_next(gm_uids(st->'order'), cur, array(select x from unnest(gm_uids(st->'alive')) x where not (st->'done') ? x::text));
  if nx is null then perform sh_after_reveal(g, st); else perform sh_turn(g, st, nx); end if;
end $$;

create or replace function sh_voters(st jsonb, ps uuid[]) returns uuid[] language sql immutable as $$
  select coalesce(array(select p from unnest(ps) p where not coalesce(st->'left', '[]'::jsonb) ? p::text and not coalesce(st->'mods'->'mute', '[]'::jsonb) ? p::text), '{}')
$$;

create or replace function sh_exile(g uuid, st jsonb, u uuid, e jsonb) returns void language plpgsql security definer set search_path = public as $$
declare left_ int; a int; s int;
begin
  st := st || jsonb_build_object('alive', (st->'alive') - u::text, 'out', (st->'out') || jsonb_build_array(jsonb_build_object('u', u, 'r', (st->>'round')::int)), 'cand', '[]'::jsonb, 'rv', false, 'mods', '{}'::jsonb, 'voted', '[]'::jsonb);
  st := sh_ev(st, e || jsonb_build_object('k', 'out', 'u', u));
  a := jsonb_array_length(st->'alive'); s := (st->>'seats')::int;
  left_ := greatest(coalesce((st->>'ex')::int, 0) - 1, 0);
  if (st->>'round')::int >= 5 then left_ := greatest(a - s, 0); else left_ := least(left_, greatest(a - s, 0)); end if;
  st := st || jsonb_build_object('ex', left_);
  if left_ > 0 then perform sh_begin_vote(g, st); else perform sh_end_round(g, st); end if;
end $$;

create or replace function sh_resolve(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
declare v jsonb; tally jsonb := '{}'::jsonb; rec record; w int; pool uuid[]; shield uuid[]; top_ uuid[]; mx int := 0; x uuid; u uuid; e jsonb; ok_pool uuid[];
begin
  select votes into v from shron_secret where game_id = g;
  shield := gm_uids(st->'mods'->'immune') || gm_uids(st->'mods'->'protect');
  pool := case when coalesce((st->>'rv')::boolean, false) and jsonb_array_length(st->'cand') > 1 then gm_uids(st->'cand') else gm_uids(st->'alive') end;
  pool := array(select p from unnest(pool) p where (st->'alive') ? p::text);
  for rec in select key, value from jsonb_each_text(coalesce(v, '{}'::jsonb)) loop
    x := rec.value::uuid;
    continue when coalesce(st->'mods'->'mute', '[]'::jsonb) ? rec.key or x = any(shield) or not x = any(pool);
    w := case when coalesce(st->'mods'->'dbl', '[]'::jsonb) ? rec.key then 2 else 1 end;
    tally := tally || jsonb_build_object(x::text, coalesce((tally->>x::text)::int, 0) + w);
  end loop;
  ok_pool := array(select p from unnest(pool) p where not p = any(shield));
  if coalesce(array_length(ok_pool, 1), 0) = 0 then ok_pool := pool; end if;
  select max(coalesce((tally->>p::text)::int, 0)) into mx from unnest(ok_pool) p;
  top_ := array(select p from unnest(ok_pool) p where coalesce((tally->>p::text)::int, 0) = mx);
  e := jsonb_build_object('tally', tally, 'by', coalesce(v, '{}'::jsonb));
  if array_length(top_, 1) = 1 then perform sh_exile(g, st, top_[1], e); return; end if;
  if mx = 0 or coalesce((st->>'rv')::boolean, false) then
    u := top_[1 + floor(random() * array_length(top_, 1))::int];
    perform sh_exile(g, st, u, e || jsonb_build_object('rand', true)); return;
  end if;
  update shron_secret set votes = '{}'::jsonb where game_id = g;
  st := st || jsonb_build_object('phase', 'defense', 'cand', to_jsonb(top_), 'rv', true, 'voted', '[]'::jsonb);
  st := sh_ev(st, e || jsonb_build_object('k', 'tie', 'c', to_jsonb(top_)));
  perform sh_save(g, sh_dl(st, 'defense'), null);
end $$;

create or replace function sh_finish(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; p uuid; th jsonb;
begin
  select * into r from world_games where id = g;
  select coalesce(threats, '[]'::jsonb) into th from shron_secret where game_id = g;
  st := st || jsonb_build_object('open', coalesce((select jsonb_object_agg(user_id::text, cards) from shron_hands where game_id = g), '{}'::jsonb), 'threats', th, 'phase', 'final', 'dl', 0, 'deals', '[]'::jsonb);
  update world_games set state = st, status = 'done', result = 'final', turn = null, ver = ver + 1, updated_at = now() where id = g;
  foreach p in array r.players loop
    if r.lobby->>p::text = 'in' then perform world_xp(p, case when (st->'alive') ? p::text then 30 when (st->'left') ? p::text then 5 else 10 end); end if;
  end loop;
end $$;

/* ============================== actions ============================== */
create or replace function sh_lock(g uuid, r inout world_games) returns world_games language plpgsql security definer set search_path = public as $$
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or not auth.uid() = any(r.players) then raise exception 'not your game'; end if;
  if r.status <> 'active' then raise exception 'not active'; end if;
end $$;

-- open one of my cards on my turn (round 1 — the profession)
create or replace function sh_reveal(g uuid, c text) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; cl text[];
begin
  r := sh_lock(g, r); st := r.state;
  if st->>'phase' <> 'reveal' or r.turn is distinct from me_ then raise exception 'not your turn'; end if;
  if coalesce((st->>'rev')::boolean, false) then raise exception 'already'; end if;
  cl := sh_closed(st, me_);
  if not c = any(cl) then raise exception 'bad card'; end if;
  if (st->>'round')::int = 1 and 'prof' = any(cl) and c <> 'prof' then raise exception 'profession first'; end if;
  st := sh_open(g, st, me_, c);
  st := sh_ev(st, jsonb_build_object('k', 'rev', 'u', me_, 'c', c, 'id', st->'open'->me_::text->>c)) || jsonb_build_object('rev', true);
  perform sh_save(g, sh_dl(st, 'turn'), me_);
end $$;

create or replace function sh_pass(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid();
begin
  r := sh_lock(g, r);
  if r.state->>'phase' <> 'reveal' or r.turn is distinct from me_ or not coalesce((r.state->>'rev')::boolean, false) then raise exception 'not your turn'; end if;
  perform sh_after_turn(g, r.state, me_);
end $$;

create or replace function sh_vote(g uuid, t uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; vs uuid[];
begin
  r := sh_lock(g, r); st := r.state;
  if st->>'phase' <> 'vote' then raise exception 'not voting'; end if;
  if (st->'left') ? me_::text then raise exception 'you left'; end if;
  if coalesce(st->'mods'->'mute', '[]'::jsonb) ? me_::text then raise exception 'muted'; end if;
  if t = me_ or not (st->'alive') ? t::text then raise exception 'bad target'; end if;
  if coalesce((st->>'rv')::boolean, false) and jsonb_array_length(st->'cand') > 1 and not (st->'cand') ? t::text then raise exception 'bad target'; end if;
  update shron_secret set votes = votes || jsonb_build_object(me_::text, t) where game_id = g;
  if not (st->'voted') ? me_::text then st := st || jsonb_build_object('voted', (st->'voted') || to_jsonb(me_::text)); end if;
  vs := sh_voters(st, r.players);
  if not exists (select 1 from unnest(vs) v where not (st->'voted') ? v::text) then perform sh_resolve(g, st);
  else perform sh_save(g, st, null); end if;
end $$;

-- the host moves the table along (for an online table — only the intro and the talk)
create or replace function sh_step(g uuid, st jsonb, r world_games) returns void language plpgsql security definer set search_path = public as $$
declare t uuid := r.turn; cl text[]; c text;
begin
  case st->>'phase'
    when 'intro' then perform sh_go_round(g, st);
    when 'reveal' then
      if not coalesce((st->>'rev')::boolean, false) then
        cl := sh_closed(st, t);
        if coalesce(array_length(cl, 1), 0) > 0 then
          c := case when (st->>'round')::int = 1 and 'prof' = any(cl) then 'prof' else cl[1 + floor(random() * array_length(cl, 1))::int] end;
          st := sh_open(g, st, t, c);
          st := sh_ev(st, jsonb_build_object('k', 'rev', 'u', t, 'c', c, 'id', st->'open'->t::text->>c, 'auto', true));
        end if;
      end if;
      perform sh_after_turn(g, st, t);
    when 'talk' then perform sh_begin_vote(g, st);
    when 'vote' then perform sh_resolve(g, st);
    when 'defense' then perform sh_begin_vote(g, st);
    else null;
  end case;
end $$;

create or replace function sh_next(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games;
begin
  r := sh_lock(g, r);
  if not sh_is_host(r, auth.uid()) then raise exception 'host only'; end if;
  if r.state->>'mode' <> 'live' and r.state->>'phase' not in ('intro', 'talk', 'defense') then raise exception 'not now'; end if;
  perform sh_step(g, r.state, r);
end $$;

-- the clock ran out: any phone at the table may report it, the server checks. At a live table the host leads, the clock only rescues a table whose host vanished.
create or replace function sh_tick(g uuid) returns boolean language plpgsql security definer set search_path = public as $$
declare r world_games; dl_ bigint;
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or not auth.uid() = any(r.players) or r.status <> 'active' then return false; end if;
  dl_ := coalesce((r.state->>'dl')::bigint, 0);
  if dl_ = 0 or extract(epoch from now()) < dl_ + (case when r.state->>'mode' = 'live' then 180 else 1 end) then return false; end if;
  perform sh_step(g, r.state, r);
  return true;
end $$;

-- leave: in the lobby a guest just goes, the host cancels the table. In the game the seat is out, the game goes on without them.
create or replace function sh_leave(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; present uuid[]; was_turn boolean; vs uuid[];
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or not me_ = any(r.players) or r.status not in ('invite', 'active') then raise exception 'not your game'; end if;
  if r.status = 'invite' then
    if sh_is_host(r, me_) then update world_games set status = 'declined', turn = null, ver = ver + 1, updated_at = now() where id = g;
    else update world_games set lobby = lobby || jsonb_build_object(me_::text, 'declined'), ver = ver + 1, updated_at = now() where id = g; end if;
    return;
  end if;
  st := r.state;
  if (st->'left') ? me_::text then return; end if;
  was_turn := r.turn is not distinct from me_;
  if (st->'alive') ? me_::text then
    st := st || jsonb_build_object('alive', (st->'alive') - me_::text, 'out', (st->'out') || jsonb_build_array(jsonb_build_object('u', me_, 'r', (st->>'round')::int, 'why', 'left')));
  end if;
  st := st || jsonb_build_object('left', (st->'left') || to_jsonb(me_::text), 'cand', (st->'cand') - me_::text, 'deals', coalesce((select jsonb_agg(d) from jsonb_array_elements(st->'deals') d where d->>'from' <> me_::text and d->>'to' <> me_::text), '[]'::jsonb));
  st := sh_ev(st, jsonb_build_object('k', 'left', 'u', me_));
  update shron_secret set votes = votes - me_::text where game_id = g;
  present := array(select p from unnest(r.players) p where r.lobby->>p::text = 'in' and not (st->'left') ? p::text);
  if sh_is_host(r, me_) and coalesce(array_length(present, 1), 0) > 0 then st := st || jsonb_build_object('host', present[1]); end if;
  if jsonb_array_length(st->'alive') < 2 or coalesce(array_length(present, 1), 0) < 2 then perform sh_finish(g, st); return; end if;
  if st->>'phase' = 'reveal' and was_turn then perform sh_after_turn(g, st, me_); return; end if;
  if st->>'phase' in ('vote', 'defense') and coalesce((st->>'rv')::boolean, false) and jsonb_array_length(st->'cand') < 2 then
    st := st || jsonb_build_object('rv', false, 'cand', '[]'::jsonb);
    perform sh_begin_vote(g, st); return;
  end if;
  if st->>'phase' = 'vote' then
    vs := sh_voters(st, r.players);
    if not exists (select 1 from unnest(vs) v where not (st->'voted') ? v::text) then perform sh_resolve(g, st); return; end if;
  end if;
  perform sh_save(g, st, r.turn);
end $$;

-- the one joker of a player. What it shows only to the player comes back from the call and never lands in the shared state.
create or replace function sh_trump(g uuid, t uuid default null, c text default null) returns jsonb language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; h jsonb; tid text; fx jsonb; ef text; ca text; res jsonb := '{}'::jsonb; a_ text; b_ text; u uuid; al uuid[]; shuffled uuid[]; vals text[]; i int; ph text; mods_key text; idx int; nx text; th jsonb; keep_turn uuid; extra jsonb := '{}'::jsonb;
begin
  r := sh_lock(g, r); st := r.state; ph := st->>'phase'; keep_turn := r.turn;
  if ph = 'intro' then raise exception 'not now'; end if;
  if not (st->'alive') ? me_::text then raise exception 'you are out'; end if;
  if (st->'used') ? me_::text then raise exception 'already used'; end if;
  h := sh_hand(g, me_); tid := h->>'trump';
  if tid is null then raise exception 'no trump'; end if;
  fx := sh_data()->'fx'->tid; ef := fx->>0; ca := nullif(fx->>1, '');
  if ef in ('peek', 'swap', 'reroll_target', 'force', 'protect', 'mute') and (t is null or t = me_ or not (st->'alive') ? t::text) then raise exception 'bad target'; end if;
  if ef in ('immune', 'protect', 'dbl', 'mute') and ph not in ('reveal', 'talk', 'vote', 'defense') then raise exception 'not now'; end if;
  if ef in ('immune', 'protect', 'dbl', 'mute') and ph = 'reveal' and sh_need(st) <= 0 then raise exception 'no vote this round'; end if;

  if ef = 'peek' then
    ca := coalesce(ca, c);
    if ca is null or not ca = any(sh_cats()) then raise exception 'bad card'; end if;
    if not ca = any(sh_closed(st, t)) then raise exception 'already open'; end if;
    res := jsonb_build_object('cat', ca, 'card', sh_hand(g, t)->>ca, 'who', t);
    extra := jsonb_build_object('c', ca);
  elsif ef = 'swap' then
    a_ := h->>ca; b_ := sh_hand(g, t)->>ca;
    st := sh_set(g, st, me_, ca, b_); st := sh_set(g, st, t, ca, a_);
    res := jsonb_build_object('cat', ca, 'card', b_);
    extra := jsonb_build_object('c', ca);
  elsif ef = 'reroll_self' then
    nx := sh_draw(g, ca); st := sh_set(g, st, me_, ca, nx); res := jsonb_build_object('cat', ca, 'card', nx); extra := jsonb_build_object('c', ca);
  elsif ef = 'heal' then
    st := sh_set(g, st, me_, 'health', 'h01'); res := jsonb_build_object('cat', 'health', 'card', 'h01');
  elsif ef = 'reroll_target' then
    nx := sh_draw(g, ca); st := sh_set(g, st, t, ca, nx); extra := jsonb_build_object('c', ca);
  elsif ef = 'force' then
    if not ca = any(sh_closed(st, t)) then raise exception 'already open'; end if;
    st := sh_open(g, st, t, ca);
    extra := jsonb_build_object('c', ca, 'id', st->'open'->t::text->>ca);
  elsif ef = 'open_all' then
    foreach u in array gm_uids(st->'alive') loop st := sh_open(g, st, u, ca); end loop;
    extra := jsonb_build_object('c', ca);
  elsif ef = 'shuffle_all' then
    al := gm_uids(st->'alive');
    vals := array(select sh_hand(g, x)->>ca from unnest(al) x order by random());
    for i in 1..array_length(al, 1) loop st := sh_set(g, st, al[i], ca, vals[i]); end loop;
    extra := jsonb_build_object('c', ca);
  elsif ef in ('immune', 'dbl') then
    mods_key := ef;
    st := jsonb_set(st, array['mods'], coalesce(st->'mods', '{}'::jsonb) || jsonb_build_object(mods_key, coalesce(st->'mods'->mods_key, '[]'::jsonb) || to_jsonb(me_::text)));
  elsif ef in ('protect', 'mute') then
    mods_key := ef;
    st := jsonb_set(st, array['mods'], coalesce(st->'mods', '{}'::jsonb) || jsonb_build_object(mods_key, coalesce(st->'mods'->mods_key, '[]'::jsonb) || to_jsonb(t::text)));
    if ef = 'mute' then update shron_secret set votes = votes - t::text where game_id = g; st := st || jsonb_build_object('voted', (st->'voted') - t::text); end if;
  elsif ef = 'cancel' then
    if (st->>'round')::int >= 5 or ph not in ('reveal', 'talk', 'vote') or coalesce((st->>'rv')::boolean, false) then raise exception 'not now'; end if;
    st := st || jsonb_build_object('skip', true);
  elsif ef = 'seat_plus' then
    if (st->>'seats')::int >= jsonb_array_length(st->'alive') then raise exception 'not now'; end if;
    st := st || jsonb_build_object('seats', (st->>'seats')::int + 1);
  elsif ef = 'seat_minus' then
    if (st->>'seats')::int <= 1 then raise exception 'not now'; end if;
    st := st || jsonb_build_object('seats', (st->>'seats')::int - 1);
  elsif ef = 'shelter_peek' then
    idx := (st->>'shOpen')::int;
    if idx >= 5 then raise exception 'not now'; end if;
    res := jsonb_build_object('shelter', st->'sh'->>idx);
  elsif ef = 'return' then
    if t is null or not exists (select 1 from jsonb_array_elements(st->'out') o where o->>'u' = t::text and o->>'why' is null) then raise exception 'bad target'; end if;
    st := st || jsonb_build_object('alive', (st->'alive') || to_jsonb(t::text), 'out', coalesce((select jsonb_agg(o) from jsonb_array_elements(st->'out') o where o->>'u' <> t::text), '[]'::jsonb), 'done', coalesce(st->'done', '[]'::jsonb) || to_jsonb(t::text));
  elsif ef = 'threat_drop' then
    select threats into th from shron_secret where game_id = g;
    if jsonb_array_length(th) = 0 then raise exception 'not now'; end if;
    update shron_secret set threats = th - 0 where game_id = g;
    st := st || jsonb_build_object('dropped', coalesce((st->>'dropped')::int, 0) + 1);
  else
    raise exception 'bad trump';
  end if;

  -- the trump card itself goes on the table
  st := jsonb_set(st, array['open', me_::text], coalesce(st->'open'->me_::text, '{}'::jsonb) || jsonb_build_object('trump', tid));
  st := st || jsonb_build_object('used', (st->'used') || to_jsonb(me_::text));
  st := sh_ev(st, jsonb_build_object('k', 'trump', 'u', me_, 'id', tid, 't', t) || extra);

  -- a cancelled vote ends the round right away
  if ef = 'cancel' and ph in ('talk', 'vote') then
    update shron_secret set votes = '{}'::jsonb where game_id = g;
    st := st || jsonb_build_object('voted', '[]'::jsonb);
    perform sh_end_round(g, st);
    return res;
  end if;
  -- a voter who was muted may have been the last one the table waited for
  if ef = 'mute' and ph = 'vote' and not exists (select 1 from unnest(sh_voters(st, r.players)) v where not (st->'voted') ? v::text) then
    perform sh_resolve(g, st);
    return res;
  end if;
  perform sh_save(g, st, keep_turn);
  return res;
end $$;

-- a private swap of two closed cards of the same kind: offer → the other player agrees. Nobody else sees what changed hands.
create or replace function sh_offer(g uuid, to_ uuid, c text) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb;
begin
  r := sh_lock(g, r); st := r.state;
  if st->>'phase' = 'intro' then raise exception 'not now'; end if;
  if c not in ('bag', 'hobby', 'fact', 'health') then raise exception 'bad card'; end if;
  if to_ = me_ or not (st->'alive') ? to_::text or not (st->'alive') ? me_::text then raise exception 'bad target'; end if;
  if (st->'dealt') ? me_::text then raise exception 'one per round'; end if;
  if not c = any(sh_closed(st, me_)) or not c = any(sh_closed(st, to_)) then raise exception 'already open'; end if;
  st := st || jsonb_build_object('dealt', (st->'dealt') || to_jsonb(me_::text),
    'deals', (st->'deals') || jsonb_build_array(jsonb_build_object('id', 'd' || (coalesce((st->>'n')::int, 0) + 1) || left(me_::text, 4), 'from', me_, 'to', to_, 'c', c)));
  st := sh_ev(st, jsonb_build_object('k', 'offer', 'u', me_, 't', to_, 'c', c));
  perform sh_save(g, st, r.turn);
end $$;

create or replace function sh_deal(g uuid, id_ text, ok boolean) returns jsonb language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; d jsonb; a_ uuid; c text; va text; vb text;
begin
  r := sh_lock(g, r); st := r.state;
  select x into d from jsonb_array_elements(st->'deals') x where x->>'id' = id_;
  if d is null or d->>'to' <> me_::text then raise exception 'no offer'; end if;
  a_ := (d->>'from')::uuid; c := d->>'c';
  st := st || jsonb_build_object('deals', coalesce((select jsonb_agg(x) from jsonb_array_elements(st->'deals') x where x->>'id' <> id_), '[]'::jsonb));
  if ok then
    if not c = any(sh_closed(st, me_)) or not c = any(sh_closed(st, a_)) or not (st->'alive') ? a_::text or not (st->'alive') ? me_::text then
      perform sh_save(g, st, r.turn); return jsonb_build_object('done', false);
    end if;
    va := sh_hand(g, a_)->>c; vb := sh_hand(g, me_)->>c;
    update shron_hands set cards = jsonb_set(cards, array[c], to_jsonb(vb)) where game_id = g and user_id = a_;
    update shron_hands set cards = jsonb_set(cards, array[c], to_jsonb(va)) where game_id = g and user_id = me_;
    st := sh_ev(st, jsonb_build_object('k', 'deal', 'u', a_, 't', me_, 'c', c));
  else
    st := sh_ev(st, jsonb_build_object('k', 'nodeal', 'u', a_, 't', me_, 'c', c));
  end if;
  perform sh_save(g, st, r.turn);
  return jsonb_build_object('done', ok, 'card', case when ok then va end, 'cat', c);
end $$;

revoke all on function sh_save(uuid, jsonb, uuid), sh_draw(uuid, text), sh_hand(uuid, uuid), sh_set(uuid, jsonb, uuid, text, text), sh_open(uuid, jsonb, uuid, text), sh_turn(uuid, jsonb, uuid), sh_go_round(uuid, jsonb), sh_end_round(uuid, jsonb), sh_begin_vote(uuid, jsonb), sh_after_reveal(uuid, jsonb), sh_after_turn(uuid, jsonb, uuid), sh_exile(uuid, jsonb, uuid, jsonb), sh_resolve(uuid, jsonb), sh_finish(uuid, jsonb), sh_step(uuid, jsonb, world_games), sh_lock(uuid, world_games) from public, anon, authenticated;
revoke all on function sh_create(jsonb), sh_join(text), sh_invite(uuid, uuid[]), sh_answer(uuid, boolean), sh_start(uuid), sh_reveal(uuid, text), sh_pass(uuid), sh_vote(uuid, uuid), sh_next(uuid), sh_tick(uuid), sh_leave(uuid), sh_trump(uuid, uuid, text), sh_offer(uuid, uuid, text), sh_deal(uuid, text, boolean) from public, anon;
grant execute on function sh_create(jsonb), sh_join(text), sh_invite(uuid, uuid[]), sh_answer(uuid, boolean), sh_start(uuid), sh_reveal(uuid, text), sh_pass(uuid), sh_vote(uuid, uuid), sh_next(uuid), sh_tick(uuid), sh_leave(uuid), sh_trump(uuid, uuid, text), sh_offer(uuid, uuid, text), sh_deal(uuid, text, boolean) to authenticated;

-- 08.11.2026: «Схрон» — ведущий, который не играет и читает всё вслух, и раунды без ограничения по времени.
-- Часов больше нет: ход ждёт игрока, обсуждение идёт сколько нужно, дальше двигает ведущий.
-- Если ведущий пропал и стол стоит больше 5 минут, «дальше» может нажать любой игрок.

create or replace function sh_dl(st jsonb, what text) returns jsonb language sql stable as $$
  select st || jsonb_build_object('dl', 0)
$$;

create or replace function sh_voters(st jsonb, ps uuid[]) returns uuid[] language sql immutable as $$
  select coalesce(array(select p from unnest(ps) p where not coalesce(st->'left', '[]'::jsonb) ? p::text and not coalesce(st->'mods'->'mute', '[]'::jsonb) ? p::text and p::text is distinct from st->>'narrator'), '{}')
$$;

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
    jsonb_build_object('code', code_, 'mode', m, 'mission', ms, 'trumps', coalesce((o->>'trumps')::boolean, true), 'host', me_, 'phase', 'lobby')
      || case when m = 'live' and coalesce((o->>'narrator')::boolean, false) then jsonb_build_object('narrator', me_) else '{}'::jsonb end)
  returning id into id_;
  return id_;
end $$;

create or replace function sh_start(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); r world_games; ps uuid[]; n int; st jsonb; d jsonb; D_ jsonb := sh_data(); c text; h jsonb; u uuid; i int; sh jsonb; th jsonb; pool jsonb; cat_ text; plan_ int[];
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or r.status <> 'invite' then raise exception 'not your game'; end if;
  if not sh_is_host(r, me_) then raise exception 'host only'; end if;
  ps := array(select p from unnest(r.players) with ordinality t(p, o) where r.lobby->>p::text = 'in' and p::text is distinct from r.state->>'narrator' order by o);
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
  update world_games set players = ps || case when r.state ? 'narrator' then array[(r.state->>'narrator')::uuid] else '{}'::uuid[] end, status = 'active', state = st, turn = null, ver = ver + 1, updated_at = now() where id = g;
end $$;

create or replace function sh_vote(g uuid, t uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; vs uuid[];
begin
  r := sh_lock(g, r); st := r.state;
  if st->>'phase' <> 'vote' then raise exception 'not voting'; end if;
  if (st->'left') ? me_::text then raise exception 'you left'; end if;
  if st->>'narrator' = me_::text then raise exception 'narrator'; end if;
  if coalesce(st->'mods'->'mute', '[]'::jsonb) ? me_::text then raise exception 'muted'; end if;
  if t = me_ or not (st->'alive') ? t::text then raise exception 'bad target'; end if;
  if coalesce((st->>'rv')::boolean, false) and jsonb_array_length(st->'cand') > 1 and not (st->'cand') ? t::text then raise exception 'bad target'; end if;
  update shron_secret set votes = votes || jsonb_build_object(me_::text, t) where game_id = g;
  if not (st->'voted') ? me_::text then st := st || jsonb_build_object('voted', (st->'voted') || to_jsonb(me_::text)); end if;
  vs := sh_voters(st, r.players);
  if not exists (select 1 from unnest(vs) v where not (st->'voted') ? v::text) then perform sh_resolve(g, st);
  else perform sh_save(g, st, null); end if;
end $$;

create or replace function sh_leave(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; present uuid[]; humans uuid[]; was_turn boolean; vs uuid[];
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
  humans := array(select p from unnest(present) p where not sh_is_bot(st, p));
  -- the table leader is always a real person
  if sh_is_host(r, me_) and coalesce(array_length(humans, 1), 0) > 0 then st := st || jsonb_build_object('host', humans[1]); end if;
  if st->>'narrator' = me_::text then st := st - 'narrator'; end if;
  if jsonb_array_length(st->'alive') < 2 or coalesce(array_length(present, 1), 0) < 2 or coalesce(array_length(humans, 1), 0) < 1 then perform sh_finish(g, st); return; end if;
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

create or replace function sh_next(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games;
begin
  r := sh_lock(g, r);
  if not sh_is_host(r, auth.uid()) and r.updated_at > now() - interval '5 minutes' then raise exception 'host only'; end if;
  perform sh_step(g, r.state, r);
end $$;

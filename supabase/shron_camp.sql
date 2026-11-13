-- 13.11.2026 «Бункерные»: the camp of the exiled.
-- An exiled player stays in the game: he keeps his vote (as before) and, once per round, the whole camp does ONE thing
-- while the table is still talking (phases reveal/talk):
--   dig  — a random closed card of a player inside is opened to everybody (never his last closed card);
--   save — one vote against a player is taken off at the count of this round.
-- state.campR = the round the camp has already acted in; state.mods.camp = [whom the camp stands up for] (mods are cleared every round and after every exile).

create or replace function sh_camp(g uuid, act text, t uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; ph text; rd int; cl text[]; ca text;
begin
  r := sh_lock(g, r); st := r.state; ph := st->>'phase'; rd := coalesce((st->>'round')::int, 0);
  if ph not in ('reveal', 'talk') then raise exception 'not now'; end if;
  if coalesce(st->'left', '[]'::jsonb) ? me_::text
     or not exists (select 1 from jsonb_array_elements(coalesce(st->'out', '[]'::jsonb)) o where o->>'u' = me_::text and coalesce(o->>'why', '') <> 'left')
  then raise exception 'not in camp'; end if;
  if coalesce((st->>'campR')::int, 0) = rd then raise exception 'camp used'; end if;
  if t is null or not (st->'alive') ? t::text then raise exception 'bad target'; end if;
  if act = 'dig' then
    cl := sh_closed(st, t);
    if coalesce(array_length(cl, 1), 0) < 2 then raise exception 'almost open'; end if;
    ca := cl[1 + floor(random() * array_length(cl, 1))::int];
    st := sh_open(g, st, t, ca);
    st := sh_ev(st, jsonb_build_object('k', 'camp', 'a', 'dig', 'u', me_, 't', t, 'c', ca, 'id', st->'open'->t::text->>ca));
  elsif act = 'save' then
    if sh_need(st) <= 0 then raise exception 'no vote this round'; end if;
    st := jsonb_set(st, '{mods}', coalesce(st->'mods', '{}'::jsonb) || jsonb_build_object('camp', jsonb_build_array(t)));
    st := sh_ev(st, jsonb_build_object('k', 'camp', 'a', 'save', 'u', me_, 't', t));
  else raise exception 'bad act'; end if;
  perform sh_save(g, st || jsonb_build_object('campR', rd), r.turn);
end $$;
revoke all on function sh_camp(uuid, text, uuid) from public, anon;
grant execute on function sh_camp(uuid, text, uuid) to authenticated;

-- the count: the camp's protection takes one vote off its player
create or replace function sh_resolve(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
declare v jsonb; tally jsonb := '{}'::jsonb; rec record; w int; pool uuid[]; shield uuid[]; top_ uuid[]; mx int := 0; x uuid; u uuid; e jsonb; ok_pool uuid[]; cs text;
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
  for cs in select jsonb_array_elements_text(coalesce(st->'mods'->'camp', '[]'::jsonb)) loop
    if coalesce((tally->>cs)::int, 0) > 0 then tally := tally || jsonb_build_object(cs, (tally->>cs)::int - 1); end if;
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

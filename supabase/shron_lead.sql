-- 08.11.2026: «Схрон» — ведущих назначает только @tivishka (как в волейболе и футболе).
-- Обычный человек не может создать стол, раздать карты или двигать игру: он только входит и играет.
-- Карты можно открывать в любом порядке.

create table if not exists shron_hosts (
  user_id uuid primary key references profiles(id) on delete cascade,
  added_at timestamptz not null default now()
);
alter table shron_hosts enable row level security;
drop policy if exists "shron hosts readable" on shron_hosts;
create policy "shron hosts readable" on shron_hosts for select using (true);
grant select on shron_hosts to authenticated;

create or replace function sh_can_lead(p uuid default auth.uid()) returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from profiles where id = p and lower(tg_username) = 'tivishka') or exists (select 1 from shron_hosts where user_id = p)
$$;

create or replace function set_shron_host(u uuid, on_ boolean) returns void language plpgsql security definer set search_path = public as $$
begin
  if not can_grant_premium() then raise exception 'only tivishka'; end if;
  if on_ then insert into shron_hosts (user_id) values (u) on conflict do nothing;
  else delete from shron_hosts where user_id = u; end if;
end $$;
revoke all on function set_shron_host(uuid, boolean) from public, anon;
grant execute on function set_shron_host(uuid, boolean) to authenticated;

create or replace function sh_create(o jsonb default '{}') returns uuid language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); id_ uuid; code_ text; tries int := 0; m text; ms text;
begin
  if not has_world() then raise exception 'no access'; end if;
  if not sh_can_lead(me_) then raise exception 'not a leader'; end if;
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

create or replace function sh_invite(g uuid, uids uuid[]) returns uuid[] language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); r world_games; u uuid; added uuid[] := '{}';
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or r.status <> 'invite' or not me_ = any(r.players) then raise exception 'not your game'; end if;
  if not sh_is_host(r, me_) then raise exception 'host only'; end if;
  if coalesce(array_length(r.players, 1), 0) + coalesce(array_length(uids, 1), 0) > 24 then raise exception 'table full'; end if;
  foreach u in array uids loop
    if u <> me_ and not u = any(r.players) and exists (select 1 from profiles where id = u and tg_id is not null) then
      r.players := r.players || u; r.lobby := r.lobby || jsonb_build_object(u::text, 'invited'); added := added || u;
    end if;
  end loop;
  update world_games set players = r.players, lobby = r.lobby, ver = ver + 1, updated_at = now() where id = g;
  return added;
end $$;

create or replace function sh_reveal(g uuid, c text) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; cl text[];
begin
  r := sh_lock(g, r); st := r.state;
  if st->>'phase' <> 'reveal' or r.turn is distinct from me_ then raise exception 'not your turn'; end if;
  if coalesce((st->>'rev')::boolean, false) then raise exception 'already'; end if;
  cl := sh_closed(st, me_);
  if not c = any(cl) then raise exception 'bad card'; end if;
  st := sh_open(g, st, me_, c);
  st := sh_ev(st, jsonb_build_object('k', 'rev', 'u', me_, 'c', c, 'id', st->'open'->me_::text->>c)) || jsonb_build_object('rev', true);
  perform sh_save(g, sh_dl(st, 'turn'), me_);
end $$;

create or replace function sh_step(g uuid, st jsonb, r world_games) returns void language plpgsql security definer set search_path = public as $$
declare t uuid := r.turn; cl text[]; c text;
begin
  case st->>'phase'
    when 'intro' then perform sh_go_round(g, st);
    when 'reveal' then
      if not coalesce((st->>'rev')::boolean, false) then
        cl := sh_closed(st, t);
        if coalesce(array_length(cl, 1), 0) > 0 then
          c := cl[1 + floor(random() * array_length(cl, 1))::int];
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

create or replace function sh_bot_card(g uuid, st jsonb, b uuid) returns text language plpgsql volatile security definer set search_path = public as $$
declare cl text[] := sh_closed(st, b); h jsonb := sh_hand(g, b);
begin
  if coalesce(array_length(cl, 1), 0) = 0 then return null; end if;
  return (select c from unnest(cl) c order by sh_card_score(st->>'cat', h->>c) + random() * 2.5 desc limit 1);
end $$;

create or replace function sh_next(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games;
begin
  r := sh_lock(g, r);
  if not sh_is_host(r, auth.uid()) then raise exception 'host only'; end if;
  perform sh_step(g, r.state, r);
end $$;

create or replace function sh_leave(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; present uuid[]; humans uuid[]; was_turn boolean; vs uuid[]; lead_ uuid;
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
  if sh_is_host(r, me_) then
    -- only an appointed leader can take over; without one the game ends here
    select p into lead_ from unnest(humans) p where sh_can_lead(p) limit 1;
    if lead_ is null then perform sh_finish(g, st || jsonb_build_object('ended', 'host_left')); return; end if;
    st := st || jsonb_build_object('host', lead_);
  end if;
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

-- 08.11.2026: боты за столом «Схрона». Бот — это место за столом без профиля: случайный uuid, имя лежит в state.bots.
-- Боты ходят через те же функции, что и люди (sh_reveal, sh_vote…), поэтому правила для них те же самые.
-- Их шаг запускают телефоны людей за столом (sh_bots), сервер сам следит за паузами.

alter table shron_hands drop constraint if exists shron_hands_user_id_fkey;

-- table chat: a message goes only to real people
create or replace function gm_others(g uuid, u uuid) returns uuid[] language sql stable security definer set search_path = public as $$
  select coalesce(array(select distinct x from world_games w,
      unnest(case when coalesce(array_length(w.players, 1), 0) > 0 then w.players else array[w.a, w.b] end) x
    where w.id = g and x is not null and x <> u and coalesce(w.lobby->>x::text, '') <> 'declined' and not coalesce(w.state->'bots', '{}'::jsonb) ? x::text), '{}')
$$;
revoke all on function gm_others(uuid, uuid) from public, anon, authenticated;

create or replace function sh_is_bot(st jsonb, u uuid) returns boolean language sql immutable as $$
  select coalesce(st->'bots', '{}'::jsonb) ? u::text
$$;

/* ============================== lobby ============================== */
drop function if exists sh_del_bot(uuid, uuid);
create or replace function sh_add_bot(g uuid) returns uuid language plpgsql security definer set search_path = public as $$
declare r world_games; bot_ uuid := gen_random_uuid(); bots jsonb; nick_ text; names text[] := array['Бот Гена','Бот Валера','Бот Зина','Бот Толик','Бот Люся','Бот Аркадий','Бот Нина','Бот Семён','Бот Рая','Бот Жора','Бот Клава','Бот Эдик','Бот Тамара','Бот Вася','Бот Глаша','Бот Гриша'];
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or r.status <> 'invite' then raise exception 'not your game'; end if;
  if not sh_is_host(r, auth.uid()) then raise exception 'host only'; end if;
  if (select count(*) from jsonb_each_text(r.lobby) where value = 'in') >= 16 then raise exception 'table full'; end if;
  bots := coalesce(r.state->'bots', '{}'::jsonb);
  select n into nick_ from unnest(names) n where n not in (select value->>'nick' from jsonb_each(bots)) order by random() limit 1;
  bots := bots || jsonb_build_object(bot_::text, jsonb_build_object('nick', coalesce(nick_, 'Бот')));
  update world_games set players = players || bot_, lobby = lobby || jsonb_build_object(bot_::text, 'in'), state = state || jsonb_build_object('bots', bots), ver = ver + 1, updated_at = now() where id = g;
  return bot_;
end $$;

create or replace function sh_del_bot(g uuid, bot_ uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games;
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or r.status <> 'invite' then raise exception 'not your game'; end if;
  if not sh_is_host(r, auth.uid()) then raise exception 'host only'; end if;
  if not sh_is_bot(r.state, bot_) then raise exception 'bad target'; end if;
  update world_games set players = array_remove(players, bot_), lobby = lobby - bot_::text, state = jsonb_set(state, array['bots'], (state->'bots') - bot_::text), ver = ver + 1, updated_at = now() where id = g;
end $$;

/* ============================== what changes with bots ============================== */
-- XP only for a table with at least two real people, otherwise it could be farmed alone
create or replace function sh_finish(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; p uuid; th jsonb; humans int;
begin
  select * into r from world_games where id = g;
  select coalesce(threats, '[]'::jsonb) into th from shron_secret where game_id = g;
  st := st || jsonb_build_object('open', coalesce((select jsonb_object_agg(user_id::text, cards) from shron_hands where game_id = g), '{}'::jsonb), 'threats', th, 'phase', 'final', 'dl', 0, 'deals', '[]'::jsonb);
  update world_games set state = st, status = 'done', result = 'final', turn = null, ver = ver + 1, updated_at = now() where id = g;
  select count(*) into humans from unnest(r.players) p0 where r.lobby->>p0::text = 'in' and not sh_is_bot(st, p0);
  if humans < 2 then return; end if;
  foreach p in array r.players loop
    if r.lobby->>p::text = 'in' and not sh_is_bot(st, p) then perform world_xp(p, case when (st->'alive') ? p::text then 30 when (st->'left') ? p::text then 5 else 10 end); end if;
  end loop;
end $$;
revoke all on function sh_finish(uuid, jsonb) from public, anon, authenticated;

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

/* ============================== how a bot thinks ============================== */
-- how much a card helps against this catastrophe
create or replace function sh_card_score(cat_ text, id_ text) returns numeric language plpgsql immutable as $$
declare D_ jsonb := sh_data(); s numeric := 0; t text;
begin
  for t in select jsonb_array_elements_text(coalesce(D_->'tags'->id_, '[]'::jsonb)) loop
    s := s + case t when 'plague' then -3 when 'sick' then -2 when 'weak' then -1 when 'sterile' then -1
      else 1 + case when coalesce(D_->'need'->cat_, '[]'::jsonb) ? t then 2 else 0 end end;
  end loop;
  return s;
end $$;

-- the weakest of those who are still in, as far as the open cards show (with a little doubt)
create or replace function sh_bot_target(st jsonb, b uuid) returns uuid language plpgsql volatile as $$
declare pool uuid[]; u uuid; s numeric; best numeric; res uuid; v text;
begin
  pool := case when coalesce((st->>'rv')::boolean, false) and jsonb_array_length(st->'cand') > 1 then gm_uids(st->'cand') else gm_uids(st->'alive') end;
  foreach u in array pool loop
    continue when u = b;
    s := random() * 3;
    for v in select value from jsonb_each_text(coalesce(st->'open'->u::text, '{}'::jsonb)) loop s := s + sh_card_score(st->>'cat', v); end loop;
    if res is null or s < best then best := s; res := u; end if;
  end loop;
  return res;
end $$;

-- which card a bot shows: its strongest one, not always
create or replace function sh_bot_card(g uuid, st jsonb, b uuid) returns text language plpgsql volatile security definer set search_path = public as $$
declare cl text[] := sh_closed(st, b); h jsonb := sh_hand(g, b);
begin
  if coalesce(array_length(cl, 1), 0) = 0 then return null; end if;
  if (st->>'round')::int = 1 and 'prof' = any(cl) then return 'prof'; end if;
  return (select c from unnest(cl) c order by sh_card_score(st->>'cat', h->>c) + random() * 2.5 desc limit 1);
end $$;

create or replace function sh_as(u uuid) returns void language sql volatile as $$
  select set_config('request.jwt.claims', json_build_object('sub', u, 'role', 'authenticated')::text, true), set_config('request.jwt.claim.sub', u::text, true)
$$;

create or replace function sh_bot_trump(g uuid, st jsonb) returns boolean language plpgsql volatile security definer set search_path = public as $$
declare al uuid[] := gm_uids(st->'alive'); b uuid; t uuid; cl text[]; c text;
begin
  select x into b from unnest(al) x where sh_is_bot(st, x) and not (st->'used') ? x::text and (sh_hand(g, x) ? 'trump') order by random() limit 1;
  if b is null then return false; end if;
  select x into t from unnest(al) x where x <> b order by random() limit 1;
  if t is null then return false; end if;
  cl := sh_closed(st, t);
  c := case when coalesce(array_length(cl, 1), 0) > 0 then cl[1 + floor(random() * array_length(cl, 1))::int] end;
  perform sh_as(b);
  begin
    perform sh_trump(g, t, c);
    return true;
  exception when others then return false;   -- this joker does not fit the moment: keep it
  end;
end $$;

-- one step of the bots. Any phone at the table may ask; the server keeps the pace, so several phones do not speed them up.
create or replace function sh_bots(g uuid) returns boolean language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; c0 text := current_setting('request.jwt.claims', true); c1 text := current_setting('request.jwt.claim.sub', true); acted boolean := false; b uuid; d jsonb; c text; t uuid; ph text; vs uuid[];
begin
  select * into r from world_games where id = g and kind = 'shron' for update;
  if not found or not me_ = any(r.players) or r.status <> 'active' then return false; end if;
  st := r.state; ph := st->>'phase';
  if coalesce(st->'bots', '{}'::jsonb) = '{}'::jsonb or ph = 'intro' then return false; end if;
  if r.updated_at > now() - interval '2.5 seconds' then return false; end if;

  -- an offer made to a bot gets an answer first
  select x into d from jsonb_array_elements(st->'deals') x where sh_is_bot(st, (x->>'to')::uuid) limit 1;
  if d is not null then
    perform sh_as((d->>'to')::uuid); perform sh_deal(g, d->>'id', random() < 0.6); acted := true;
  elsif ph in ('reveal', 'talk', 'vote', 'defense') and random() < 0.10 and sh_bot_trump(g, st) then
    acted := true;
  elsif ph = 'reveal' and sh_is_bot(st, r.turn) then
    if not coalesce((st->>'rev')::boolean, false) then
      c := sh_bot_card(g, st, r.turn); perform sh_as(r.turn);
      if c is null then update world_games set state = state || '{"rev": true}'::jsonb where id = g; else perform sh_reveal(g, c); end if;
      acted := true;
    elsif r.updated_at <= now() - interval '4 seconds' then
      perform sh_as(r.turn); perform sh_pass(g); acted := true;
    end if;
  elsif ph = 'vote' then
    vs := array(select x from unnest(sh_voters(st, r.players)) x where sh_is_bot(st, x) and not (st->'voted') ? x::text);
    foreach b in array vs loop
      select state into st from world_games where id = g;
      exit when st->>'phase' <> 'vote' or (select status from world_games where id = g) <> 'active';
      t := sh_bot_target(st, b);
      if t is not null then perform sh_as(b); perform sh_vote(g, t); acted := true; end if;
    end loop;
  end if;

  perform set_config('request.jwt.claims', coalesce(c0, ''), true), set_config('request.jwt.claim.sub', coalesce(c1, ''), true);
  return acted;
end $$;

revoke all on function sh_as(uuid), sh_bot_trump(uuid, jsonb), sh_bot_card(uuid, jsonb, uuid), sh_bot_target(jsonb, uuid), sh_card_score(text, text) from public, anon, authenticated;
revoke all on function sh_add_bot(uuid), sh_del_bot(uuid, uuid), sh_bots(uuid), sh_leave(uuid) from public, anon;
grant execute on function sh_add_bot(uuid), sh_del_bot(uuid, uuid), sh_bots(uuid), sh_leave(uuid) to authenticated;

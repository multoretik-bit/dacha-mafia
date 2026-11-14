-- 14.11.2026 «Бункерные»: two additions for the leader. Nothing existing is redefined — old phones keep calling sh_next(g).
--
-- 1. sh_next(g, exp): the leader's «дальше» acts only on the step he was looking at.
--    Before: the leader taps «Закрыть голосование» at the moment the last vote arrives — the count has already run,
--    and his tap lands on the NEXT step (a new vote resolved with no votes = somebody exiled by lot, or the next
--    player's card opened and his turn skipped). Now the phone sends what it saw; if the table has moved on, nothing happens.
-- 2. sh_takeover(g): the leader's phone is gone — the table is not stuck for ever.
--    Another appointed leader at the table may take the game after 3 minutes without a single change, any player after 10.

create or replace function sh_stamp(r world_games) returns text language sql immutable as $$
  select coalesce(r.state->>'phase', '') || '|' || coalesce(r.turn::text, '') || '|' || coalesce(r.state->>'round', '') || '|' || coalesce(r.state->>'ex', '')
    || '|' || coalesce(r.state->>'rv', '') || '|' || coalesce(r.state->>'rev', '') || '|' || jsonb_array_length(coalesce(r.state->'out', '[]'::jsonb))
$$;

create or replace function sh_next(g uuid, exp text) returns boolean language plpgsql security definer set search_path = public as $$
declare r world_games;
begin
  r := sh_lock(g, r);
  if not sh_is_host(r, auth.uid()) then raise exception 'host only'; end if;
  if exp is not null and exp <> sh_stamp(r) then return false; end if;
  perform sh_step(g, r.state, r);
  return true;
end $$;
revoke all on function sh_next(uuid, text) from public, anon;
grant execute on function sh_next(uuid, text) to authenticated;

create or replace function sh_takeover(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; me_ uuid := auth.uid(); st jsonb; old_ uuid;
begin
  r := sh_lock(g, r); st := r.state; old_ := coalesce((st->>'host')::uuid, r.a);
  if r.status <> 'active' then raise exception 'not active'; end if;
  if old_ = me_ then return; end if;
  if not (r.players @> array[me_]) or coalesce(r.lobby->>me_::text, '') <> 'in' or coalesce(st->'left', '[]'::jsonb) ? me_::text then raise exception 'you are out'; end if;
  if not (r.updated_at < now() - interval '10 minutes' or (sh_can_lead(me_) and r.updated_at < now() - interval '3 minutes')) then raise exception 'leader is here'; end if;
  st := st || jsonb_build_object('host', me_);
  st := sh_ev(st, jsonb_build_object('k', 'lead', 'u', me_, 'was', old_));
  perform sh_save(g, st, r.turn);
end $$;
revoke all on function sh_takeover(uuid) from public, anon;
grant execute on function sh_takeover(uuid) to authenticated;

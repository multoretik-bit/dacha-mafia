-- 08.11.2026: «Бункерные»: таймер на речь и события раунда.
-- Таймер мягкий: по нулю телефоны сигналят, дальше решает ведущий, сам ничего не переключает.
-- state.tsec — секунд на речь (0 = без автотаймера), state.clock = {end, s} — идущий отсчёт.
-- Партии, начатые раньше, не задеты: у них нет ни tsec, ни evOn.

create or replace function sh_dl(st jsonb, what text) returns jsonb language sql stable as $$
  with t as (select coalesce((st->>'tround')::int, (st->>'tsec')::int, 0) s0),
  x as (select case when what = 'intro' or s0 <= 0 then 0 when what = 'talk' then s0 * 3 else s0 end s from t)
  select (st - 'clock') || jsonb_build_object('dl', 0)
    || case when s > 0 then jsonb_build_object('clock', jsonb_build_object('end', extract(epoch from now())::bigint + s, 's', s)) else '{}'::jsonb end
  from x
$$;

-- только ведущий: запустить, добавить, остановить, поменять автотаймер
create or replace function sh_clock(g uuid, act text, secs int default 0) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; st jsonb; now_ bigint := extract(epoch from now())::bigint; e bigint; s0 int;
begin
  r := sh_lock(g, r); st := r.state;
  if not sh_is_host(r, auth.uid()) then raise exception 'host only'; end if;
  if act = 'stop' then
    st := st - 'clock';
  elsif act = 'start' then
    if secs not between 5 and 900 then raise exception 'not now'; end if;
    st := st || jsonb_build_object('clock', jsonb_build_object('end', now_ + secs, 's', secs));
  elsif act = 'add' then
    if secs not between 5 and 300 then raise exception 'not now'; end if;
    e := coalesce((st->'clock'->>'end')::bigint, 0); s0 := coalesce((st->'clock'->>'s')::int, 0);
    if e > now_ then st := st || jsonb_build_object('clock', jsonb_build_object('end', e + secs, 's', s0 + secs));
    else st := st || jsonb_build_object('clock', jsonb_build_object('end', now_ + secs, 's', secs)); end if;
  elsif act = 'auto' then
    if secs not in (0, 30, 45, 60, 90, 120, 180) then raise exception 'not now'; end if;
    st := (st - 'tround') || jsonb_build_object('tsec', secs);
  else
    raise exception 'not now';
  end if;
  perform sh_save(g, st, r.turn);
end $$;
revoke all on function sh_clock(uuid, text, int) from public, anon;
grant execute on function sh_clock(uuid, text, int) to authenticated;

-- событие может добавить одно изгнание к плану раунда
create or replace function sh_need(st jsonb) returns int language plpgsql immutable as $$
declare a int := jsonb_array_length(st->'alive'); s int := (st->>'seats')::int; rd int := (st->>'round')::int;
begin
  if a <= s then return 0; end if;
  if rd >= 5 then return a - s; end if;
  if coalesce((st->>'skip')::boolean, false) then return 0; end if;
  return least((st->'plan'->>(rd - 1))::int + coalesce((st->>'exPlus')::int, 0), a - s);
end $$;

-- подходит ли событие к этой минуте игры
create or replace function sh_event_fits(st jsonb, fx text, ca text) returns boolean language plpgsql stable as $$
declare rd int := (st->>'round')::int; a int := jsonb_array_length(st->'alive'); s int := (st->>'seats')::int; nd int := sh_need(st); closed int := 0;
begin
  if ca is not null then select count(*) into closed from unnest(gm_uids(st->'alive')) x where ca = any(sh_closed(st, x)); end if;
  return case fx
    when 'seat_plus' then s + 1 < a
    when 'seat_minus' then s >= 2
    when 'skip' then rd < 5 and nd > 0
    when 'extra' then rd < 5 and nd > 0 and a - s > nd
    when 'mute_rand' then nd > 0
    when 'immune_rand' then nd > 0
    when 'fast' then coalesce((st->>'tsec')::int, 0) > 0
    when 'trump_back' then exists (select 1 from unnest(gm_uids(st->'alive')) x where coalesce(st->'used', '[]'::jsonb) ? x::text)
    when 'open_all' then closed >= 2
    when 'force_rand' then closed >= 1
    else true
  end;
end $$;

-- применить событие: всё видно всем, чужие карты меняются только через те же sh_set / sh_open, что и у козырей
create or replace function sh_event_apply(g uuid, st jsonb, id_ text) returns jsonb language plpgsql security definer set search_path = public as $$
declare D_ jsonb := sh_data(); fx text := D_->'ev'->id_->>0; ca text := nullif(D_->'ev'->id_->>1, ''); al uuid[] := gm_uids(st->'alive'); n int := array_length(al, 1); u uuid; who uuid; vals text[]; i int; th jsonb; nx text;
begin
  if fx = 'open_all' then
    foreach u in array al loop st := sh_open(g, st, u, ca); end loop;
  elsif fx = 'shuffle_all' then
    vals := array(select sh_hand(g, x)->>ca from unnest(al) x order by random());
    for i in 1..n loop st := sh_set(g, st, al[i], ca, vals[i]); end loop;
  elsif fx = 'reroll_all' then
    foreach u in array al loop st := sh_set(g, st, u, ca, sh_draw(g, ca)); end loop;
  elsif fx = 'rotate' then
    vals := array(select sh_hand(g, x)->>ca from unnest(al) with ordinality t(x, o) order by o);
    for i in 1..n loop st := sh_set(g, st, al[i], ca, vals[(i % n) + 1]); end loop;
  elsif fx = 'force_rand' then
    select x into who from unnest(al) x where ca = any(sh_closed(st, x)) order by random() limit 1;
    st := sh_open(g, st, who, ca);
  elsif fx = 'reroll_rand' then
    who := al[1 + floor(random() * n)::int];
    st := sh_set(g, st, who, ca, sh_draw(g, ca));
  elsif fx = 'heal_rand' then
    who := al[1 + floor(random() * n)::int];
    st := sh_set(g, st, who, 'health', 'h01');
  elsif fx = 'sick_rand' then
    who := al[1 + floor(random() * n)::int];
    select x into nx from jsonb_array_elements_text(D_->'health') x where coalesce(D_->'tags'->x, '[]'::jsonb) ?| array['sick', 'weak'] order by random() limit 1;
    st := sh_set(g, st, who, 'health', nx);
  elsif fx = 'seat_plus' then
    st := st || jsonb_build_object('seats', (st->>'seats')::int + 1);
  elsif fx = 'seat_minus' then
    st := st || jsonb_build_object('seats', (st->>'seats')::int - 1);
  elsif fx = 'skip' then
    st := st || jsonb_build_object('skip', true);
  elsif fx = 'extra' then
    st := st || jsonb_build_object('exPlus', 1);
  elsif fx in ('mute_rand', 'immune_rand') then
    who := al[1 + floor(random() * n)::int];
    st := jsonb_set(st, array['mods'], coalesce(st->'mods', '{}'::jsonb) || jsonb_build_object(replace(fx, '_rand', ''), jsonb_build_array(who::text)));
  elsif fx = 'fast' then
    st := st || jsonb_build_object('tround', greatest(15, (st->>'tsec')::int / 2));
  elsif fx = 'trump_back' then
    select x into who from unnest(al) x where coalesce(st->'used', '[]'::jsonb) ? x::text order by random() limit 1;
    st := st || jsonb_build_object('used', (st->'used') - who::text);
  elsif fx = 'threat_add' then
    select threats into th from shron_secret where game_id = g;
    select x into nx from jsonb_array_elements_text(D_->'th') x where not th ? x order by random() limit 1;
    if nx is not null then update shron_secret set threats = th || to_jsonb(nx) where game_id = g; end if;
  elsif fx = 'threat_drop' then
    select threats into th from shron_secret where game_id = g;
    if jsonb_array_length(th) > 1 then
      update shron_secret set threats = th - 0 where game_id = g;
      st := st || jsonb_build_object('dropped', coalesce((st->>'dropped')::int, 0) + 1);
    end if;
  end if;
  st := st || jsonb_build_object('event', jsonb_build_object('id', id_, 'u', who), 'evs', coalesce(st->'evs', '[]'::jsonb) || to_jsonb(id_));
  return sh_ev(st, jsonb_build_object('k', 'event', 'id', id_, 'u', who));
end $$;

create or replace function sh_event(g uuid, st jsonb) returns jsonb language plpgsql security definer set search_path = public as $$
declare id_ text;
begin
  if not coalesce((st->>'evOn')::boolean, false) or (st->>'round')::int < 2 then return st; end if;
  select e.key into id_ from jsonb_each(sh_data()->'ev') e
    where not coalesce(st->'evs', '[]'::jsonb) ? e.key and sh_event_fits(st, e.value->>0, nullif(e.value->>1, ''))
    order by random() limit 1;
  if id_ is null then return st; end if;
  return sh_event_apply(g, st, id_);
end $$;

create or replace function sh_go_round(g uuid, st jsonb) returns void language plpgsql security definer set search_path = public as $$
declare rd int := coalesce((st->>'round')::int, 0) + 1; ord uuid[] := gm_uids(st->'order'); n int := array_length(ord, 1); first_ uuid;
begin
  st := ((st - 'tround') - 'event') || jsonb_build_object('round', rd, 'shOpen', least(rd, 5), 'done', '[]'::jsonb, 'deals', '[]'::jsonb, 'dealt', '[]'::jsonb, 'mods', '{}'::jsonb, 'cand', '[]'::jsonb, 'rv', false, 'skip', false, 'ex', 0, 'exPlus', 0);
  st := sh_ev(st, jsonb_build_object('k', 'round', 'r', rd, 'id', st->'sh'->>(least(rd, 5) - 1)));
  st := sh_event(g, st);
  first_ := gm_next(ord, ord[((rd - 2 + n) % n) + 1], gm_uids(st->'alive'));
  perform sh_turn(g, st, first_);
end $$;

revoke all on function sh_event_fits(jsonb, text, text), sh_event_apply(uuid, jsonb, text), sh_event(uuid, jsonb), sh_go_round(uuid, jsonb) from public, anon, authenticated;

-- приметы в анкете: их стало больше
create or replace function sh_bio() returns text language plpgsql volatile as $$
declare a int;
begin
  a := case when random() < 0.72 then 18 + floor(random() * 28)::int else 46 + floor(random() * 30)::int end;
  return (case when random() < 0.5 then 'm' else 'f' end) || a || (array['a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p'])[1 + floor(random() * 16)::int];
end $$;

create or replace function sh_create(o jsonb default '{}') returns uuid language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); id_ uuid; code_ text; tries int := 0; m text; ms text; t_ int := 0;
begin
  if not has_world() then raise exception 'no access'; end if;
  if not sh_can_lead(me_) then raise exception 'not a leader'; end if;
  if (select count(*) from world_games where a = me_ and status = 'invite' and created_at > now() - interval '1 hour') >= 10 then raise exception 'too many'; end if;
  m := case when o->>'mode' = 'online' then 'online' else 'live' end;
  ms := case when o->>'mission' = 'revive' then 'revive' else 'survive' end;
  if (o->>'timer') ~ '^[0-9]+$' and (o->>'timer')::int in (0, 30, 45, 60, 90, 120, 180) then t_ := (o->>'timer')::int; end if;
  loop
    code_ := lpad(floor(random() * 10000)::int::text, 4, '0'); tries := tries + 1;
    exit when not exists (select 1 from world_games where kind = 'shron' and status in ('invite', 'active') and state->>'code' = code_);
    if tries > 50 then raise exception 'no code'; end if;
  end loop;
  insert into world_games (kind, a, b, players, lobby, opts, state)
  values ('shron', me_, null, array[me_], jsonb_build_object(me_::text, 'in'), '{}'::jsonb,
    jsonb_build_object('code', code_, 'mode', m, 'mission', ms, 'trumps', coalesce((o->>'trumps')::boolean, true), 'host', me_, 'phase', 'lobby', 'tsec', t_, 'evOn', coalesce((o->>'events')::boolean, true))
      || case when m = 'live' and coalesce((o->>'narrator')::boolean, false) then jsonb_build_object('narrator', me_) else '{}'::jsonb end)
  returning id into id_;
  return id_;
end $$;

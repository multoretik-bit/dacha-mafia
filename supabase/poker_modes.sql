-- 11.11.2026: «Ривер» — режимы стола и выход со своими фишками.
--  · Кеш: играете сколько хотите, блайнды не растут, докупка без лимита.
--  · Турнир: блайнды растут каждые 10 раздач, 3 додепа на человека, до последнего.
--  · Ушёл сам или не походил за минуту — фишки остаются за ним (не делятся между остальными), можно вернуться с ними же.

create or replace function public.game_create(k text, opps uuid[], o jsonb default '{}'::jsonb) returns uuid
language plpgsql security definer set search_path to 'public' as $function$
declare id_ uuid; me_ uuid := auth.uid(); ps uuid[]; lb jsonb; stack int; mins int; u uuid; md text;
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
  md := o->>'mode';
  insert into world_games (kind, a, b, players, lobby, opts)
  values (k, me_, case when array_length(ps, 1) = 1 then ps[1] end, array[me_] || ps, lb,
    case when k = 'poker' and md = 'cash' then jsonb_build_object('stack', stack, 'mode', 'cash', 'grow', false, 'rebuy', true)
      when k = 'poker' and md = 'tour' then jsonb_build_object('stack', stack, 'mode', 'tour', 'grow', true, 'rebuy', true, 'rebuys', 3)
      when k = 'poker' then jsonb_build_object('stack', stack, 'grow', coalesce((o->>'grow')::boolean, true), 'rebuy', coalesce((o->>'rebuy')::boolean, true))
      when k = 'magnat' then jsonb_build_object('mins', mins) else '{}'::jsonb end)
  returning id into id_;
  return id_;
end $function$;

-- rebuys already used (the first stack is not a rebuy)
create or replace function public.pk_rebuys_used(st jsonb, u uuid) returns int language sql immutable as $$
  select greatest(0, coalesce((st->'buy'->>u::text)::int, coalesce((st->>'stack')::int, 500)) / greatest(1, coalesce((st->>'stack')::int, 500)) - 1)
$$;

-- leaving: whatever is not in the pot stays his; the hand goes on without him
create or replace function public.pk_leave(g uuid, u uuid, why text) returns void
language plpgsql security definer set search_path to 'public' as $function$
declare r world_games; st jsonb; outp uuid[]; seats uuid[]; live uuid[]; ch jsonb; x int;
begin
  select * into r from world_games where id = g;
  st := r.state; outp := gm_uids(st->'out'); if not u = any(outp) then outp := outp || u; end if;
  live := array_remove(gm_uids(st->'live'), u); ch := coalesce(st->'chips', '{}');
  x := gm_int(ch, u);
  seats := array(select q from unnest(r.players) q where (gm_int(ch, q) > 0 or (q = any(live) and st->>'street' not in ('result', 'wait'))) and not q = any(outp));
  st := st || jsonb_build_object('live', to_jsonb(live), 'out', to_jsonb(outp),
    'left', coalesce(st->'left', '{}'::jsonb) || jsonb_build_object(u::text, x),
    'la', jsonb_build_object('u', u, 'a', 'leave', 'x', 0, 'i', coalesce((st->'la'->>'i')::int, 0) + 1),
    'log', (select left(coalesce(nullif(nick, ''), 'Дачник'), 18) from profiles where id = u) || ' ' || why || case when x > 0 then ' · ' || x || ' фишек остаются за ним' else '' end);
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
end $function$;

-- one left with chips: a minute for a rebuy — only for those who still have one
create or replace function public.pk_wait(g uuid, w uuid) returns void
language plpgsql security definer set search_path to 'public' as $function$
declare r world_games; st jsonb;
begin
  select * into r from world_games where id = g;
  st := r.state;
  if coalesce((r.opts->>'rebuy')::boolean, true) and exists (select 1 from unnest(r.players) q
      where q is distinct from w and coalesce(r.lobby->>q::text, 'in') = 'in' and st->'chips' ? q::text and gm_int(st->'chips', q) = 0 and not coalesce(st->'left', '{}'::jsonb) ? q::text
        and (r.opts->>'rebuys' is null or pk_rebuys_used(st, q) < (r.opts->>'rebuys')::int)) then
    update world_games set state = st || jsonb_build_object('street', 'wait', 'live', '[]'::jsonb, 'allin', '[]'::jsonb, 'bet', '{}'::jsonb, 'contrib', '{}'::jsonb, 'pot', 0,
      'log', 'Фишки остались у одного. Минута на докупку — потом стол закроется'), turn = null, ver = ver + 1, updated_at = now() where id = g;
  else
    perform pk_finish(g, w);
  end if;
end $function$;

-- rebuy (tournament: 3 at most) — or come back with your own chips after leaving
create or replace function public.poker_rebuy(g uuid) returns void
language plpgsql security definer set search_path to 'public' as $function$
declare r world_games; me_ uuid := auth.uid(); st jsonb; stack int; seats uuid[]; nick_ text; x int;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'poker' or r.status <> 'active' or me_ is null or not me_ = any(r.players) or coalesce(r.lobby->>me_::text, 'in') <> 'in' then raise exception 'not your game'; end if;
  st := r.state; x := gm_int(st->'chips', me_);
  nick_ := (select left(coalesce(nullif(nick, ''), 'Дачник'), 18) from profiles where id = me_);
  if me_ = any(gm_uids(st->'live')) and st->>'street' not in ('result', 'wait') then raise exception 'in hand'; end if;
  if x > 0 and me_ = any(gm_uids(st->'out')) then
    st := st || jsonb_build_object('out', to_jsonb(array_remove(gm_uids(st->'out'), me_)), 'left', coalesce(st->'left', '{}'::jsonb) - me_::text,
      'la', jsonb_build_object('u', me_, 'a', 'back', 'x', 0, 'i', coalesce((st->'la'->>'i')::int, 0) + 1),
      'log', nick_ || ' возвращается за стол со своими ' || x || ' — со следующей раздачи');
  else
    if not coalesce((r.opts->>'rebuy')::boolean, true) then raise exception 'no rebuy'; end if;
    if x > 0 then raise exception 'still has chips'; end if;
    if r.opts->>'rebuys' is not null and pk_rebuys_used(st, me_) >= (r.opts->>'rebuys')::int then raise exception 'no rebuys left'; end if;
    stack := coalesce((st->>'stack')::int, (r.opts->>'stack')::int, 500);
    st := jsonb_set(st, array['chips', me_::text], to_jsonb(stack))
      || jsonb_build_object('out', to_jsonb(array_remove(gm_uids(st->'out'), me_)), 'left', coalesce(st->'left', '{}'::jsonb) - me_::text,
        'buy', coalesce(st->'buy', '{}'::jsonb) || jsonb_build_object(me_::text, coalesce((st->'buy'->>me_::text)::int, stack) + stack),
        'la', jsonb_build_object('u', me_, 'a', 'rebuy', 'x', stack, 'i', coalesce((st->'la'->>'i')::int, 0) + 1),
        'log', nick_ || ' докупается на ' || stack || ' — сядет со следующей раздачи');
  end if;
  update world_games set state = st, ver = ver + 1 where id = g;
  if st->>'street' = 'wait' then
    seats := array(select q from unnest(r.players) q where gm_int(st->'chips', q) > 0 and not q = any(gm_uids(st->'out')));
    if array_length(seats, 1) >= 2 then perform pk_deal(g); end if;
  end if;
end $function$;

-- showdown: the last bust gives a minute for a rebuy instead of closing at once
CREATE OR REPLACE FUNCTION public.pk_showdown(g uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r world_games; st jsonb; live uuid[]; ch jsonb; ct jsonb; board text[]; sc jsonb := '{}'; shown jsonb := '{}'; h text[]; p uuid; s bigint;
        lv int; prev int := 0; portion int; elig uuid[]; best bigint; wins uuid[]; share int; rem int; won jsonb := '{}'; lst jsonb := '[]'; seats uuid[]; outp uuid[];
begin
  select * into r from world_games where id = g;
  st := r.state; live := gm_uids(st->'live'); ch := st->'chips'; ct := st->'contrib';
  select cards into board from durak_deck where game_id = g;
  if array_length(live, 1) = 1 then
    -- everybody else folded: no cards shown, the whole pot goes to the last one
    portion := (select coalesce(sum(value::int), 0) from jsonb_each_text(ct));
    won := jsonb_build_object(live[1]::text, portion);
    st := st || jsonb_build_object('board', st->'board');
  else
    foreach p in array live loop
      select cards into h from durak_hands where game_id = g and user_id = p;
      s := pk_best(h || board); sc := sc || jsonb_build_object(p::text, s); shown := shown || jsonb_build_object(p::text, to_jsonb(h));
    end loop;
    for lv in select distinct gm_int(ct, q) from unnest(live) q order by 1 loop
      portion := (select coalesce(sum(least(value::int, lv) - least(value::int, prev)), 0) from jsonb_each_text(ct));
      elig := array(select q from unnest(live) q where gm_int(ct, q) >= lv);
      best := (select max((sc->>q::text)::bigint) from unnest(elig) q);
      -- winners in seat order after the button (the odd chip goes to the first of them)
      wins := '{}'; p := (st->>'dealer')::uuid;
      for k in 1..array_length(r.players, 1) loop p := gm_next(r.players, p, r.players);
        if p = any(elig) and (sc->>p::text)::bigint = best then wins := wins || p; end if; end loop;
      share := portion / array_length(wins, 1); rem := portion - share * array_length(wins, 1);
      foreach p in array wins loop won := won || jsonb_build_object(p::text, gm_int(won, p) + share + case when p = wins[1] then rem else 0 end); end loop;
      prev := lv;
    end loop;
    st := st || jsonb_build_object('board', to_jsonb(board));
  end if;
  for p in select key::uuid from jsonb_each_text(won) loop
    ch := jsonb_set(ch, array[p::text], to_jsonb(gm_int(ch, p) + gm_int(won, p)));
    lst := lst || jsonb_build_array(jsonb_build_object('u', p, 'amt', gm_int(won, p), 'name', case when sc ? p::text then pk_name((sc->>p::text)::bigint) end));
  end loop;
  outp := gm_uids(st->'out');
  foreach p in array gm_uids(st->'seats') loop if gm_int(ch, p) = 0 and not p = any(outp) then outp := outp || p; end if; end loop;
  st := st || jsonb_build_object('chips', ch, 'bet', '{}'::jsonb, 'pot', 0, 'street', 'result', 'out', to_jsonb(outp), 'acted', '[]'::jsonb,
    'last', jsonb_build_object('hand', st->'hand', 'wins', lst, 'shown', shown, 'board', st->'board'),
    'log', (select string_agg(left(coalesce(nullif(pr.nick, ''), 'Дачник'), 18) || ' +' || (x->>'amt') || coalesce(' · ' || (x->>'name'), ''), ', ')
            from jsonb_array_elements(lst) x join profiles pr on pr.id = (x->>'u')::uuid));
  update world_games set state = st, turn = null, ver = ver + 1, updated_at = now() where id = g;
  seats := array(select q from unnest(r.players) q where gm_int(ch, q) > 0 and not q = any(outp));
  -- one left: a minute for a rebuy (if anybody still has one), then the table closes
  if coalesce(array_length(seats, 1), 0) <= 1 then perform pk_wait(g, seats[1]); end if;
end $function$;

-- 12.11.2026: «Дурак с мухлежом» — режим стола, виден всем за столом.
--  · можно крыть чем угодно и подкидывать любую карту;
--  · любой другой игрок может нажать на пару «Поймал!»:
--      кривая защита  → мухлевавший защитник берёт всё со стола;
--      кривой подкид  → карта возвращается в руку мухлевавшему (и чем её покрыли — защитнику);
--      зря заподозрил → один промах за кон, потом ловить нельзя до следующего кона;
--  · когда всё отбито, кон сам не закрывается — «бито» жмёт ходящий, у всех есть время присмотреться.
-- Кто где смухлевал, хранится в durak_deck (закрытая таблица, клиенты её не читают).

alter table durak_deck add column if not exists cheats jsonb not null default '[]'::jsonb;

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
      when k = 'magnat' then jsonb_build_object('mins', mins)
      when k = 'durak' and coalesce((o->>'cheat')::boolean, false) then jsonb_build_object('cheat', true)
      else '{}'::jsonb end)
  returning id into id_;
  return id_;
end $function$;

-- everything beaten: with cheating on, the round never closes by itself — the attacker says «бито»
create or replace function public.dk_settle(g uuid) returns void
language plpgsql security definer set search_path to 'public' as $function$
declare r world_games; st jsonb; tbl jsonb; open_ int; att uuid; def uuid; passed uuid[]; done_ uuid[]; act_ uuid[]; p uuid; who uuid; hands jsonb := '{}';
begin
  select * into r from world_games where id = g;
  if r.status <> 'active' then return; end if;
  st := r.state; tbl := st->'table'; att := (st->>'att')::uuid; def := (st->>'def')::uuid;
  passed := gm_uids(st->'passed'); done_ := gm_uids(st->'done');
  act_ := array(select x from unnest(r.players) x where not x = any(done_));
  select count(*) into open_ from jsonb_array_elements(tbl) p2 where p2->>1 is null;
  foreach p in array r.players loop hands := hands || jsonb_build_object(p::text, dk_hn(g, p)); end loop;
  st := st || jsonb_build_object('hands', hands);
  if open_ > 0 then who := def;
  elsif jsonb_array_length(tbl) = 0 then who := att;
  else
    p := att;
    for i in 1..coalesce(array_length(r.players, 1), 0) loop
      if p = any(act_) and not p = any(passed) and dk_can_throw(g, p, st) then who := p; exit; end if;
      p := gm_next(r.players, p, r.players);
    end loop;
    if who is null and coalesce((r.opts->>'cheat')::boolean, false) and att = any(act_) and att <> def and not att = any(passed) then who := att; end if;
    if who is null then update world_games set state = st where id = g; perform dk_round_end(g, false); return; end if;
  end if;
  update world_games set state = st, turn = who, ver = ver + 1, updated_at = now() where id = g;
end $function$;

create or replace function public.dk_round_end(g uuid, took boolean) returns void
language plpgsql security definer set search_path to 'public' as $function$
declare r world_games; st jsonb; tbl jsonb; att uuid; def uuid; deck text[]; done_ uuid[]; act_ uuid[]; ord uuid[]; p uuid; h text[]; need int;
        hands jsonb := '{}'; na uuid; nd uuid; tc text[]; los uuid;
begin
  select * into r from world_games where id = g;
  st := r.state; tbl := st->'table'; att := (st->>'att')::uuid; def := (st->>'def')::uuid; done_ := gm_uids(st->'done');
  tc := array(select p2->>0 from jsonb_array_elements(tbl) p2 union all select p2->>1 from jsonb_array_elements(tbl) p2 where p2->>1 is not null);
  if took then update durak_hands set cards = durak_hands.cards || tc where game_id = g and user_id = def;
  else st := jsonb_set(st, '{out}', to_jsonb(coalesce((st->>'out')::int, 0) + coalesce(array_length(tc, 1), 0))); end if;
  update durak_deck set cheats = '[]'::jsonb where game_id = g;
  act_ := array(select x from unnest(r.players) x where not x = any(done_));
  ord := array[att];
  p := att;
  loop p := gm_next(r.players, p, act_); exit when p is null or p = att; if p <> def then ord := ord || p; end if; end loop;
  if def <> att then ord := ord || def; end if;
  select cards into deck from durak_deck where game_id = g;
  foreach p in array ord loop
    select cards into h from durak_hands where game_id = g and user_id = p;
    need := greatest(0, 6 - coalesce(array_length(h, 1), 0));
    if need > 0 and coalesce(array_length(deck, 1), 0) > 0 then
      h := coalesce(h, '{}') || deck[1:need]; deck := coalesce(deck[need + 1:], '{}');
      update durak_hands set cards = h where game_id = g and user_id = p;
    end if;
  end loop;
  update durak_deck set cards = coalesce(deck, '{}') where game_id = g;
  if coalesce(array_length(deck, 1), 0) = 0 then
    foreach p in array r.players loop
      if not p = any(done_) and dk_hn(g, p) = 0 then done_ := done_ || p; end if;
    end loop;
  end if;
  act_ := array(select x from unnest(r.players) x where not x = any(done_));
  foreach p in array r.players loop hands := hands || jsonb_build_object(p::text, dk_hn(g, p)); end loop;
  st := st || jsonb_build_object('table', '[]'::jsonb, 'passed', '[]'::jsonb, 'miss', '[]'::jsonb, 'done', to_jsonb(done_), 'hands', hands,
    'deck', coalesce(array_length(deck, 1), 0), 'log', case when took then 'Взял карты' else 'Бито' end);
  if coalesce(array_length(act_, 1), 0) <= 1 then
    los := act_[1];
    st := st || jsonb_build_object('loser', los);
    update world_games set state = st, status = 'done', result = case when los is null then 'draw' else 'durak' end,
      winner = done_[1], turn = null, ver = ver + 1, updated_at = now() where id = g;
    foreach p in array r.players loop perform world_xp(p, case when los is null then 15 when p = los then 10 else 20 end); end loop;
    return;
  end if;
  if took then na := gm_next(r.players, def, act_);
  else na := case when def = any(act_) then def else gm_next(r.players, def, act_) end; end if;
  nd := gm_next(r.players, na, act_);
  st := st || jsonb_build_object('att', na, 'def', nd, 'limit', least(6, dk_hn(g, nd)));
  update world_games set state = st, turn = na, ver = ver + 1, updated_at = now() where id = g;
end $function$;

create or replace function public.durak_play(g uuid, act text, card text default null, i integer default null) returns void
language plpgsql security definer set search_path to 'public' as $function$
declare r world_games; st jsonb; tbl jsonb; h text[]; tr text; att uuid; def uuid; me_ uuid := auth.uid();
        ranks text[]; open_ int; a_c text; lim int; passed uuid[]; done_ uuid[]; nick text; la_ jsonb;
        cheat boolean; ch jsonb; e jsonb; who uuid; wnick text; pr jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'durak' or not (me_ = any(r.players)) then raise exception 'not your game'; end if;
  if r.status <> 'active' then raise exception 'game over'; end if;
  cheat := coalesce((r.opts->>'cheat')::boolean, false);
  st := r.state; tbl := st->'table'; tr := st->>'trump'; att := (st->>'att')::uuid; def := (st->>'def')::uuid;
  passed := gm_uids(st->'passed'); done_ := gm_uids(st->'done'); lim := coalesce((st->>'limit')::int, 6);
  if me_ = any(done_) then raise exception 'you are out'; end if;
  select cards into h from durak_hands where game_id = g and user_id = me_;
  select left(coalesce(nullif(p.nick, ''), 'Дачник'), 18) into nick from profiles p where id = me_;
  select count(*) into open_ from jsonb_array_elements(tbl) p2 where p2->>1 is null;

  la_ := jsonb_build_object('u', me_, 'a', act, 'c', card, 'i', coalesce((st->'la'->>'i')::int, 0) + 1);

  if act = 'attack' then
    if me_ = def then raise exception 'not your turn'; end if;
    if card is null or not (card = any(h)) then raise exception 'no such card'; end if;
    if jsonb_array_length(tbl) = 0 then
      if me_ <> att then raise exception 'not your turn'; end if;
      lim := least(6, dk_hn(g, def));
    else
      if jsonb_array_length(tbl) >= lim or open_ + 1 > dk_hn(g, def) then raise exception 'table full'; end if;
      select array_agg(left(x, 1)) into ranks from (select p2->>0 x from jsonb_array_elements(tbl) p2 union all select p2->>1 from jsonb_array_elements(tbl) p2 where p2->>1 is not null) z;
      if not (left(card, 1) = any(ranks)) then
        if not cheat then raise exception 'rank not on table'; end if;
        update durak_deck set cheats = cheats || jsonb_build_array(jsonb_build_object('k', 'att', 'i', jsonb_array_length(tbl), 'u', me_)) where game_id = g;
      end if;
    end if;
    update durak_hands set cards = array_remove(cards, card) where game_id = g and user_id = me_;
    st := st || jsonb_build_object('table', tbl || jsonb_build_array(jsonb_build_array(card, null)), 'limit', lim, 'passed', '[]'::jsonb,
      'log', nick || case when jsonb_array_length(tbl) = 0 then ' ходит ' else ' подкидывает ' end || card);

  elsif act = 'defend' then
    if me_ <> def then raise exception 'not your turn'; end if;
    if card is null or not (card = any(h)) then raise exception 'no such card'; end if;
    if tbl->i is null or (tbl->i)->>1 is not null then raise exception 'bad pair'; end if;
    a_c := (tbl->i)->>0;
    if not ((right(card, 1) = right(a_c, 1) and dk_rank(card) > dk_rank(a_c)) or (right(card, 1) = right(tr, 1) and right(a_c, 1) <> right(tr, 1))) then
      if not cheat then raise exception 'does not beat'; end if;
      update durak_deck set cheats = cheats || jsonb_build_array(jsonb_build_object('k', 'def', 'i', i, 'u', me_)) where game_id = g;
    end if;
    update durak_hands set cards = array_remove(cards, card) where game_id = g and user_id = me_;
    st := st || jsonb_build_object('table', jsonb_set(tbl, array[i::text], jsonb_build_array(a_c, card)), 'log', nick || ' бьёт ' || a_c || ' картой ' || card);

  elsif act = 'take' then
    if me_ <> def or open_ = 0 then raise exception 'not your turn'; end if;
    update world_games set state = st where id = g;
    perform dk_round_end(g, true);
    update world_games set state = jsonb_set(state, '{log}', to_jsonb(nick || ' берёт')) || jsonb_build_object('la', la_) where id = g;
    return;

  elsif act = 'pass' then
    if me_ = def or jsonb_array_length(tbl) = 0 or open_ > 0 then raise exception 'not your turn'; end if;
    if not me_ = any(passed) then passed := passed || me_; end if;
    st := st || jsonb_build_object('passed', to_jsonb(passed));

  elsif act = 'catch' then
    if not cheat then raise exception 'bad action'; end if;
    if i is null or tbl->i is null then raise exception 'bad pair'; end if;
    select cheats into ch from durak_deck where game_id = g;
    select x into e from jsonb_array_elements(coalesce(ch, '[]'::jsonb)) x
      where (x->>'i')::int = i and (x->>'u')::uuid <> me_ order by (x->>'k') = 'def' desc limit 1;
    if e is null then
      if me_ = any(gm_uids(st->'miss')) then raise exception 'one miss per round'; end if;
      la_ := la_ || jsonb_build_object('ok', false);
      update world_games set state = st || jsonb_build_object('miss', coalesce(st->'miss', '[]'::jsonb) || to_jsonb(me_::text),
        'log', nick || ' зря заподозрил мухлёж', 'la', la_), ver = ver + 1 where id = g;
      return;
    end if;
    who := (e->>'u')::uuid;
    select left(coalesce(nullif(p.nick, ''), 'Дачник'), 18) into wnick from profiles p where id = who;
    la_ := la_ || jsonb_build_object('ok', true, 'who', who, 'k', e->>'k');
    if e->>'k' = 'def' then
      -- the defender covered with a wrong card: he takes everything on the table
      update world_games set state = st where id = g;
      perform dk_round_end(g, true);
      update world_games set state = jsonb_set(state, '{log}', to_jsonb(nick || ' поймал ' || wnick || ' на мухлеже — ' || wnick || ' берёт')) || jsonb_build_object('la', la_) where id = g;
      return;
    end if;
    -- a wrong card was thrown: it goes back to whoever threw it, the cover (if any) back to the defender
    pr := tbl->i;
    update durak_hands set cards = cards || array[pr->>0] where game_id = g and user_id = who;
    if pr->>1 is not null then update durak_hands set cards = cards || array[pr->>1] where game_id = g and user_id = def; end if;
    tbl := (select coalesce(jsonb_agg(x order by n), '[]'::jsonb) from jsonb_array_elements(tbl) with ordinality t(x, n) where n - 1 <> i);
    update durak_deck set cheats = (select coalesce(jsonb_agg(case when (x->>'i')::int > i then jsonb_set(x, '{i}', to_jsonb((x->>'i')::int - 1)) else x end), '[]'::jsonb)
      from jsonb_array_elements(ch) x where (x->>'i')::int <> i) where game_id = g;
    st := st || jsonb_build_object('table', tbl, 'log', nick || ' поймал ' || wnick || ' на мухлеже — карта вернулась');
  else raise exception 'bad action';
  end if;

  update world_games set state = st || jsonb_build_object('la', la_) where id = g;
  perform dk_settle(g);
end $function$;

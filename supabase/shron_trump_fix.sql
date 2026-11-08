-- 08.11.2026: козырь открыл последнюю закрытую карту ходящего игрока: ему нечего открывать, ход можно передать.
-- Функция ниже — текущая версия из базы, добавлена только эта проверка перед сохранением.
CREATE OR REPLACE FUNCTION public.sh_trump(g uuid, t uuid DEFAULT NULL::uuid, c text DEFAULT NULL::text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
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
  -- a joker could have opened the last closed card of the player whose turn it is: nothing is left to open, the turn can be passed
  if ph = 'reveal' and not coalesce((st->>'rev')::boolean, false) and keep_turn is not null and coalesce(array_length(sh_closed(st, keep_turn), 1), 0) = 0 then st := st || jsonb_build_object('rev', true); end if;
  perform sh_save(g, st, keep_turn);
  return res;
end $function$;

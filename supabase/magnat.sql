-- 10.11.2026: «Дачный магнат» — своя настольная игра про участки на Пхукете, 2–6 дачников, деньги только игровые.
-- Партия = world_games (kind 'magnat'), лобби как у «Дурака». Всё в state и видно всем: кубики бросает сервер.
-- state: phase roll|buy|act, pos/cash/jail/free/afk {uid:int}, own {клетка:uid}, lvl {клетка:0..5}, out [uid], dice [a,b], dbl,
--        pend (клетка на покупку), card (последняя карточка), trade (предложение сделки), log [{u,x,o}], n, end_at (если на время).
-- И общий рейтинг онлайн-игр: games_rating().

alter table world_games drop constraint if exists world_games_kind_check;
alter table world_games add constraint world_games_kind_check check (kind in ('chess', 'checkers', 'durak', 'poker', 'shron', 'sea', 'magnat'));

create or replace function mg_board() returns jsonb language sql immutable as $$ select '[
 {"t":"go","n":"Старт"},
 {"t":"p","g":0,"n":"Ночной рынок","p":60,"h":50},
 {"t":"p","g":0,"n":"Рынок Банзаан","p":60,"h":50},
 {"t":"card","n":"Дачный чат"},
 {"t":"tr","n":"Тук-тук","p":200},
 {"t":"p","g":1,"n":"Смузи-бар","p":100,"h":50},
 {"t":"p","g":1,"n":"Кафе на Кароне","p":120,"h":50},
 {"t":"jail","n":"Визаран"},
 {"t":"p","g":2,"n":"Ката-Ной","p":140,"h":100},
 {"t":"tax","n":"Штраф за шлем","x":100},
 {"t":"p","g":2,"n":"Ката-Бич","p":160,"h":100},
 {"t":"tr","n":"Байк-прокат","p":200},
 {"t":"p","g":3,"n":"Олд-Таун","p":180,"h":100},
 {"t":"p","g":3,"n":"Пхукет-Таун","p":200,"h":100},
 {"t":"rest","n":"Пляж"},
 {"t":"p","g":4,"n":"Сурин","p":220,"h":150},
 {"t":"card","n":"Дачный чат"},
 {"t":"p","g":4,"n":"Камала","p":240,"h":150},
 {"t":"tr","n":"Лонгтейл","p":200},
 {"t":"p","g":5,"n":"Раваи","p":260,"h":150},
 {"t":"p","g":5,"n":"Найхарн","p":280,"h":150},
 {"t":"gojail","n":"На визаран"},
 {"t":"p","g":6,"n":"ALI BBQ","p":300,"h":200},
 {"t":"p","g":6,"n":"Банг-Тао","p":320,"h":200},
 {"t":"tr","n":"Сонгтэо","p":200},
 {"t":"tax","n":"Счёт за свет","x":150},
 {"t":"p","g":7,"n":"Патонг","p":350,"h":200},
 {"t":"p","g":7,"n":"Дача","p":400,"h":200}]'::jsonb $$;

create or replace function mg_cards() returns jsonb language sql immutable as $$ select '[
 {"k":"cash","v":50,"x":"сдал байк туристу: +50"},
 {"k":"cash","v":100,"x":"выиграл в мафию на Даче: +100"},
 {"k":"cash","v":-50,"x":"скинулся на BBQ: −50"},
 {"k":"each","v":20,"x":"празднует день рождения — каждый дарит по 20"},
 {"k":"payeach","v":20,"x":"угощает всех смузи — по 20 каждому"},
 {"k":"cash","v":-40,"x":"штраф за парковку байка: −40"},
 {"k":"cash","v":30,"x":"кэшбэк за такси: +30"},
 {"k":"repair","v":25,"w":100,"x":"после шторма чинит крыши: 25 за домик, 100 за виллу"},
 {"k":"move","v":27,"x":"едет на Дачу"},
 {"k":"back","v":3,"x":"ливень в Патонге — назад на 3 клетки"},
 {"k":"jail","x":"забыл продлить визу — на визаран"},
 {"k":"free","x":"получает продление визы — уедет с визарана бесплатно"},
 {"k":"move","v":0,"x":"ловит тук-тук до старта"},
 {"k":"cash","v":60,"x":"нашёл деньги в шортах: +60"},
 {"k":"cash","v":-60,"x":"везёт дачного кота к ветеринару: −60"},
 {"k":"cash","v":80,"x":"продал фото заката: +80"},
 {"k":"move","v":18,"x":"плывёт на лонгтейле"},
 {"k":"cash","v":-100,"x":"разбил скутер: −100"}]'::jsonb $$;

create or replace function mg_i(st jsonb, k text, u uuid) returns int language sql immutable as $$ select coalesce((st->k->>u::text)::int, 0) $$;
create or replace function mg_add(st jsonb, k text, u uuid, v int) returns jsonb language sql immutable as $$
  select jsonb_set(st, array[k, u::text], to_jsonb(mg_i(st, k, u) + v)) $$;
create or replace function mg_out(st jsonb, u uuid) returns boolean language sql immutable as $$ select coalesce(st->'out', '[]'::jsonb) ? u::text $$;
create or replace function mg_lv(st jsonb, c int) returns int language sql immutable as $$ select coalesce((st->'lvl'->>c::text)::int, 0) $$;

create or replace function mg_log(st jsonb, u uuid, x text, o uuid default null) returns jsonb language plpgsql immutable as $$
declare lg jsonb := coalesce(st->'log', '[]'::jsonb) || jsonb_build_array(jsonb_strip_nulls(jsonb_build_object('u', u, 'x', x, 'o', o)));
begin
  if jsonb_array_length(lg) > 30 then lg := lg - 0; end if;
  return st || jsonb_build_object('log', lg, 'n', coalesce((st->>'n')::int, 0) + 1);
end $$;

-- base rent ≈ 8 % of the price; houses ×5 ×15 ×40 ×55, villa ×70; the whole colour group without houses — double
create or replace function mg_rent(c int, lv int, full_ boolean) returns int language sql immutable as $$
  select (round(((mg_board()->c->>'p')::int) * 0.08) * (array[1, 5, 15, 40, 55, 70])[lv + 1] * case when lv = 0 and full_ then 2 else 1 end)::int $$;
create or replace function mg_full(st jsonb, ow text, grp int) returns boolean language sql immutable as $$
  select not exists (select 1 from jsonb_array_elements(mg_board()) with ordinality b(c, i) where (c->>'g')::int = grp and coalesce(st->'own'->>(i - 1)::text, '') <> ow) $$;
create or replace function mg_grp_lv(st jsonb, grp int, hi boolean) returns int language sql immutable as $$
  select case when hi then max(coalesce((st->'lvl'->>(i - 1)::text)::int, 0)) else min(coalesce((st->'lvl'->>(i - 1)::text)::int, 0)) end
  from jsonb_array_elements(mg_board()) with ordinality b(c, i) where (c->>'g')::int = grp $$;
create or replace function mg_worth(st jsonb, u uuid) returns int language sql immutable as $$
  select mg_i(st, 'cash', u) + coalesce((select sum((mg_board()->(e.key::int)->>'p')::int + mg_lv(st, e.key::int) * coalesce((mg_board()->(e.key::int)->>'h')::int, 0))
    from jsonb_each_text(coalesce(st->'own', '{}'::jsonb)) e where e.value = u::text), 0)::int $$;

-- pay amt to cr (null = bank); short of money — houses, then plots go back to the bank at half price; still short — bankrupt
create or replace function mg_pay(st jsonb, u uuid, cr uuid, amt int) returns jsonb language plpgsql immutable as $$
declare b jsonb := mg_board(); best int; lv int; got int;
begin
  if amt <= 0 or mg_out(st, u) then return st; end if;
  loop
    exit when mg_i(st, 'cash', u) >= amt;
    select e.key::int into best from jsonb_each_text(coalesce(st->'own', '{}'::jsonb)) e
      where e.value = u::text and mg_lv(st, e.key::int) > 0 order by mg_lv(st, e.key::int) desc, (b->(e.key::int)->>'h')::int desc limit 1;
    if best is not null then
      lv := mg_lv(st, best); got := (b->best->>'h')::int / 2;
      st := jsonb_set(st, array['lvl', best::text], to_jsonb(lv - 1)); st := mg_add(st, 'cash', u, got);
      st := mg_log(st, u, 'продаёт домик на «' || (b->best->>'n') || '» за ' || got);
      continue;
    end if;
    select e.key::int into best from jsonb_each_text(coalesce(st->'own', '{}'::jsonb)) e
      where e.value = u::text order by (b->(e.key::int)->>'p')::int limit 1;
    if best is not null then
      got := (b->best->>'p')::int / 2;
      st := jsonb_set(jsonb_set(st, '{own}', (st->'own') - best::text), '{lvl}', coalesce(st->'lvl', '{}'::jsonb) - best::text); st := mg_add(st, 'cash', u, got);
      st := mg_log(st, u, 'продаёт банку «' || (b->best->>'n') || '» за ' || got);
      continue;
    end if;
    exit;
  end loop;
  if mg_i(st, 'cash', u) >= amt then
    st := mg_add(st, 'cash', u, -amt);
    if cr is not null then st := mg_add(st, 'cash', cr, amt); end if;
    return st;
  end if;
  got := mg_i(st, 'cash', u);
  if cr is not null and got > 0 then st := mg_add(st, 'cash', cr, got); end if;
  st := jsonb_set(st, array['cash', u::text], '0'::jsonb);
  st := jsonb_set(st, '{jail}', coalesce(st->'jail', '{}'::jsonb) - u::text);
  st := st || jsonb_build_object('out', coalesce(st->'out', '[]'::jsonb) || to_jsonb(u::text));
  return mg_log(st, u, case when cr is null then 'банкрот — выбывает' else 'банкрот: отдаёт {o} последние ' || got || ' и выбывает' end, cr);
end $$;

-- leaves the game: everything goes back to the bank
create or replace function mg_quit(st jsonb, u uuid, why text) returns jsonb language plpgsql immutable as $$
declare e record;
begin
  if mg_out(st, u) then return st; end if;
  for e in select key from jsonb_each_text(coalesce(st->'own', '{}'::jsonb)) where value = u::text loop
    st := jsonb_set(jsonb_set(st, '{own}', (st->'own') - e.key), '{lvl}', coalesce(st->'lvl', '{}'::jsonb) - e.key);
  end loop;
  st := jsonb_set(st, array['cash', u::text], '0'::jsonb);
  st := jsonb_set(st, '{jail}', coalesce(st->'jail', '{}'::jsonb) - u::text);
  st := st || jsonb_build_object('out', coalesce(st->'out', '[]'::jsonb) || to_jsonb(u::text));
  if st->'trade'->>'from' = u::text or st->'trade'->>'to' = u::text then st := st - 'trade'; end if;
  return mg_log(st, u, why);
end $$;

create or replace function mg_tojail(st jsonb, u uuid) returns jsonb language sql immutable as $$
  select mg_log(jsonb_set(jsonb_set(st, array['pos', u::text], '7'::jsonb), array['jail', u::text], '0'::jsonb) || '{"dbl":0}'::jsonb, u, 'едет на визаран') $$;

-- what happens on the cell where u stands
create or replace function mg_land(st jsonb, ps uuid[], u uuid, depth int default 0) returns jsonb language plpgsql volatile as $$
declare b jsonb := mg_board(); pos int := mg_i(st, 'pos', u); c jsonb; t text; ow text; rent int; ntr int; cd jsonb; x uuid; amt int; tgt int;
begin
  c := b->pos; t := c->>'t';
  if t in ('p', 'tr') then
    ow := st->'own'->>pos::text;
    if ow is null then return st || jsonb_build_object('phase', 'buy', 'pend', pos); end if;
    if ow = u::text or mg_out(st, ow::uuid) then return st; end if;
    if t = 'tr' then
      ntr := (select count(*) from jsonb_each_text(st->'own') e where e.value = ow and b->(e.key::int)->>'t' = 'tr');
      rent := 25 * (1 << (ntr - 1));
    else
      rent := mg_rent(pos, mg_lv(st, pos), mg_full(st, ow, (c->>'g')::int));
    end if;
    st := mg_log(st, u, 'платит {o} ' || rent || ' за «' || (c->>'n') || '»', ow::uuid);
    return mg_pay(st, u, ow::uuid, rent);
  elsif t = 'tax' then
    st := mg_log(st, u, '«' || (c->>'n') || '»: −' || (c->>'x'));
    return mg_pay(st, u, null, (c->>'x')::int);
  elsif t = 'gojail' then
    return mg_tojail(st, u);
  elsif t = 'card' then
    cd := mg_cards()->(floor(random() * jsonb_array_length(mg_cards())))::int;
    st := mg_log(st, u, cd->>'x');
    st := st || jsonb_build_object('card', cd || jsonb_build_object('u', u, 'n', (st->>'n')::int));
    case cd->>'k'
      when 'cash' then amt := (cd->>'v')::int;
        if amt >= 0 then st := mg_add(st, 'cash', u, amt); else st := mg_pay(st, u, null, -amt); end if;
      when 'each' then
        foreach x in array ps loop if x <> u and not mg_out(st, x) then st := mg_pay(st, x, u, (cd->>'v')::int); end if; end loop;
      when 'payeach' then
        foreach x in array ps loop if x <> u and not mg_out(st, x) and not mg_out(st, u) then st := mg_pay(st, u, x, (cd->>'v')::int); end if; end loop;
      when 'repair' then
        amt := coalesce((select sum(case when mg_lv(st, e.key::int) = 5 then (cd->>'w')::int else mg_lv(st, e.key::int) * (cd->>'v')::int end)
          from jsonb_each_text(coalesce(st->'own', '{}'::jsonb)) e where e.value = u::text), 0);
        st := mg_pay(st, u, null, amt);
      when 'move', 'back' then
        tgt := case when cd->>'k' = 'move' then (cd->>'v')::int else (pos - (cd->>'v')::int + 28) % 28 end;
        if cd->>'k' = 'move' and tgt <= pos then st := mg_add(st, 'cash', u, 200); st := mg_log(st, u, 'проходит старт: +200'); end if;
        st := jsonb_set(st, array['pos', u::text], to_jsonb(tgt));
        if depth < 2 then st := mg_land(st, ps, u, depth + 1); end if;
      when 'jail' then st := mg_tojail(st, u);
      when 'free' then st := mg_add(st, 'free', u, 1);
      else null;
    end case;
  end if;
  return st;
end $$;

create or replace function mg_after(st jsonb, u uuid) returns jsonb language sql immutable as $$
  select case when mg_out(st, u) then st || '{"phase":"next"}'::jsonb
    when st->>'phase' = 'buy' then st
    when coalesce(st->'jail', '{}'::jsonb) ? u::text then st || '{"phase":"act","dbl":0}'::jsonb
    when coalesce((st->>'dbl')::int, 0) > 0 then st || '{"phase":"roll"}'::jsonb
    else st || '{"phase":"act"}'::jsonb end $$;

-- writes the state; passes the turn on «next»; ends the game when one is left (or the time is up)
create or replace function mg_commit(g uuid, st jsonb, cur uuid, touch boolean default true) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; alive uuid[]; nx uuid; w uuid; p uuid; timeup boolean;
begin
  select * into r from world_games where id = g;
  alive := array(select p0 from unnest(r.players) with ordinality t(p0, i) where not mg_out(st, p0) order by i);
  timeup := st->>'end_at' is not null and now() > (st->>'end_at')::timestamptz and st->>'phase' = 'next';
  if coalesce(array_length(alive, 1), 0) <= 1 or timeup then
    w := (select a0 from unnest(alive) a0 order by mg_worth(st, a0) desc limit 1);
    if timeup and array_length(alive, 1) > 1 then st := mg_log(st, w, 'богаче всех к концу времени'); end if;
    st := (st - 'pend' - 'trade') || '{"phase":"over"}'::jsonb;
    update world_games set state = st, status = 'done', result = 'win', winner = w, turn = null, ver = ver + 1, updated_at = now() where id = g;
    foreach p in array r.players loop perform world_xp(p, case when p = w then 40 else 10 end); end loop;
    return;
  end if;
  if st->>'phase' = 'next' then
    nx := gm_next(r.players, cur, alive);
    st := (st - 'pend' - 'trade' - 'tn') || '{"phase":"roll","dbl":0}'::jsonb;
    update world_games set state = st, turn = nx, ver = ver + 1, updated_at = now() where id = g;
  else
    update world_games set state = st, ver = ver + 1, updated_at = case when touch then now() else updated_at end where id = g;
  end if;
end $$;
revoke all on function mg_commit(uuid, jsonb, uuid, boolean) from public, anon, authenticated;

create or replace function mg_start(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; ps uuid[]; st jsonb := '{}'::jsonb; p uuid; mins int;
begin
  select * into r from world_games where id = g;
  ps := array(select x from unnest(r.players) x order by random());
  st := jsonb_build_object('phase', 'roll', 'pos', '{}'::jsonb, 'cash', '{}'::jsonb, 'jail', '{}'::jsonb, 'free', '{}'::jsonb, 'afk', '{}'::jsonb,
    'own', '{}'::jsonb, 'lvl', '{}'::jsonb, 'out', '[]'::jsonb, 'dbl', 0, 'n', 0, 'log', '[]'::jsonb);
  foreach p in array ps loop st := jsonb_set(jsonb_set(st, array['pos', p::text], '0'::jsonb), array['cash', p::text], '1500'::jsonb); end loop;
  mins := coalesce((r.opts->>'mins')::int, 0);
  if mins in (30, 45, 60, 90) then st := st || jsonb_build_object('end_at', now() + make_interval(mins => mins)); end if;
  st := mg_log(st, ps[1], 'ходит первым. У всех по 1500');
  update world_games set players = ps, state = st, turn = ps[1], ver = ver + 1, updated_at = now() where id = g;
end $$;
revoke all on function mg_start(uuid) from public, anon, authenticated;

-- one action of the player whose turn it is (or 'auto' from the timeout)
create or replace function mg_do(g uuid, u uuid, a text, c int default null) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; st jsonb; ps uuid[]; b jsonb := mg_board(); d1 int; d2 int; pos int; tries int; mv boolean := false; lv int; grp int; price int; cell jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'magnat' or r.status <> 'active' then raise exception 'not now'; end if;
  if r.turn is distinct from u then raise exception 'not your turn'; end if;
  st := r.state; ps := r.players;
  if a = 'auto' then
    st := mg_add(st, 'afk', u, 1);
    if mg_i(st, 'afk', u) >= 3 then
      st := mg_quit(st, u, 'три хода без ответа — выбывает') || '{"phase":"next"}'::jsonb;
      perform mg_commit(g, st, u); return;
    end if;
    a := case st->>'phase' when 'roll' then 'roll' when 'buy' then 'skip' else 'end' end;
  else
    st := jsonb_set(st, array['afk', u::text], '0'::jsonb);
  end if;

  if a = 'roll' then
    if st->>'phase' <> 'roll' then raise exception 'not now'; end if;
    d1 := 1 + floor(random() * 6)::int; d2 := 1 + floor(random() * 6)::int;
    st := st || jsonb_build_object('dice', jsonb_build_array(d1, d2), 'rolls', coalesce((st->>'rolls')::int, 0) + 1);
    if coalesce(st->'jail', '{}'::jsonb) ? u::text then
      if d1 = d2 then
        st := jsonb_set(st, '{jail}', (st->'jail') - u::text) || '{"dbl":0}'::jsonb; mv := true;
        st := mg_log(st, u, 'выбрасывает дубль ' || d1 || '+' || d2 || ' и уезжает с визарана');
      else
        tries := mg_i(st, 'jail', u) + 1;
        if tries >= 3 then
          st := jsonb_set(st, '{jail}', (st->'jail') - u::text) || '{"dbl":0}'::jsonb;
          st := mg_log(st, u, 'выбрасывает ' || d1 || '+' || d2 || ', платит 50 и уезжает с визарана');
          st := mg_pay(st, u, null, 50); mv := not mg_out(st, u);
        else
          st := jsonb_set(st, array['jail', u::text], to_jsonb(tries));
          st := mg_log(st, u, 'выбрасывает ' || d1 || '+' || d2 || ' и остаётся на визаране');
        end if;
      end if;
    else
      mv := true;
      if d1 = d2 then
        st := st || jsonb_build_object('dbl', coalesce((st->>'dbl')::int, 0) + 1);
        if (st->>'dbl')::int >= 3 then st := mg_log(st, u, 'выбрасывает третий дубль подряд'); st := mg_tojail(st, u); mv := false; end if;
      else st := st || '{"dbl":0}'::jsonb; end if;
    end if;
    if mv then
      pos := mg_i(st, 'pos', u) + d1 + d2;
      if pos >= 28 then pos := pos - 28; st := mg_add(st, 'cash', u, 200); end if;
      st := jsonb_set(st, array['pos', u::text], to_jsonb(pos));
      st := mg_log(st, u, 'бросает ' || d1 || '+' || d2 || ' → «' || (b->pos->>'n') || '»' || case when mg_i(r.state, 'pos', u) + d1 + d2 >= 28 then ' · старт +200' else '' end);
      st := mg_land(st, ps, u, 0);
    end if;
    st := mg_after(st, u);
    if not mv and not mg_out(st, u) then st := st || '{"phase":"act"}'::jsonb; end if;

  elsif a in ('buy', 'skip') then
    if st->>'phase' <> 'buy' then raise exception 'not now'; end if;
    pos := (st->>'pend')::int; price := (b->pos->>'p')::int;
    if a = 'buy' then
      if mg_i(st, 'cash', u) < price then raise exception 'no money'; end if;
      st := jsonb_set(mg_add(st, 'cash', u, -price), array['own', pos::text], to_jsonb(u::text));
      st := mg_log(st, u, 'покупает «' || (b->pos->>'n') || '» за ' || price);
    else
      st := mg_log(st, u, 'не берёт «' || (b->pos->>'n') || '»');
    end if;
    st := mg_after((st - 'pend') || '{"phase":"roll"}'::jsonb, u);

  elsif a = 'end' then
    if st->>'phase' <> 'act' then raise exception 'not now'; end if;
    st := st || '{"phase":"next"}'::jsonb;

  elsif a in ('build', 'sell') then
    if st->>'phase' not in ('roll', 'act') then raise exception 'not now'; end if;
    if c is null or c < 0 or c > 27 or coalesce(st->'own'->>c::text, '') <> u::text then raise exception 'not yours'; end if;
    cell := b->c; lv := mg_lv(st, c); grp := (cell->>'g')::int;
    if a = 'build' then
      if cell->>'t' <> 'p' then raise exception 'cannot build'; end if;
      if not mg_full(st, u::text, grp) then raise exception 'need group'; end if;
      if lv >= 5 then raise exception 'max'; end if;
      if lv > mg_grp_lv(st, grp, false) then raise exception 'even'; end if;
      if mg_i(st, 'cash', u) < (cell->>'h')::int then raise exception 'no money'; end if;
      st := jsonb_set(mg_add(st, 'cash', u, -(cell->>'h')::int), array['lvl', c::text], to_jsonb(lv + 1));
      st := mg_log(st, u, case when lv = 4 then 'строит виллу на «' else 'строит домик на «' end || (cell->>'n') || '»');
    elsif lv > 0 then
      if lv < mg_grp_lv(st, grp, true) then raise exception 'even'; end if;
      st := jsonb_set(mg_add(st, 'cash', u, (cell->>'h')::int / 2), array['lvl', c::text], to_jsonb(lv - 1));
      st := mg_log(st, u, 'продаёт домик на «' || (cell->>'n') || '» за ' || (cell->>'h')::int / 2);
    else
      if grp is not null and mg_grp_lv(st, grp, true) > 0 then raise exception 'houses first'; end if;
      st := jsonb_set(mg_add(st, 'cash', u, (cell->>'p')::int / 2), '{own}', (st->'own') - c::text);
      st := mg_log(st, u, 'продаёт банку «' || (cell->>'n') || '» за ' || (cell->>'p')::int / 2);
    end if;

  elsif a in ('jailpay', 'jailcard') then
    if st->>'phase' <> 'roll' or not coalesce(st->'jail', '{}'::jsonb) ? u::text then raise exception 'not now'; end if;
    if a = 'jailpay' then
      if mg_i(st, 'cash', u) < 50 then raise exception 'no money'; end if;
      st := mg_log(mg_add(st, 'cash', u, -50), u, 'платит 50 и уезжает с визарана');
    else
      if mg_i(st, 'free', u) < 1 then raise exception 'no card'; end if;
      st := mg_log(mg_add(st, 'free', u, -1), u, 'продлевает визу и уезжает с визарана');
    end if;
    st := jsonb_set(st, '{jail}', (st->'jail') - u::text);
  else
    raise exception 'bad action';
  end if;
  perform mg_commit(g, st, u);
end $$;
revoke all on function mg_do(uuid, uuid, text, int) from public, anon, authenticated;

create or replace function mg_play(g uuid, a text, c int default null) returns void language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null or a = 'auto' then raise exception 'bad action'; end if;
  perform mg_do(g, auth.uid(), a, c);
end $$;

-- a deal on my turn: give = {"m": money, "c": [cells]}, get — the same from the other one; plots only without houses
create or replace function mg_trade(g uuid, to_ uuid, give jsonb, get jsonb) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; st jsonb; me_ uuid := auth.uid(); x int; gm int := coalesce((give->>'m')::int, 0); tm int := coalesce((get->>'m')::int, 0);
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'magnat' or r.status <> 'active' or r.turn is distinct from me_ then raise exception 'not your turn'; end if;
  st := r.state;
  if st->>'phase' not in ('roll', 'act') then raise exception 'not now'; end if;
  if st ? 'trade' then raise exception 'trade pending'; end if;
  if coalesce((st->>'tn')::int, 0) >= 3 then raise exception 'too many'; end if;
  if to_ is null or to_ = me_ or not to_ = any(r.players) or mg_out(st, to_) then raise exception 'bad person'; end if;
  if gm < 0 or tm < 0 or gm > mg_i(st, 'cash', me_) or tm > mg_i(st, 'cash', to_) then raise exception 'bad money'; end if;
  if jsonb_typeof(coalesce(give->'c', '[]'::jsonb)) <> 'array' or jsonb_typeof(coalesce(get->'c', '[]'::jsonb)) <> 'array' then raise exception 'bad deal'; end if;
  for x in select v::int from jsonb_array_elements_text(coalesce(give->'c', '[]'::jsonb)) v loop
    if coalesce(st->'own'->>x::text, '') <> me_::text then raise exception 'not yours'; end if;
    if (mg_board()->x->>'g') is not null and mg_grp_lv(st, (mg_board()->x->>'g')::int, true) > 0 then raise exception 'houses first'; end if;
  end loop;
  for x in select v::int from jsonb_array_elements_text(coalesce(get->'c', '[]'::jsonb)) v loop
    if coalesce(st->'own'->>x::text, '') <> to_::text then raise exception 'not theirs'; end if;
    if (mg_board()->x->>'g') is not null and mg_grp_lv(st, (mg_board()->x->>'g')::int, true) > 0 then raise exception 'houses first'; end if;
  end loop;
  if gm = 0 and tm = 0 and jsonb_array_length(coalesce(give->'c', '[]'::jsonb)) = 0 and jsonb_array_length(coalesce(get->'c', '[]'::jsonb)) = 0 then raise exception 'empty deal'; end if;
  st := st || jsonb_build_object('trade', jsonb_build_object('from', me_, 'to', to_, 'give', jsonb_build_object('m', gm, 'c', coalesce(give->'c', '[]'::jsonb)), 'get', jsonb_build_object('m', tm, 'c', coalesce(get->'c', '[]'::jsonb))),
    'tn', coalesce((st->>'tn')::int, 0) + 1);
  st := mg_log(st, me_, 'предлагает сделку {o}', to_);
  perform mg_commit(g, st, me_, false);
end $$;

create or replace function mg_trade_answer(g uuid, ok boolean) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; st jsonb; me_ uuid := auth.uid(); t jsonb; fr uuid; x int; gm int; tm int; valid boolean := true;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'magnat' or r.status <> 'active' then raise exception 'not now'; end if;
  st := r.state; t := st->'trade';
  if t is null then raise exception 'no trade'; end if;
  fr := (t->>'from')::uuid;
  if me_ = fr and not ok then
    st := mg_log(st - 'trade', me_, 'отменяет сделку'); perform mg_commit(g, st, r.turn, false); return;
  end if;
  if me_::text <> t->>'to' then raise exception 'not your trade'; end if;
  if ok then
    gm := (t->'give'->>'m')::int; tm := (t->'get'->>'m')::int;
    if mg_i(st, 'cash', fr) < gm or mg_i(st, 'cash', me_) < tm then valid := false; end if;
    for x in select v::int from jsonb_array_elements_text(t->'give'->'c') v loop if coalesce(st->'own'->>x::text, '') <> fr::text then valid := false; end if; end loop;
    for x in select v::int from jsonb_array_elements_text(t->'get'->'c') v loop if coalesce(st->'own'->>x::text, '') <> me_::text then valid := false; end if; end loop;
    if not valid then
      st := mg_log(st - 'trade', me_, 'сделка с {o} сорвалась — что-то уже не так', fr);
    else
      st := mg_add(mg_add(st, 'cash', fr, tm - gm), 'cash', me_, gm - tm);
      for x in select v::int from jsonb_array_elements_text(t->'give'->'c') v loop st := jsonb_set(st, array['own', x::text], to_jsonb(me_::text)); end loop;
      for x in select v::int from jsonb_array_elements_text(t->'get'->'c') v loop st := jsonb_set(st, array['own', x::text], to_jsonb(fr::text)); end loop;
      st := mg_log(st - 'trade', me_, 'соглашается на сделку с {o}', fr);
    end if;
  else
    st := mg_log(st - 'trade', me_, 'отказывается от сделки с {o}', fr);
  end if;
  perform mg_commit(g, st, r.turn, false);
end $$;

revoke all on function mg_play(uuid, text, int) from public, anon;
revoke all on function mg_trade(uuid, uuid, jsonb, jsonb) from public, anon;
revoke all on function mg_trade_answer(uuid, boolean) from public, anon;
grant execute on function mg_play(uuid, text, int) to authenticated;
grant execute on function mg_trade(uuid, uuid, jsonb, jsonb) to authenticated;
grant execute on function mg_trade_answer(uuid, boolean) to authenticated;

/* ---------- lobby: magnat is a table for 2–6 like «Дурак» ---------- */
create or replace function game_create(k text, opps uuid[], o jsonb default '{}'::jsonb)
returns uuid language plpgsql security definer set search_path = public as $$
declare id_ uuid; me_ uuid := auth.uid(); ps uuid[]; lb jsonb; stack int; mins int; u uuid;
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
  insert into world_games (kind, a, b, players, lobby, opts)
  values (k, me_, case when array_length(ps, 1) = 1 then ps[1] end, array[me_] || ps, lb,
    case when k = 'poker' then jsonb_build_object('stack', stack) when k = 'magnat' then jsonb_build_object('mins', mins) else '{}'::jsonb end)
  returning id into id_;
  return id_;
end $$;

create or replace function gm_begin(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; ps uuid[]; keep uuid[];
begin
  select * into r from world_games where id = g;
  ps := array(select p from unnest(r.players) with ordinality t(p, i) where r.lobby->>p::text = 'in' order by i);
  if coalesce(array_length(ps, 1), 0) < 2 then
    update world_games set status = 'declined', turn = null, updated_at = now() where id = g; return;
  end if;
  keep := case when r.kind = 'poker' then array(select p from unnest(r.players) with ordinality t(p, i) where coalesce(r.lobby->>p::text, '') in ('in', 'invited') order by i) else ps end;
  update world_games set players = keep, status = 'active', b = case when array_length(keep, 1) = 2 then keep[2] else null end, updated_at = now() where id = g;
  if r.kind = 'durak' then perform durak_deal(g); elsif r.kind = 'magnat' then perform mg_start(g); else perform pk_start(g); end if;
end $$;
revoke all on function gm_begin(uuid) from public, anon, authenticated;

create or replace function game_start(g uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games;
begin
  select * into r from world_games where id = g for update;
  if not found or r.a <> auth.uid() or r.status <> 'invite' or r.kind not in ('durak', 'poker', 'magnat') then raise exception 'not your game'; end if;
  if (select count(*) from jsonb_each_text(r.lobby) where value = 'in') < 2 then raise exception 'need two'; end if;
  perform gm_begin(g);
end $$;

create or replace function game_add(g uuid, opps uuid[]) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; u uuid; lb jsonb; ps uuid[];
begin
  select * into r from world_games where id = g for update;
  if not found or r.a <> auth.uid() or r.kind not in ('durak', 'poker', 'magnat') or not (r.status = 'invite' or (r.status = 'active' and r.kind = 'poker')) then raise exception 'not your game'; end if;
  lb := r.lobby; ps := r.players;
  foreach u in array coalesce(opps, '{}') loop
    if u is null or (u = any(ps) and coalesce(lb->>u::text, '') <> 'declined') or not exists (select 1 from profiles where id = u and tg_id is not null) then continue; end if;
    if not u = any(ps) then ps := ps || u; end if;
    lb := lb || jsonb_build_object(u::text, 'invited');
  end loop;
  if array_length(ps, 1) > (case when r.kind = 'magnat' then 6 else 8 end) then raise exception 'too many players'; end if;
  update world_games set players = ps, lobby = lb, ver = ver + 1 where id = g;
end $$;

create or replace function game_resign(g uuid)
returns void language plpgsql security definer set search_path = public as $$
declare r world_games; w uuid; me_ uuid := auth.uid(); p uuid; st jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or not (me_ = r.a or me_ = r.b or me_ = any(r.players)) or r.status not in ('active', 'invite') then raise exception 'not your game'; end if;
  if r.status = 'invite' then
    if r.kind in ('chess', 'checkers', 'sea') or me_ = r.a then update world_games set status = 'declined', updated_at = now() where id = g; return; end if;
    update world_games set lobby = lobby || jsonb_build_object(me_::text, 'declined'), ver = ver + 1, updated_at = now() where id = g;
    if not exists (select 1 from jsonb_each_text((select lobby from world_games where id = g)) where value = 'invited') then perform gm_begin(g); end if;
    return;
  end if;
  if r.kind in ('chess', 'checkers', 'sea') then
    w := case when me_ = r.a then r.b else r.a end;
    update world_games set status = 'done', result = 'resign', winner = w, turn = null, ver = ver + 1, updated_at = now(),
      state = case when r.kind = 'sea' then state || jsonb_build_object('fleets', sea_fleets(g)) else state end where id = g;
    perform world_xp(w, 30); perform world_xp(me_, 5); return;
  end if;
  if r.kind = 'magnat' then
    st := mg_quit(r.state, me_, 'сдаётся — участки уходят банку');
    if r.turn = me_ then st := st || '{"phase":"next"}'::jsonb; end if;
    perform mg_commit(g, st, coalesce(r.turn, me_), r.turn = me_);
    return;
  end if;
  if r.kind = 'durak' then
    update world_games set status = 'done', result = 'resign', state = state || jsonb_build_object('loser', me_),
      winner = (select q from unnest(r.players) q where q <> me_ limit 1), turn = null, ver = ver + 1, updated_at = now() where id = g;
    foreach p in array r.players loop perform world_xp(p, case when p = me_ then 5 else 20 end); end loop;
    return;
  end if;
  if coalesce(r.lobby->>me_::text, 'in') = 'invited' then perform game_answer(g, false); return; end if;
  perform pk_leave(g, me_, 'ушёл из-за стола');
end $$;

create or replace function game_timeout(g uuid)
returns boolean language plpgsql security definer set search_path = public as $$
declare r world_games; w uuid; st jsonb; t uuid; p uuid; rd jsonb;
begin
  select * into r from world_games where id = g for update;
  if not found or not (auth.uid() = r.a or auth.uid() = r.b or auth.uid() = any(r.players)) or r.status <> 'active' then return false; end if;
  if r.kind = 'poker' and r.state->>'street' = 'result' then
    if r.updated_at > now() - interval '4 seconds' then return false; end if;
    perform pk_deal(g); return true;
  end if;
  -- «Дачный магнат»: a minute of silence — the server makes the move for him (three times — he is out)
  if r.kind = 'magnat' then
    if r.turn is null or r.updated_at > now() - interval '1 minute' then return false; end if;
    perform mg_do(g, r.turn, 'auto'); return true;
  end if;
  if r.kind = 'sea' and r.state->>'phase' = 'place' then
    if r.updated_at > now() - interval '3 minutes' then return false; end if;
    rd := coalesce(r.state->'ready', '{}'::jsonb);
    if (rd ? r.a::text) = (rd ? r.b::text) then
      update world_games set status = 'declined', turn = null, ver = ver + 1, updated_at = now() where id = g; return true;
    end if;
    w := case when rd ? r.a::text then r.a else r.b end;
    update world_games set status = 'done', result = 'timeout', winner = w, turn = null, ver = ver + 1, updated_at = now(),
      state = state || jsonb_build_object('fleets', sea_fleets(g)) where id = g;
    perform world_xp(w, 30); perform world_xp(case when w = r.a then r.b else r.a end, 5);
    return true;
  end if;
  if r.turn is null or r.updated_at > now() - interval '1 minute' then return false; end if;
  t := r.turn; st := r.state;
  if r.kind in ('chess', 'checkers', 'sea') then
    w := case when t = r.a then r.b else r.a end;
    update world_games set status = 'done', result = 'timeout', winner = w, turn = null, ver = ver + 1, updated_at = now(),
      state = case when r.kind = 'sea' then state || jsonb_build_object('fleets', sea_fleets(g)) else state end where id = g;
    perform world_xp(w, 30); perform world_xp(case when w = r.a then r.b else r.a end, 5);
  elsif r.kind = 'durak' then
    if t = (st->>'def')::uuid or jsonb_array_length(st->'table') = 0 then
      update world_games set status = 'done', result = 'timeout', state = state || jsonb_build_object('loser', t),
        winner = (select q from unnest(r.players) q where q <> t limit 1), turn = null, ver = ver + 1, updated_at = now() where id = g;
      foreach p in array r.players loop perform world_xp(p, case when p = t then 5 else 20 end); end loop;
    else
      update world_games set state = state || jsonb_build_object('passed', coalesce(state->'passed', '[]'::jsonb) || to_jsonb(t::text)) where id = g;
      perform dk_settle(g);
    end if;
  else
    perform pk_leave(g, t, 'не походил за минуту — выбыл');
  end if;
  return true;
end $$;

-- the shared board of online games: who played how much and how often won (durak: not being the fool is a win)
create or replace function games_rating() returns table(user_id uuid, kind text, played int, wins int)
language sql stable security definer set search_path = public as $$
  select p, g.kind, count(*)::int,
    count(*) filter (where case when g.kind = 'durak' then g.state->>'loser' is not null and g.state->>'loser' <> p::text else g.winner = p end)::int
  from world_games g, unnest(case when coalesce(array_length(g.players, 1), 0) > 0 then g.players else array[g.a, g.b] end) p
  where g.status = 'done' and g.kind in ('chess', 'checkers', 'durak', 'poker', 'sea', 'magnat') and p is not null
  group by p, g.kind
$$;
revoke all on function games_rating() from public, anon;
grant execute on function games_rating() to authenticated;

-- 30.12 Дача-соцсеть, ивенты: вид афиши, точка на планете, онлайн, места, «кто что берёт», города дачников.
-- Сам ивент живёт в cevents (его видит и прежняя Дача, и бот), здесь только то, чего там нет.
create table if not exists so_ev (event_id uuid primary key references cevents(id) on delete cascade, look jsonb not null default '{}', online jsonb, la double precision, ln double precision,
  city text, tz text, cap int check (cap between 2 and 1000), min_ int check (min_ between 2 and 1000), need jsonb not null default '[]', updated_at timestamptz not null default now());
create table if not exists so_ev_take (event_id uuid not null references cevents(id) on delete cascade, day date not null, i int not null check (i between 0 and 11), user_id uuid not null references profiles(id) on delete cascade, primary key (event_id, day, i));
create table if not exists so_city (user_id uuid primary key references profiles(id) on delete cascade, city text not null check (length(city) between 2 and 60), cc text, la double precision not null, ln double precision not null, updated_at timestamptz not null default now());
do $$ declare t text; begin foreach t in array array['so_ev','so_ev_take','so_city'] loop execute format('alter table %I enable row level security', t); execute format('revoke all on %I from anon, authenticated', t); end loop; end $$;

-- число из jsonb или null, без ошибок на мусоре
create or replace function so_num(x jsonb, a numeric, b numeric) returns numeric language sql immutable set search_path to 'public' as $$ select case when jsonb_typeof(x) = 'number' and (x #>> '{}')::numeric between a and b then (x #>> '{}')::numeric end $$;

create or replace function so_ev_extra(p_id uuid, p jsonb) returns void language plpgsql security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); L jsonb := coalesce(p -> 'look', '{}'); o jsonb := p -> 'online'; k jsonb := '{}'; oo jsonb; nd jsonb; st jsonb; la_ float8; ln_ float8; c int; m int; url text := btrim(coalesce(o ->> 'url', ''));
begin
  if L ->> 'c' ~ '^[a-z]{2,12}$' then k := k || jsonb_build_object('c', L ->> 'c'); end if;
  if L ->> 'p' ~ '^[a-z]{2,12}$' then k := k || jsonb_build_object('p', L ->> 'p'); end if;
  if L ->> 's' ~ '^[a-z0-9]{2,14}$' then k := k || jsonb_build_object('s', L ->> 's'); end if;
  if L ->> 'f' ~ '^[a-z]{2,12}$' then k := k || jsonb_build_object('f', L ->> 'f'); end if;
  if L ->> 'img' like 'https://uiaxlwlllrbulirhtdlo.supabase.co/storage/v1/object/public/posts/' || me_ || '/%' and length(L ->> 'img') < 300 and L ->> 'img' !~ '[\s"''<>()]' then k := k || jsonb_build_object('img', L ->> 'img');
  elsif L ->> 'img' is not null and L ->> 'img' = (select look ->> 'img' from so_ev where event_id = p_id) then k := k || jsonb_build_object('img', L ->> 'img'); end if;
  -- картинки на афише: до 6, наклейка из набора или своя картинка из своей папки (либо та, что уже стояла на этой афише)
  select jsonb_agg(z.q order by z.n) into st from (select w.n, case when own then jsonb_build_object('u', v ->> 'u') else jsonb_build_object('k', v ->> 'k') end
      || jsonb_build_object('x', round(coalesce(so_num(v -> 'x', -10, 110), 50), 1), 'y', round(coalesce(so_num(v -> 'y', -10, 110), 45), 1), 'z', round(coalesce(so_num(v -> 'z', 12, 130), 60), 1), 'r', round(coalesce(so_num(v -> 'r', -180, 180), 0), 1)) q
    from jsonb_array_elements(case when jsonb_typeof(L -> 'st') = 'array' then L -> 'st' else '[]' end) with ordinality w(v, n),
      lateral (select coalesce(length(v ->> 'u') < 300 and v ->> 'u' !~ '[\s"''<>()]' and (v ->> 'u' like 'https://uiaxlwlllrbulirhtdlo.supabase.co/storage/v1/object/public/posts/' || me_ || '/%'
        or exists (select 1 from so_ev e, jsonb_array_elements(coalesce(e.look -> 'st', '[]')) h where e.event_id = p_id and h ->> 'u' = v ->> 'u')), false) own) t
    where n <= 6 and jsonb_typeof(v) = 'object' and (own or coalesce(v ->> 'k' ~ '^[a-z0-9]{2,14}$', false))) z;
  if st is not null then k := k || jsonb_build_object('st', st); end if;
  if jsonb_typeof(o) = 'object' and o ->> 'k' in ('world', 'table', 'link') then
    if url <> '' and (length(url) > 500 or url !~* '^https?://[^\s"''<>]+$') then raise exception 'check: ссылка на онлайн-встречу выглядит неправильно'; end if;
    oo := jsonb_strip_nulls(jsonb_build_object('k', o ->> 'k', 'm', case when o ->> 'm' ~ '^[a-z0-9-]{2,40}$' then o ->> 'm' end, 'url', case when o ->> 'k' = 'link' then nullif(url, '') end));
  end if;
  if oo is null then la_ := so_num(p -> 'la', -85, 85); ln_ := so_num(p -> 'ln', -180, 180); if la_ is null or ln_ is null then la_ := null; ln_ := null; end if; end if;
  select coalesce(jsonb_agg(left(regexp_replace(btrim(v), '[<>]', '', 'g'), 40)), '[]') into nd from (select v from jsonb_array_elements_text(case when jsonb_typeof(p -> 'need') = 'array' then p -> 'need' else '[]' end) v where btrim(v) <> '' limit 12) q;
  c := so_num(p -> 'cap', 2, 1000)::int; m := so_num(p -> 'min', 2, 1000)::int; if m > c then m := c; end if;
  -- список вещей поменялся: отметки «беру» остаются только у тех же вещей на тех же местах
  delete from so_ev_take t using so_ev e where e.event_id = p_id and t.event_id = p_id and (e.need ->> t.i) is distinct from (nd ->> t.i);
  insert into so_ev as e (event_id, look, online, la, ln, city, tz, cap, min_, need) values (p_id, k, oo, la_, ln_, nullif(left(btrim(coalesce(p ->> 'city', '')), 60), ''),
    (select name from pg_timezone_names where name = p ->> 'tz' limit 1), c, m, nd)
  on conflict (event_id) do update set look = excluded.look, online = excluded.online, la = excluded.la, ln = excluded.ln, city = excluded.city, tz = excluded.tz, cap = excluded.cap, min_ = excluded.min_, need = excluded.need, updated_at = now();
end $$;

-- создать (p_id пустой) или изменить ивент вместе с афишей, одним действием. Проверка, лимиты и согласование прежние: create_cevent и edit_cevent
create or replace function so_ev_put(p_id uuid, p jsonb) returns uuid language plpgsql security definer set search_path to 'public' as $$
declare i uuid := p_id; d0 date := (select day from cevents where id = p_id); dl int; pl uuid := case when p ->> 'place_id' ~ '^[0-9a-f-]{36}$' then (select id from places where id = (p ->> 'place_id')::uuid) end;
begin if not so_on() then raise exception 'closed'; end if; if length(p::text) > 12000 then raise exception 'check: слишком много текста'; end if;
  if i is null then i := create_cevent(p ->> 'title', p ->> 'emoji', p ->> 'text', (p ->> 'day')::date, (p ->> 'time')::time, coalesce((p ->> 'weekly')::boolean, false), pl, left(p ->> 'place', 80), coalesce((p ->> 'price')::int, 0), coalesce(p -> 'links', '[]'), coalesce(p ->> 'kind', 'event'));
  else perform edit_cevent(i, p ->> 'title', p ->> 'emoji', p ->> 'text', (p ->> 'day')::date, (p ->> 'time')::time, coalesce((p ->> 'weekly')::boolean, false), pl, left(p ->> 'place', 80), coalesce((p ->> 'price')::int, 0), coalesce(p -> 'links', '[]'), coalesce(p ->> 'kind', 'event')); end if;
  -- перенесли день: «беру» едет вместе с записями
  if d0 is not null then dl := (select day from cevents where id = i) - d0; if dl <> 0 then if (select c.weekly from cevents c where c.id = so_ev_put.p_id) then delete from so_ev_take t where t.event_id = p_id; else update so_ev_take t set day = t.day + dl where t.event_id = p_id; end if; end if; end if;
  perform so_ev_extra(i, p); return i; end $$;

-- всё для планеты и афиш: виды ивентов, кто что берёт, города
create or replace function so_world() returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if;
  return jsonb_build_object(
    'ev', (select coalesce(jsonb_object_agg(e.event_id, jsonb_strip_nulls(jsonb_build_object('look', e.look, 'online', e.online, 'la', e.la, 'ln', e.ln, 'city', e.city, 'tz', e.tz, 'cap', e.cap, 'min', e.min_, 'need', e.need))), '{}') from so_ev e join cevents c on c.id = e.event_id where (c.status = 'approved' and (c.weekly or c.day >= bkk_today() - 40)) or (c.created_by = auth.uid() or coalesce(can_grant_premium(), false)) and c.status <> 'removed'),
    'take', (select coalesce(jsonb_agg(jsonb_build_object('e', event_id, 'd', day, 'i', i, 'u', user_id)), '[]') from so_ev_take where day >= bkk_today() - 1),
    'city', (select coalesce(jsonb_agg(jsonb_build_object('u', c.user_id, 'n', c.city, 'cc', c.cc, 'la', c.la, 'ln', c.ln)), '[]') from so_city c join profiles p on p.id = c.user_id where not coalesce(p.locked, false))); end $$;

-- «беру»: одну вещь берёт один; отдать может только сам или организатор
create or replace function so_take(p_id uuid, p_day date, p_i int, p_on boolean) returns jsonb language plpgsql security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if;
  if not exists (select 1 from so_ev e join cevents c on c.id = e.event_id where e.event_id = p_id and c.status = 'approved' and p_day >= bkk_today() and (c.day = p_day or c.weekly and p_day >= c.day and (p_day - c.day) % 7 = 0) and p_i >= 0 and p_i < jsonb_array_length(e.need)) then raise exception 'gone'; end if;
  if p_on then
    if not exists (select 1 from csignups where event_id = p_id and day = p_day and user_id = auth.uid()) then raise exception 'check: сначала нажми «Я буду»'; end if;
    insert into so_ev_take (event_id, day, i, user_id) values (p_id, p_day, p_i, auth.uid()) on conflict do nothing;
  else delete from so_ev_take where event_id = p_id and day = p_day and i = p_i and (user_id = auth.uid() or exists (select 1 from cevents where id = p_id and created_by = auth.uid())); end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('e', event_id, 'd', day, 'i', i, 'u', user_id)), '[]') from so_ev_take where event_id = p_id and day = p_day); end $$;

-- город выбирает сам человек; точка всегда грубая, до 10 километров
create or replace function so_city_set(p_city text, p_cc text, p_la double precision, p_ln double precision) returns void language plpgsql security definer set search_path to 'public' as $$
begin if not so_on() then raise exception 'closed'; end if;
  if p_city is null then delete from so_city where user_id = auth.uid(); return; end if;
  if p_la is null or p_ln is null or p_la not between -85 and 85 or p_ln not between -180 and 180 then raise exception 'bad place'; end if;
  insert into so_city (user_id, city, cc, la, ln) values (auth.uid(), left(regexp_replace(btrim(p_city), '[<>]', '', 'g'), 60), case when p_cc ~ '^[A-Z]{2}$' then p_cc end, round(p_la::numeric, 1), round(p_ln::numeric, 1))
  on conflict (user_id) do update set city = excluded.city, cc = excluded.cc, la = excluded.la, ln = excluded.ln, updated_at = now(); end $$;

-- места кончились: записаться нельзя ни в приложении, ни в боте. Ушёл сам — освобождает и то, что обещал взять
create or replace function so_ev_cap() returns trigger language plpgsql security definer set search_path to 'public' as $$
declare c int;
begin
  if tg_op = 'DELETE' then delete from so_ev_take where event_id = old.event_id and day = old.day and user_id = old.user_id; return old; end if;
  select cap into c from so_ev where event_id = new.event_id and cap is not null for update;
  if found and not exists (select 1 from csignups where event_id = new.event_id and day = new.day and user_id = new.user_id) and (select count(*) from csignups where event_id = new.event_id and day = new.day) >= c then raise exception 'Мест больше нет'; end if;
  return new; end $$;
drop trigger if exists so_ev_cap on csignups; create trigger so_ev_cap before insert on csignups for each row execute function so_ev_cap();
drop trigger if exists so_ev_off on csignups; create trigger so_ev_off after delete on csignups for each row execute function so_ev_cap();

do $$ declare f record; begin for f in select p.oid::regprocedure s, p.proname from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname in ('so_num', 'so_ev_extra', 'so_ev_put', 'so_world', 'so_take', 'so_city_set', 'so_ev_cap') loop
  execute format('revoke all on function %s from public, anon, authenticated', f.s); if f.proname in ('so_ev_put', 'so_world', 'so_take', 'so_city_set') then execute format('grant execute on function %s to authenticated', f.s); end if; end loop; end $$;

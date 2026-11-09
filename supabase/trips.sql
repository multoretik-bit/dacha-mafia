-- 09.11.2026: поездки: ивент дачников с типом trip закрепляется наверху главной.
-- «Еду» — обычная запись в csignups (опыт и проверка долга как у всех ивентов), а «не еду» и способ добраться — в ctrip.
alter table cevents add column if not exists kind text not null default 'event';
alter table cevents drop constraint if exists cevents_kind_check;
alter table cevents add constraint cevents_kind_check check (kind in ('event', 'trip'));

create table if not exists ctrip (
  event_id uuid not null references cevents(id) on delete cascade,
  day date not null,
  user_id uuid not null references profiles(id) on delete cascade,
  going boolean not null default true,
  how text check (how in ('bike', 'car', 'need', 'self')),
  updated_at timestamptz not null default now(),
  primary key (event_id, day, user_id)
);
alter table ctrip enable row level security;
drop policy if exists "ctrip visible" on ctrip;
create policy "ctrip visible" on ctrip for select using (true);
revoke all on ctrip from anon;
revoke insert, update, delete on ctrip from authenticated;
grant select on ctrip to authenticated;
do $$ begin alter publication supabase_realtime add table ctrip; exception when duplicate_object then null; end $$;

create or replace function trip_answer(event_ uuid, day_ date, going_ boolean, how_ text default null)
returns void language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); r cevents;
begin
  if me_ is null then raise exception 'login'; end if;
  select * into r from cevents where id = event_;
  if not found or r.status <> 'approved' or r.kind <> 'trip' then raise exception 'Поездка не найдена'; end if;
  if day_ <> r.day or day_ < bkk_today() then raise exception 'Эта поездка уже прошла'; end if;
  if how_ is not null and how_ not in ('bike', 'car', 'need', 'self') then raise exception 'Не понял, как едешь'; end if;
  if going_ then
    insert into csignups (event_id, day, user_id) values (event_, day_, me_) on conflict do nothing;
  else
    delete from csignups where event_id = event_ and day = day_ and user_id = me_;
  end if;
  insert into ctrip (event_id, day, user_id, going, how) values (event_, day_, me_, going_, case when going_ then how_ end)
    on conflict (event_id, day, user_id) do update set going = excluded.going, how = excluded.how, updated_at = now();
end $$;
revoke all on function trip_answer(uuid, date, boolean, text) from public, anon;
grant execute on function trip_answer(uuid, date, boolean, text) to authenticated;

drop function if exists create_cevent(text, text, text, date, time, boolean, uuid, text, int, jsonb);
create function create_cevent(title text, emoji text, description text, day date, start_time time, weekly boolean, place_id uuid, place text, price int, links jsonb default '[]'::jsonb, kind text default 'event')
returns uuid language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); rid uuid; t text := trim(coalesce(title, '')); d text := trim(coalesce(description, '')); clean jsonb := '[]'::jsonb; x jsonb; u text; n text; txt text; k_ text := case when kind = 'trip' or (not coalesce(weekly, false) and t ~* '(выезд|поездк|экскурси|(^|[^а-яё])(едем|поедем|поехали)([^а-яё]|$))') then 'trip' else 'event' end;
begin
  if me_ is null then raise exception 'login'; end if;
  if char_length(t) < 3 then raise exception 'check: тема слишком короткая'; end if;
  if char_length(t) > 60 then raise exception 'check: тема длиннее 60 символов'; end if;
  if t !~ '[A-Za-zА-Яа-яЁё]{3,}' then raise exception 'check: в теме должно быть хоть одно слово'; end if;
  if jsonb_typeof(coalesce(links, '[]'::jsonb)) <> 'array' then raise exception 'check: ссылки не прочитались'; end if;
  if jsonb_array_length(coalesce(links, '[]'::jsonb)) > 5 then raise exception 'check: можно добавить не больше 5 ссылок'; end if;
  for x in select value from jsonb_array_elements(coalesce(links, '[]'::jsonb)) loop
    u := trim(coalesce(x->>'url', '')); n := trim(coalesce(x->>'label', ''));
    continue when u = '';
    if char_length(u) > 500 or u ~ '\s' or u !~* '^https?://[a-z0-9а-яё-]+(\.[a-z0-9а-яё-]+)+([/?#:].*)?$' then raise exception 'check: ссылка выглядит неправильно: %', left(u, 40); end if;
    if char_length(n) > 40 then raise exception 'check: подпись к ссылке длиннее 40 символов'; end if;
    clean := clean || jsonb_build_array(jsonb_build_object('label', n, 'url', u));
  end loop;
  txt := t || ' ' || d || ' ' || clean::text;
  if txt ~* '(казино|ставк|крипт|заработ|инвест|займ|кредит|xxx|порно|наркот)' then raise exception 'check: похоже на рекламу или запрещённую тему'; end if;
  if t ~ '(.)\1{5,}' or d ~ '(.)\1{7,}' then raise exception 'check: слишком много повторов символов'; end if;
  if day < bkk_today() or day > bkk_today() + 90 then raise exception 'check: дата должна быть в ближайшие 3 месяца'; end if;
  if coalesce(price, 0) < 0 or coalesce(price, 0) > 10000 then raise exception 'check: цена от 0 до 10 000 ฿'; end if;
  if (select count(*) from cevents c where c.created_by = me_ and c.status = 'pending') >= 3 then raise exception 'check: уже 3 ивента ждут проверки — дождись ответа'; end if;
  insert into cevents (title, emoji, description, day, start_time, weekly, place_id, place, price, created_by, links, kind)
  values (t, coalesce(nullif(trim(emoji), ''), '✨'), nullif(d, ''), day, start_time, case when k_ = 'trip' then false else coalesce(weekly, false) end, place_id, nullif(trim(place), ''), coalesce(price, 0), me_, clean, k_)
  returning id into rid;
  return rid;
end $$;
revoke all on function create_cevent(text, text, text, date, time, boolean, uuid, text, int, jsonb, text) from public, anon;
grant execute on function create_cevent(text, text, text, date, time, boolean, uuid, text, int, jsonb, text) to authenticated;

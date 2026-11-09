-- 09.11.2026: ивенты дачников: можно указывать ссылки и @контакты, у ивента до 5 ссылок с подписями.
-- Запрет на ссылки снят: каждый ивент всё равно проверяет @tivishka, а ссылки он видит в сообщении на проверку.
alter table cevents add column if not exists links jsonb not null default '[]'::jsonb;

drop function if exists create_cevent(text, text, text, date, time, boolean, uuid, text, int);
create function create_cevent(title text, emoji text, description text, day date, start_time time, weekly boolean, place_id uuid, place text, price int, links jsonb default '[]'::jsonb)
returns uuid language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid(); rid uuid; t text := trim(coalesce(title, '')); d text := trim(coalesce(description, '')); clean jsonb := '[]'::jsonb; x jsonb; u text; n text; txt text;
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
  insert into cevents (title, emoji, description, day, start_time, weekly, place_id, place, price, created_by, links)
  values (t, coalesce(nullif(trim(emoji), ''), '✨'), nullif(d, ''), day, start_time, coalesce(weekly, false), place_id, nullif(trim(place), ''), coalesce(price, 0), me_, clean)
  returning id into rid;
  return rid;
end $$;
revoke all on function create_cevent(text, text, text, date, time, boolean, uuid, text, int, jsonb) from public, anon;
grant execute on function create_cevent(text, text, text, date, time, boolean, uuid, text, int, jsonb) to authenticated;

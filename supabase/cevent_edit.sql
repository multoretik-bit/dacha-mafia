-- DACHA 08.12: the organizer changes his event whole (title, icon, text, date, time, place, price, links) — not only the date.
-- The same checks as create_cevent; a new date moves the sign-ups with it (move_cevent); a rejected event goes back to the check.
create or replace function edit_cevent(e uuid, title text, emoji text, description text, day date, start_time time, weekly boolean, place_id uuid, place text, price integer, links jsonb default '[]'::jsonb, kind text default 'event')
returns text language plpgsql security definer set search_path = public as $$
declare r cevents; me_ uuid := auth.uid(); t text := trim(coalesce(title, '')); d text := trim(coalesce(description, '')); clean jsonb := '[]'::jsonb; x jsonb; u text; n text; txt text;
  k_ text := case when kind = 'trip' then 'trip' else 'event' end; nxt date; st text;
begin
  select * into r from cevents where id = e for update;
  if not found or r.status not in ('approved', 'pending', 'rejected') then raise exception 'check: ивент не найден'; end if;
  if me_ is null or not (r.created_by = me_ or can_grant_premium()) then raise exception 'check: менять ивент может только организатор'; end if;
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
  if coalesce(price, 0) < 0 or coalesce(price, 0) > 10000 then raise exception 'check: цена от 0 до 10 000 ฿'; end if;
  -- the date: the sign-ups move with it (the same way as «перенести»)
  nxt := r.day; if r.weekly and nxt < bkk_today() then nxt := nxt + ceil((bkk_today() - nxt) / 7.0)::int * 7; end if;
  if day is not null and (day <> nxt or start_time is distinct from r.start_time) then
    if day < bkk_today() or day > bkk_today() + 90 then raise exception 'check: дата должна быть в ближайшие 3 месяца'; end if;
    if r.status = 'rejected' then update cevents set day = edit_cevent.day, start_time = coalesce(edit_cevent.start_time, cevents.start_time) where id = e;
    else perform move_cevent(e, day, start_time); end if;
  end if;
  st := case when r.status = 'rejected' and not can_grant_premium() then 'pending' else r.status end;
  update cevents set title = t, emoji = coalesce(nullif(trim(edit_cevent.emoji), ''), '✨'), description = nullif(d, ''), weekly = case when k_ = 'trip' then false else coalesce(edit_cevent.weekly, false) end,
    place_id = edit_cevent.place_id, place = nullif(trim(edit_cevent.place), ''), price = coalesce(edit_cevent.price, 0), links = clean, kind = k_,
    status = st, reject_reason = case when st = 'pending' then null else reject_reason end
  where id = e;
  return st;
end $$;
revoke all on function edit_cevent(uuid, text, text, text, date, time, boolean, uuid, text, integer, jsonb, text) from public, anon;
grant execute on function edit_cevent(uuid, text, text, text, date, time, boolean, uuid, text, integer, jsonb, text) to authenticated;

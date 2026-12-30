-- 30.12 «Не состоится»: у ивента, мафии, волейбола и футбола одна отмена — эта дата или все следующие.
-- Кто был записан, попадает в so_off: бот пишет им один раз (tg, action event_off), и только по просьбе того, кто отменил.
alter table public.cevents add column if not exists skip date[] not null default '{}';

create table if not exists public.so_off (
  id uuid primary key default gen_random_uuid(),
  kind text not null, ref uuid not null, by_ uuid not null,
  title text not null, time_ time not null, whole boolean not null default false,
  users jsonb not null default '[]',            -- [{u, d}] кому писать и какая дата у человека ближайшая
  created_at timestamptz not null default now(), told_at timestamptz
);
alter table public.so_off enable row level security;
revoke all on public.so_off from anon, authenticated;

create or replace function public.so_cancel(p_kind text, p_id uuid, p_day date, p_all boolean default false)
 returns jsonb language plpgsql security definer set search_path to 'public' as $function$
declare u uuid := auth.uid(); c record; us jsonb := '[]'; ids uuid[]; i uuid; t0 date := bkk_today(); nm text; tm time; own boolean := coalesce(can_grant_premium(), false); all_ boolean := coalesce(p_all, false);
begin
  if not so_on() then raise exception 'closed'; end if;
  if p_kind = 'community' then
    select * into c from cevents where id = p_id and status <> 'removed' for update;
    if not found then raise exception 'gone'; end if;
    if c.created_by <> u and not own then raise exception 'check: удалить может только организатор'; end if;
    nm := c.title; tm := c.start_time; all_ := all_ or not c.weekly;
    if not all_ then
      if p_day is null or p_day < t0 - 1 or p_day < c.day or (p_day - c.day) % 7 <> 0 or p_day = any(c.skip) then raise exception 'gone'; end if;
      select coalesce(jsonb_agg(jsonb_build_object('u', s.user_id, 'd', s.day)), '[]') into us from csignups s where s.event_id = p_id and s.day = p_day and s.user_id <> u;
      update cevents set skip = array(select distinct q from unnest(c.skip || p_day) q where q >= t0 - 7 order by q) where id = p_id;
      delete from so_ev_take where event_id = p_id and day = p_day;
      delete from ctrip where event_id = p_id and day = p_day;
      delete from csignups where event_id = p_id and day = p_day;
    else
      select coalesce(jsonb_agg(jsonb_build_object('u', x.user_id, 'd', x.day)), '[]') into us from (select distinct on (s.user_id) s.user_id, s.day from csignups s where s.event_id = p_id and s.day >= t0 and s.user_id <> u order by s.user_id, s.day) x;
      update cevents set status = 'removed' where id = p_id;
    end if;
    all_ := all_ and c.weekly;
  elsif p_kind = 'mafia' then
    if not (own or can_host()) then raise exception 'check: удалить может только ведущий'; end if;
    select * into c from events where id = p_id and status = 'open' for update;
    if not found then raise exception 'gone'; end if;
    nm := 'Мафия'; tm := c.start_time; all_ := false;
    select coalesce(jsonb_agg(jsonb_build_object('u', s.user_id, 'd', c.day)), '[]') into us from signups s where s.event_id = p_id and s.user_id <> u;
    -- записи снимаем совсем: если на эту дату снова поставят мафию, старый список сам не вернётся (кто был, остаётся в so_off)
    delete from signups where event_id = p_id;
    update events set status = case when own then 'removed' else 'cancelled' end where id = p_id;
  else
    select * into c from sport_events where id = p_id and sport = p_kind and status <> 'removed' for update;
    if not found then raise exception 'gone'; end if;
    if not can_sport_host(c.sport) then raise exception 'check: удалить может только ведущий'; end if;
    if c.status = 'done' then raise exception 'check: у этой игры уже есть итоги'; end if;
    nm := case c.sport when 'volley' then 'Волейбол' when 'foot' then 'Футбол' when 'pool' then 'Бильярд' else 'Бункерные' end; tm := c.start_time; all_ := all_ and c.series_id is not null;
    if all_ then
      update sport_series set active = false where id = c.series_id;
      -- сегодняшняя игра, которая уже началась, остаётся
      ids := array(select id from sport_events where series_id = c.series_id and status = 'open' and (id = p_id or day > t0 or day = t0 and start_time > (now() at time zone 'Asia/Bangkok')::time));
    else ids := array[p_id]; end if;
    select coalesce(jsonb_agg(jsonb_build_object('u', x.user_id, 'd', x.day)), '[]') into us from (select distinct on (s.user_id) s.user_id, e.day from sport_signups s join sport_events e on e.id = s.event_id where s.event_id = any(ids) and s.user_id <> u order by s.user_id, e.day) x;
    delete from sport_signups where event_id = any(ids);
    update sport_events set status = 'removed' where id = any(ids);
  end if;
  if jsonb_array_length(us) = 0 then return jsonb_build_object('id', null, 'n', 0); end if;
  insert into so_off (kind, ref, by_, title, time_, whole, users) values (p_kind, p_id, u, nm, tm, all_, us) returning id into i;
  return jsonb_build_object('id', i, 'n', jsonb_array_length(us));
end $function$;
revoke all on function public.so_cancel(text, uuid, date, boolean) from public, anon;
grant execute on function public.so_cancel(text, uuid, date, boolean) to authenticated;

-- пропущенную дату еженедельного ивента нельзя занять ни в приложении, ни из бота
drop policy if exists "csignup self" on public.csignups;
create policy "csignup self" on public.csignups for insert with check (
  user_id = auth.uid() and day >= bkk_today() and exists (select 1 from cevents e where e.id = csignups.event_id and e.status = 'approved' and not (csignups.day = any(e.skip))
    and (e.day = csignups.day or (e.weekly and csignups.day >= e.day and (csignups.day - e.day) % 7 = 0))));

-- пропущенные даты знают и перенос, и правка, и приглашения, и «возьму»
CREATE OR REPLACE FUNCTION public.move_cevent(e uuid, new_day date, new_time time without time zone DEFAULT NULL::time without time zone)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r cevents; today_ date := bkk_today(); nxt date; delta int; far constant int := 100000;
begin
  select * into r from cevents where id = e for update;
  if not found or r.status not in ('approved', 'pending') then raise exception 'Ивент не найден'; end if;
  if auth.uid() is null or not (r.created_by = auth.uid() or can_grant_premium()) then raise exception 'Менять дату может только организатор'; end if;
  if new_day is null or new_day < today_ or new_day > today_ + 90 then raise exception 'Дата должна быть в ближайшие 3 месяца'; end if;
  nxt := r.day;
  if r.weekly and nxt < today_ then nxt := nxt + ceil((today_ - nxt) / 7.0)::int * 7; end if; while r.weekly and nxt = any(r.skip) loop nxt := nxt + 7; end loop;
  delta := new_day - nxt;
  if delta <> 0 then
    -- in two steps: moving a week forward must not collide with next week's own rows
    update csignups set day = day + delta + far where event_id = e and (case when r.weekly then day >= today_ else day = r.day end);
    update csignups set day = day - far where event_id = e and day > today_ + far / 2;
    update ctrip set day = day + delta + far where event_id = e and (case when r.weekly then day >= today_ else day = r.day end);
    update ctrip set day = day - far where event_id = e and day > today_ + far / 2;
  end if;
  update cevents set day = new_day, start_time = coalesce(new_time, start_time), skip = case when r.weekly and delta <> 0 then array(select q + delta from unnest(r.skip) q) else r.skip end where id = e;
end $function$;
CREATE OR REPLACE FUNCTION public.edit_cevent(e uuid, title text, emoji text, description text, day date, start_time time without time zone, weekly boolean, place_id uuid, place text, price integer, links jsonb DEFAULT '[]'::jsonb, kind text DEFAULT 'event'::text)
 RETURNS text
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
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
  nxt := r.day; if r.weekly and nxt < bkk_today() then nxt := nxt + ceil((bkk_today() - nxt) / 7.0)::int * 7; end if; while r.weekly and nxt = any(r.skip) loop nxt := nxt + 7; end loop;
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
end $function$;
CREATE OR REPLACE FUNCTION public.invite_event(to_ uuid, what_ text, kind_ text, ev_ uuid, day_ date)
 RETURNS uuid
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare id_ uuid; ok boolean;
begin
  if kind_ not in ('mafia', 'sport', 'community') then raise exception 'bad kind'; end if;
  ok := case kind_
    when 'mafia' then exists (select 1 from events where id = ev_ and status = 'open' and day = day_)
    when 'sport' then exists (select 1 from sport_events where id = ev_ and status = 'open' and day = day_)
    else exists (select 1 from cevents e where e.id = ev_ and e.status = 'approved' and (e.day = day_ or (e.weekly and day_ >= e.day and (day_ - e.day) % 7 = 0)) and not (day_ = any(e.skip))) end;
  if not ok or day_ < bkk_today() then raise exception 'event is over'; end if;
  id_ := invite_send(to_, what_);   -- те же проверки и лимит, что у обычного приглашения
  update world_invites set ev_kind = kind_, ev_id = ev_, ev_day = day_ where id = id_;
  return id_;
end $function$;
CREATE OR REPLACE FUNCTION public.invite_event_join()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if new.status = 'accepted' and old.status is distinct from 'accepted' and new.ev_id is not null and new.ev_day >= bkk_today() then
    begin   -- запись не получилась (ивент закрыли, долг) — ответ всё равно дойдёт
      if new.ev_kind = 'mafia' then
        insert into signups (event_id, user_id, role) select id, new.to_id, 'player' from events where id = new.ev_id and status = 'open' on conflict do nothing;
      elsif new.ev_kind = 'sport' then
        insert into sport_signups (event_id, user_id, role) select id, new.to_id, 'player' from sport_events where id = new.ev_id and status = 'open' on conflict do nothing;
      elsif new.ev_kind = 'community' then
        insert into csignups (event_id, day, user_id) select id, new.ev_day, new.to_id from cevents where id = new.ev_id and status = 'approved' and not (new.ev_day = any(skip)) on conflict do nothing;
      end if;
    exception when others then null;
    end;
  end if;
  return new;
end $function$;
CREATE OR REPLACE FUNCTION public.so_take(p_id uuid, p_day date, p_i integer, p_on boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin if not so_on() then raise exception 'closed'; end if;
  if not exists (select 1 from so_ev e join cevents c on c.id = e.event_id where e.event_id = p_id and c.status = 'approved' and p_day >= bkk_today() and (c.day = p_day or c.weekly and p_day >= c.day and (p_day - c.day) % 7 = 0) and not (p_day = any(c.skip)) and p_i >= 0 and p_i < jsonb_array_length(e.need)) then raise exception 'gone'; end if;
  if p_on then
    if not exists (select 1 from csignups where event_id = p_id and day = p_day and user_id = auth.uid()) then raise exception 'check: сначала нажми «Я буду»'; end if;
    insert into so_ev_take (event_id, day, i, user_id) values (p_id, p_day, p_i, auth.uid()) on conflict do nothing;
  else delete from so_ev_take where event_id = p_id and day = p_day and i = p_i and (user_id = auth.uid() or exists (select 1 from cevents where id = p_id and created_by = auth.uid())); end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('e', event_id, 'd', day, 'i', i, 'u', user_id)), '[]') from so_ev_take where event_id = p_id and day = p_day); end $function$;

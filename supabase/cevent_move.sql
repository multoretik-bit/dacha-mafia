-- 09.11.2026: организатор или @tivishka переносит ивент дачников на другую дату и время.
-- Записавшиеся и их ответы по поездке переезжают вместе с датой. У еженедельного ивента сдвигается вся серия, начиная с ближайшей даты.
create or replace function move_cevent(e uuid, new_day date, new_time time default null)
returns void language plpgsql security definer set search_path = public as $$
declare r cevents; today_ date := bkk_today(); nxt date; delta int; far constant int := 100000;
begin
  select * into r from cevents where id = e for update;
  if not found or r.status not in ('approved', 'pending') then raise exception 'Ивент не найден'; end if;
  if auth.uid() is null or not (r.created_by = auth.uid() or can_grant_premium()) then raise exception 'Менять дату может только организатор'; end if;
  if new_day is null or new_day < today_ or new_day > today_ + 90 then raise exception 'Дата должна быть в ближайшие 3 месяца'; end if;
  nxt := r.day;
  if r.weekly and nxt < today_ then nxt := nxt + ceil((today_ - nxt) / 7.0)::int * 7; end if;
  delta := new_day - nxt;
  if delta <> 0 then
    -- in two steps: moving a week forward must not collide with next week's own rows
    update csignups set day = day + delta + far where event_id = e and (case when r.weekly then day >= today_ else day = r.day end);
    update csignups set day = day - far where event_id = e and day > today_ + far / 2;
    update ctrip set day = day + delta + far where event_id = e and (case when r.weekly then day >= today_ else day = r.day end);
    update ctrip set day = day - far where event_id = e and day > today_ + far / 2;
  end if;
  update cevents set day = new_day, start_time = coalesce(new_time, start_time) where id = e;
end $$;
revoke all on function move_cevent(uuid, date, time) from public, anon;
grant execute on function move_cevent(uuid, date, time) to authenticated;

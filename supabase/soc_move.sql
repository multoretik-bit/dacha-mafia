-- 30.12.2026 перенос игры на другой день (кнопка «Изменить» у ведущего)

-- волейбол и футбол из расписания: перенесённая дата живёт отдельно, а старая больше не появляется сама
create or replace function sport_day_moved() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if tg_when = 'BEFORE' then new.series_id := null; return new; end if;
  insert into sport_events (sport, day, start_time, price, place_id, place, note, series_id, created_by, status)
  values (old.sport, old.day, old.start_time, old.price, old.place_id, old.place, old.note, old.series_id, old.created_by, 'removed')
  on conflict (series_id, day) do nothing;
  return null;
end $$;
drop trigger if exists sport_day_moved_b on sport_events;
create trigger sport_day_moved_b before update of day on sport_events for each row
  when (old.series_id is not null and new.day is distinct from old.day and new.series_id is not distinct from old.series_id) execute function sport_day_moved();
drop trigger if exists sport_day_moved_a on sport_events;
create trigger sport_day_moved_a after update of day on sport_events for each row
  when (old.series_id is not null and new.series_id is null and new.day is distinct from old.day) execute function sport_day_moved();

-- мафия: в один день она одна. Если день держит убранная игра, освобождаем его, сама она и её оплаты остаются
create or replace function mafia_day_moved() returns trigger language plpgsql security definer set search_path = public as $$
begin
  update events set day = (select least(min(day), date '2020-01-01') - 1 from events)
  where day = new.day and id <> new.id and status in ('removed', 'cancelled');
  return new;
end $$;
drop trigger if exists mafia_day_moved on events;
create trigger mafia_day_moved before update of day on events for each row
  when (new.day is distinct from old.day) execute function mafia_day_moved();

revoke all on function sport_day_moved() from public, anon, authenticated;
revoke all on function mafia_day_moved() from public, anon, authenticated;

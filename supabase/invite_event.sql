-- 16.12: позвать дачника на конкретный ивент. Ответил «Иду» (в приложении или в боте) — сразу в списке.
alter table world_invites add column if not exists ev_kind text, add column if not exists ev_id uuid, add column if not exists ev_day date;

create or replace function invite_event(to_ uuid, what_ text, kind_ text, ev_ uuid, day_ date) returns uuid
language plpgsql security definer set search_path to 'public' as $$
declare id_ uuid; ok boolean;
begin
  if kind_ not in ('mafia', 'sport', 'community') then raise exception 'bad kind'; end if;
  ok := case kind_
    when 'mafia' then exists (select 1 from events where id = ev_ and status = 'open' and day = day_)
    when 'sport' then exists (select 1 from sport_events where id = ev_ and status = 'open' and day = day_)
    else exists (select 1 from cevents e where e.id = ev_ and e.status = 'approved' and (e.day = day_ or (e.weekly and day_ >= e.day and (day_ - e.day) % 7 = 0))) end;
  if not ok or day_ < bkk_today() then raise exception 'event is over'; end if;
  id_ := invite_send(to_, what_);   -- те же проверки и лимит, что у обычного приглашения
  update world_invites set ev_kind = kind_, ev_id = ev_, ev_day = day_ where id = id_;
  return id_;
end $$;
revoke all on function invite_event(uuid, text, text, uuid, date) from public, anon;
grant execute on function invite_event(uuid, text, text, uuid, date) to authenticated;

create or replace function invite_event_join() returns trigger
language plpgsql security definer set search_path to 'public' as $$
begin
  if new.status = 'accepted' and old.status is distinct from 'accepted' and new.ev_id is not null and new.ev_day >= bkk_today() then
    begin   -- запись не получилась (ивент закрыли, долг) — ответ всё равно дойдёт
      if new.ev_kind = 'mafia' then
        insert into signups (event_id, user_id, role) select id, new.to_id, 'player' from events where id = new.ev_id and status = 'open' on conflict do nothing;
      elsif new.ev_kind = 'sport' then
        insert into sport_signups (event_id, user_id, role) select id, new.to_id, 'player' from sport_events where id = new.ev_id and status = 'open' on conflict do nothing;
      elsif new.ev_kind = 'community' then
        insert into csignups (event_id, day, user_id) select id, new.ev_day, new.to_id from cevents where id = new.ev_id and status = 'approved' on conflict do nothing;
      end if;
    exception when others then null;
    end;
  end if;
  return new;
end $$;
revoke all on function invite_event_join() from public, anon, authenticated;
drop trigger if exists invite_event_join on world_invites;
create trigger invite_event_join after update of status on world_invites for each row execute function invite_event_join();

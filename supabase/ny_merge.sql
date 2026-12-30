-- 30.12: «Новый год на Даче» и прежний список «Новый год на Пхукете» — один и тот же список людей
create or replace function public.ny_merge() returns trigger language plpgsql security definer set search_path = public as $$
declare ev uuid := '2043683c-798f-4d92-9bed-b27331079c76'; d date := date '2026-12-31'; u uuid := coalesce(new.user_id, old.user_id);
begin
  if tg_table_name = 'ny_going' then
    if tg_op = 'INSERT' then
      begin
        insert into csignups (event_id, day, user_id, created_at) values (ev, d, u, new.created_at) on conflict do nothing;
      exception when others then null; end;
    else
      delete from csignups where event_id = ev and day = d and user_id = u;
    end if;
  elsif tg_op = 'INSERT' then
    insert into ny_going (user_id, created_at) values (u, new.created_at) on conflict do nothing;
  elsif exists (select 1 from cevents where id = ev) then
    delete from ny_going where user_id = u;
  end if;
  return null;
end $$;
revoke execute on function public.ny_merge() from public, anon, authenticated;
drop trigger if exists ny_merge on public.ny_going;
create trigger ny_merge after insert or delete on public.ny_going for each row execute function public.ny_merge();
drop trigger if exists ny_merge_in on public.csignups;
create trigger ny_merge_in after insert on public.csignups for each row
  when (new.event_id = '2043683c-798f-4d92-9bed-b27331079c76'::uuid and new.day = date '2026-12-31') execute function public.ny_merge();
drop trigger if exists ny_merge_out on public.csignups;
create trigger ny_merge_out after delete on public.csignups for each row
  when (old.event_id = '2043683c-798f-4d92-9bed-b27331079c76'::uuid and old.day = date '2026-12-31') execute function public.ny_merge();
do $$ declare r record; begin
  for r in select user_id, created_at from ny_going order by created_at loop
    begin
      insert into csignups (event_id, day, user_id, created_at) values ('2043683c-798f-4d92-9bed-b27331079c76', date '2026-12-31', r.user_id, r.created_at) on conflict do nothing;
    exception when others then raise notice 'не вошёл %: %', r.user_id, sqlerrm; end;
  end loop;
end $$;

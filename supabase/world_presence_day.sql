-- 30.12.2026: чужую точку на карте видно только сутки. Раньше срок проверяло лишь приложение, а база отдавала и старые точки.
drop policy if exists "world presence read" on world_presence;
create policy "world presence read" on world_presence for select using (has_world() and (user_id = auth.uid() or (visible and updated_at > now() - interval '24 hours')));
alter table world_presence add column if not exists pos_at timestamptz;
update world_presence set pos_at = updated_at where pos_at is null and lat is not null;
create or replace function public.world_here(la double precision, ln double precision, st text, em text, vis boolean) returns void language plpgsql security definer set search_path to 'public' as $$
begin
  if not has_world() then raise exception 'no access'; end if;
  if la is not null and (la < -90 or la > 90 or ln < -180 or ln > 180) then raise exception 'bad place'; end if;
  insert into world_presence as w (user_id, lat, lng, status, emoji, visible, updated_at, pos_at)
  values (auth.uid(), la, ln, nullif(trim(st), ''), nullif(trim(em), ''), coalesce(vis, true), now(), case when la is not null then now() end)
  on conflict (user_id) do update set
    -- новая точка заменяет старую; без новой старая живёт сутки и не продлевается сменой статуса; спрятался — точка стирается
    lat = case when not excluded.visible then null when excluded.lat is not null then excluded.lat when w.pos_at > now() - interval '24 hours' then w.lat end,
    lng = case when not excluded.visible then null when excluded.lat is not null then excluded.lng when w.pos_at > now() - interval '24 hours' then w.lng end,
    pos_at = case when excluded.lat is not null then now() else w.pos_at end,
    status = excluded.status, emoji = excluded.emoji, visible = excluded.visible, updated_at = now();
end $$;

-- 27.12.2026: ачивка «Самый сонный» для Mishelle (@Mishelk) — по слову владельца
insert into public.achievements (id, title, description, icon) values
  ('samyy-sonnyy', 'Самый сонный', 'Мафия от 12.12.2026: город засыпает, просыпается мафия, а Mishelle спит дальше. Самый крепкий сон в истории Дачи.', 'ach/samyy-sonnyy.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
insert into public.user_achievements (user_id, achievement_id)
select id, 'samyy-sonnyy' from public.profiles where lower(tg_username) = 'mishelk'
on conflict do nothing;

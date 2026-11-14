-- 15.11.2026: achievement «Маньяк» — mafia of 14.11.2026, Азат as the maniac sat to the very end and won one on one against a civilian. The first time ever
insert into public.achievements (id, title, description, icon) values
  ('manyak', 'Маньяк', 'Мафия от 14.11.2026: маньяк досидел до самого конца и выиграл один на один с мирным жителем. Первый раз в истории Дачи.', 'ach/manyak.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
-- safe to run again
insert into public.user_achievements (user_id, achievement_id, awarded_at)
select id, 'manyak', timestamptz '2026-11-14 16:00:00+00' from public.profiles
where lower(tg_username) in ('snick22')
on conflict do nothing;
select p.tg_username, p.nick from public.user_achievements ua join public.profiles p on p.id = ua.user_id where ua.achievement_id = 'manyak' order by 1;

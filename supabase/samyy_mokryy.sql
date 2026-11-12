-- 12.11.2026: achievement «Самый мокрый» — volleyball of 12.11, the ones who came to play in the downpour
insert into public.achievements (id, title, description, icon) values
  ('samyy-mokryy', 'Самый мокрый', 'Волейбол от 12.11.2026: лил ливень, а они всё равно приехали на площадку и сыграли. Дождь волейболу не помеха.', 'ach/samyy-mokryy.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
-- safe to run again: whoever of the list has opened the app by then gets it, nobody gets it twice
insert into public.user_achievements (user_id, achievement_id, awarded_at)
select id, 'samyy-mokryy', timestamptz '2026-11-12 12:00:00+00' from public.profiles
where lower(tg_username) in ('de_groat', 'takoy_vot_ya', 'alexee8a', 'silencesofi', 'stegfua', 'dprokhorov99', 'catherinepl')
on conflict do nothing;
select p.tg_username, p.nick from public.user_achievements ua join public.profiles p on p.id = ua.user_id where ua.achievement_id = 'samyy-mokryy' order by 1;

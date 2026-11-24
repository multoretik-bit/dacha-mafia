-- 25.11.2026: achievement «Кондо-Мафия» — 24.11 за несколько часов собрались и сыграли в мафию прямо в ворк-зоне кондо, а потом ещё и в кафешке
insert into public.achievements (id, title, description, icon) values
  ('kondo-mafiya', 'Кондо-Мафия', 'Игра от 24.11.2026: за пару часов собрались и сыграли в мафию прямо в ворк-зоне кондо, а потом продолжили в кафешке. Мафии не нужен стол на даче — нужны свои люди.', 'ach/kondo-mafiya.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
insert into public.user_achievements (user_id, achievement_id, awarded_at)
select id, 'kondo-mafiya', timestamptz '2026-11-24 12:00:00+00' from public.profiles
where lower(tg_username) in ('tivishka', 'de_groat', 'sakharky', 'bersmax', 'danil2077', 'timofey_og', 'takoy_vot_ya', 'juusll', 'alexee8a', 'semerikov_marketing')
on conflict do nothing;
select p.tg_username, p.nick from public.user_achievements ua join public.profiles p on p.id = ua.user_id where ua.achievement_id = 'kondo-mafiya' order by 1;

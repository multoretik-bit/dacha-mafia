-- 25.11.2026: «Кондо-Мафия» ещё двоим + алмазная версия для тех, кто 24.11 ещё играл в мафию на парковке.
-- У алмазных обычной нет (алмазная её заменяет), у остальных — обычная.
insert into public.achievements (id, title, description, icon) values
  ('kondo-mafiya-diamond', 'Кондо-Мафия · Алмазная', 'Игра от 24.11.2026: мафия в ворк-зоне кондо, потом в кафешке — и после этого ещё и на парковке. Самые стойкие мафиози дня.', 'ach/kondo-mafiya-diamond.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
insert into public.user_achievements (user_id, achievement_id, awarded_at)
select id, 'kondo-mafiya-diamond', timestamptz '2026-11-24 12:00:00+00' from public.profiles
where lower(tg_username) in ('tolikivanoff', 'alyaskagobaby', 'juusll', 'tivishka', 'bersmax', 'timofey_og', 'sakharky')
on conflict do nothing;
delete from public.user_achievements ua using public.profiles p
where ua.user_id = p.id and ua.achievement_id = 'kondo-mafiya'
  and lower(p.tg_username) in ('tolikivanoff', 'alyaskagobaby', 'juusll', 'tivishka', 'bersmax', 'timofey_og', 'sakharky');
select ua.achievement_id, string_agg(p.nick || ' @' || p.tg_username, ', ' order by p.nick) who
from public.user_achievements ua join public.profiles p on p.id = ua.user_id
where ua.achievement_id like 'kondo-mafiya%' group by 1;

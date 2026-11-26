-- 26.11.2026: achievement «Две Зелёные проверки» — игра 25.11: настоящий комиссар за одну ночь «проверил» двоих, и обе проверки зелёные
insert into public.achievements (id, title, description, icon) values
  ('dve-zelenye-proverki', 'Две Зелёные проверки', 'Игра от 25.11.2026: настоящий комиссар за одну ночь проверил сразу двоих — и у него две зелёные проверки. Что бы это ни значило.', 'ach/dve-zelenye-proverki.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
insert into public.user_achievements (user_id, achievement_id, awarded_at)
select id, 'dve-zelenye-proverki', timestamptz '2026-11-25 12:00:00+00' from public.profiles where lower(tg_username) = 'yshki_love'
on conflict do nothing;
select p.tg_username, p.nick from public.user_achievements ua join public.profiles p on p.id = ua.user_id where ua.achievement_id = 'dve-zelenye-proverki';

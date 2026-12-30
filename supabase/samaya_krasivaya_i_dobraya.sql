-- 30.12.2026: ачивка «Самая Красивая и Добрая» для Машулька (@De_Groat) — по слову владельца
insert into public.achievements (id, title, description, icon) values
  ('samaya-krasivaya-i-dobraya', 'Самая Красивая и Добрая', '30.12.2026: Маша заставила Дениску выдать ей ачивку о том, что она самая красивая и самая добрая девушка Пхукета.', 'ach/samaya-krasivaya-i-dobraya.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
insert into public.user_achievements (user_id, achievement_id)
select id, 'samaya-krasivaya-i-dobraya' from public.profiles where lower(tg_username) = 'de_groat'
on conflict do nothing;

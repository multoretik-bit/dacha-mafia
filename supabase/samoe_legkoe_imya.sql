-- 11.12.2026: achievement «Самое Лёгкое имя» for Iuliia (@Urutochill) — by the owner's word
insert into public.achievements (id, title, description, icon) values
  ('samoe-legkoe-imya', 'Самое Лёгкое имя', 'Iuliia: шесть букв, из них пять гласных и две «i» подряд. С первого раза правильно пишет и выговаривает только она сама — самое лёгкое имя на Даче.', 'ach/samoe-legkoe-imya.svg')
on conflict (id) do update set title = excluded.title, description = excluded.description, icon = excluded.icon;
-- safe to run again
insert into public.user_achievements (user_id, achievement_id, awarded_at)
select id, 'samoe-legkoe-imya', now() from public.profiles
where lower(tg_username) in ('urutochill')
on conflict do nothing;
select p.tg_username, p.nick from public.user_achievements ua join public.profiles p on p.id = ua.user_id where ua.achievement_id = 'samoe-legkoe-imya' order by 1;

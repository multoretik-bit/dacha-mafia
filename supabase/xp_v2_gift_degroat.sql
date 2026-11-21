-- 21.11.2026: владелец подарил @De_Groat 250 XP (применять один раз, после xp_v2.sql)
insert into public.xp_bonus (user_id, amount, note)
select id, 250, 'подарок от владельца 21.11' from public.profiles
where lower(tg_username) = 'de_groat'
  and not exists (select 1 from public.xp_bonus b join public.profiles p on p.id = b.user_id where lower(p.tg_username) = 'de_groat' and b.note = 'подарок от владельца 21.11')
returning user_id, amount;

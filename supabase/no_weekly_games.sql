-- 25.11.2026 (владелец): игры больше не ставятся сами каждую неделю.
-- Мафия по субботам: ensure_events ничего не создаёт (приложение зовёт её — пусть остаётся пустой).
-- Регулярный спорт: все серии остановлены (ведущий может включить свою снова в «Регулярная игра»).
-- Будущие даты, которые поставились сами и на которые никто не записан и нет анонса, убраны.
create or replace function public.ensure_events()
returns void language plpgsql security definer set search_path = public as $$ begin end $$;

update public.sport_series set active = false where active;

update public.events e set status = 'removed'
where e.day > public.bkk_today() and e.status = 'open' and extract(isodow from e.day) = 6
  and not exists (select 1 from public.signups s where s.event_id = e.id)
  and not exists (select 1 from public.announces a where a.event_id = e.id);

update public.sport_events e set status = 'removed'
where e.day > public.bkk_today() and e.status = 'open' and e.series_id is not null
  and not exists (select 1 from public.sport_signups s where s.event_id = e.id)
  and not exists (select 1 from public.announces a where a.event_id = e.id);

select 'mafia' k, day, status from public.events where day >= public.bkk_today() and status = 'open'
union all select 'sport:' || sport, day, status from public.sport_events where day >= public.bkk_today() and status = 'open'
order by 2;

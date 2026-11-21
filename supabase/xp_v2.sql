-- 21.11.2026: XP пересобран. Главное — живые встречи (играл или вёл), онлайн-игры сильно меньше,
-- плюс за дела для дачи (анонсы, ивенты, приглашения), за стаж с первой встречи вживую и множитель постоянного дачника.
--
-- ВЖИВУЮ (база × множитель постоянного дачника)
--   мафия: сыграл игру 30, победа +10, провёл игру ведущим 50
--   волейбол / футбол / бункерные: пришёл на игру 80, каждая победа +10, вёл дату 150
--   бункерные за столом в приложении (режим «вживую»): сыграл 50, вёл 80
--   ивент дачников: пришёл 60, ты устроил и пришли люди 120 (за каждый день)
--   множитель по дням встреч: 10+ дней ×1,2 · 25+ ×1,35 · 50+ ×1,5
-- ОНЛАЙН: настольные игры и жизнь на карте — ⅔ их очков (world_chars.xp · 2 / 3; до 21.11 вечера было / 5): победа 20 XP
-- ДЛЯ ДАЧИ: анонс 30 (один день — один раз), принятое приглашение 5 (до 100 приглашений)
-- СТАЖ: 2 XP за каждый день с первой встречи вживую
-- ПОДДЕРЖКА: месяц PREMIUM 100, пополнение 10, покупка помидоров 10 (как было)
-- ПОДАРОК: XP, который выдаёт владелец (give_xp)
-- Уровень L по-прежнему от 50·L·(L−1) XP.

create table if not exists public.xp_bonus (
  id bigint generated always as identity primary key,
  user_id uuid not null references public.profiles(id) on delete cascade,
  amount int not null check (amount between -100000 and 100000),
  note text check (char_length(note) <= 120),
  by_id uuid references public.profiles(id) on delete set null,
  at timestamptz not null default now()
);
create index if not exists xp_bonus_user on public.xp_bonus (user_id);
alter table public.xp_bonus enable row level security;
revoke all on public.xp_bonus from anon, authenticated, public;

-- владелец выдаёт XP: n > 0 — выдать, n < 0 — забрать (не больше, чем выдано раньше), n = 0 — узнать, сколько выдано
create or replace function public.give_xp(u uuid, n integer)
returns integer language plpgsql security definer set search_path to 'public' as $$
declare have int;
begin
  if not public.can_grant_premium() then raise exception 'only @tivishka can give XP'; end if;
  if n is null or n < -100000 or n > 100000 then raise exception 'bad amount'; end if;
  if not exists (select 1 from profiles where id = u) then raise exception 'no such user'; end if;
  select coalesce(sum(amount), 0) into have from xp_bonus where user_id = u;
  if n < 0 then n := greatest(n, -have); end if;
  if n <> 0 then insert into xp_bonus (user_id, amount, by_id) values (u, n, auth.uid()); have := have + n; end if;
  return have;
end $$;
revoke all on function public.give_xp(uuid, integer) from public, anon;
grant execute on function public.give_xp(uuid, integer) to authenticated;

-- бункерные вживую считаются только с 3+ живыми людьми за столом (боты — не профили): тестовые столы «я + боты» не в счёт
create or replace function public.xp_real_table(w world_games) returns boolean language sql stable security definer set search_path to 'public' as $$
  select (select count(*) from unnest(w.players) x join profiles p on p.id = x where w.lobby->>x::text = 'in') >= 3
$$;
revoke all on function public.xp_real_table(world_games) from public, anon;

create or replace function public.dacha_xp_parts(u uuid)
returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
declare
  today date := (now() at time zone 'Asia/Bangkok')::date;
  maf_n int; maf_w int; maf_h int; sp_n int; sp_w int; sp_h int; bk_n int; bk_h int; ce_n int; ce_h int;
  visits int; first_day date; mult numeric; base int; offline int; online int; ann_n int; inv_n int;
  prem_n int; top_n int; tom_n int; support int; tenure int; bonus int; own boolean;
begin
  select count(distinct s.game_id), count(distinct s.game_id) filter (where g.winner is not null and g.winner = s.team)
    into maf_n, maf_w from seats s join games g on g.id = s.game_id where s.user_id = u and g.status = 'finished';
  select count(*) into maf_h from games where host_id = u and status = 'finished';
  select count(*), coalesce(sum(wins), 0) into sp_n, sp_w from sport_results where user_id = u;
  select count(*) into sp_h from sport_signups ss join sport_events e on e.id = ss.event_id
    where ss.user_id = u and ss.role = 'host' and e.status <> 'removed' and e.day < today
      and exists (select 1 from sport_results r where r.event_id = e.id);
  select count(*) filter (where w.lobby->>u::text = 'in' and u = any(w.players)), count(*) filter (where w.state->>'host' = u::text)
    into bk_n, bk_h from world_games w
    where w.kind = 'shron' and w.status = 'done' and w.state->>'mode' = 'live' and public.xp_real_table(w) and (u = any(w.players) or w.state->>'host' = u::text);
  select count(*) into ce_n from csignups where user_id = u and day <= today;
  select count(*) into ce_h from (select distinct c.event_id, c.day from csignups c join cevents e on e.id = c.event_id
    where e.created_by = u and e.status = 'approved' and c.day <= today and c.user_id <> u) t;

  -- дни, когда человек был на даче вживую
  select count(*), min(d) into visits, first_day from (
    select (g.created_at at time zone 'Asia/Bangkok')::date d from seats s join games g on g.id = s.game_id where s.user_id = u and g.status = 'finished'
    union select (created_at at time zone 'Asia/Bangkok')::date from games where host_id = u and status = 'finished'
    union select e.day from sport_results r join sport_events e on e.id = r.event_id where r.user_id = u
    union select e.day from sport_signups ss join sport_events e on e.id = ss.event_id
      where ss.user_id = u and ss.role = 'host' and e.status <> 'removed' and e.day < today and exists (select 1 from sport_results r where r.event_id = e.id)
    union select (w.updated_at at time zone 'Asia/Bangkok')::date from world_games w
      where w.kind = 'shron' and w.status = 'done' and w.state->>'mode' = 'live' and public.xp_real_table(w) and ((w.lobby->>u::text = 'in' and u = any(w.players)) or w.state->>'host' = u::text)
    union select day from csignups where user_id = u and day <= today
    union select c.day from csignups c join cevents e on e.id = c.event_id where e.created_by = u and e.status = 'approved' and c.day <= today and c.user_id <> u
  ) t;

  mult := case when visits >= 50 then 1.5 when visits >= 25 then 1.35 when visits >= 10 then 1.2 else 1 end;
  base := 30 * maf_n + 10 * maf_w + 50 * maf_h + 80 * sp_n + 10 * sp_w + 150 * sp_h + 50 * bk_n + 80 * bk_h + 60 * ce_n + 120 * ce_h;
  offline := round(base * mult);
  online := coalesce((select xp from world_chars where user_id = u), 0) * 2 / 3;
  select count(distinct (created_at at time zone 'Asia/Bangkok')::date) into ann_n from announces where created_by = u;
  select least(100, count(*)) into inv_n from world_invites where from_id = u and status = 'accepted';
  select count(*) filter (where purpose = 'premium'),
         count(*) filter (where purpose = 'topup' and method in ('qr', 'cash') and event_id is null),
         count(*) filter (where purpose = 'topup' and amount < 0 and note like '🍅%')
    into prem_n, top_n, tom_n from wallet_tx where user_id = u and status = 'confirmed';
  support := 100 * prem_n + 10 * top_n + 10 * tom_n;
  tenure := case when first_day is null then 0 else 2 * (today - first_day) end;
  select coalesce(sum(amount), 0) into bonus from xp_bonus where user_id = u;
  own := u = auth.uid() or public.can_grant_premium();

  return jsonb_build_object(
    'total', greatest(0, offline + online + 30 * ann_n + 5 * inv_n + support + tenure + bonus),
    'offline', offline, 'base', base, 'mult', mult, 'visits', visits, 'since', first_day,
    'mafia', jsonb_build_object('n', maf_n, 'w', maf_w, 'h', maf_h, 'xp', 30 * maf_n + 10 * maf_w + 50 * maf_h),
    'sport', jsonb_build_object('n', sp_n, 'w', sp_w, 'h', sp_h, 'xp', 80 * sp_n + 10 * sp_w + 150 * sp_h),
    'bunker', jsonb_build_object('n', bk_n, 'h', bk_h, 'xp', 50 * bk_n + 80 * bk_h),
    'events', jsonb_build_object('n', ce_n, 'h', ce_h, 'xp', 60 * ce_n + 120 * ce_h),
    'online', online,
    'ann', jsonb_build_object('n', ann_n, 'xp', 30 * ann_n),
    'inv', jsonb_build_object('n', inv_n, 'xp', 5 * inv_n),
    'tenure', tenure,
    -- поддержку деньгами и подарок видят только сам человек и владелец; остальным — одной суммой
    'support', case when own then support end, 'bonus', case when own then bonus end, 'extra', support + bonus);
end $$;
revoke all on function public.dacha_xp_parts(uuid) from public, anon;
grant execute on function public.dacha_xp_parts(uuid) to authenticated;

create or replace function public.dacha_xp(u uuid) returns int language sql stable security definer set search_path to 'public' as $$
  select (public.dacha_xp_parts(u)->>'total')::int
$$;
revoke all on function public.dacha_xp(uuid) from public, anon;
grant execute on function public.dacha_xp(uuid) to authenticated;

-- 14.12.2026: запуск DACHA Coins.
-- 1) баланс в батах и касса Дачи удаляются (решение владельца; копия строк — Documents\DACHA backups\wallet_fund_20261214.json).
--    Оплаты игр ведущим (purpose = 'gamepay') остаются: это история оплат, а не баланс.
-- 2) у каждого дачника фиксируется XP на сегодня — монеты дальше капают с прироста XP.
-- 3) стартовые: половина XP за участие за последнюю неделю (08.12–14.12), с тем же множителем за визиты.
create or replace function public.coin_week_xp(u uuid, d0 date, d1 date) returns int language plpgsql stable security definer set search_path = public as $$
declare maf_n int; maf_w int; maf_h int; sp_n int; sp_w int; sp_h int; bk_n int; bk_h int; ce_n int; ce_h int; mult numeric;
begin
  select count(distinct s.game_id), count(distinct s.game_id) filter (where g.winner is not null and g.winner = s.team) into maf_n, maf_w
    from seats s join games g on g.id = s.game_id where s.user_id = u and g.status = 'finished' and (g.created_at at time zone 'Asia/Bangkok')::date between d0 and d1;
  select count(*) into maf_h from games where host_id = u and status = 'finished' and (created_at at time zone 'Asia/Bangkok')::date between d0 and d1;
  select count(*), coalesce(sum(r.wins), 0) into sp_n, sp_w from sport_results r join sport_events e on e.id = r.event_id where r.user_id = u and e.day between d0 and d1;
  select count(*) into sp_h from sport_signups ss join sport_events e on e.id = ss.event_id
    where ss.user_id = u and ss.role = 'host' and e.status <> 'removed' and e.day between d0 and d1 and exists (select 1 from sport_results r where r.event_id = e.id);
  select count(*) filter (where w.lobby->>u::text = 'in' and u = any(w.players)), count(*) filter (where w.state->>'host' = u::text) into bk_n, bk_h
    from world_games w where w.kind = 'shron' and w.status = 'done' and w.state->>'mode' = 'live' and xp_real_table(w)
      and (u = any(w.players) or w.state->>'host' = u::text) and (w.updated_at at time zone 'Asia/Bangkok')::date between d0 and d1;
  select count(*) into ce_n from csignups where user_id = u and day between d0 and d1;
  select count(*) into ce_h from (select distinct c.event_id, c.day from csignups c join cevents e on e.id = c.event_id
    where e.created_by = u and e.status = 'approved' and c.day between d0 and d1 and c.user_id <> u) t;
  mult := coalesce((dacha_xp_parts(u)->>'mult')::numeric, 1);
  return round((30 * maf_n + 10 * maf_w + 50 * maf_h + 80 * sp_n + 10 * sp_w + 150 * sp_h + 50 * bk_n + 80 * bk_h + 60 * ce_n + 120 * ce_h) * mult);
end $$;
revoke all on function public.coin_week_xp(uuid, date, date) from public, anon, authenticated;

-- одноразовый запуск (выполнен 14.12.2026)
delete from public.wallet_tx where purpose in ('topup', 'withdraw', 'evpay', 'debt') or purpose is null;
delete from public.fund_tx;
insert into public.coin_base (user_id, xp0, lvl0)
  select p.id, x.xp, public.coin_lvl(x.xp) from public.profiles p cross join lateral (select coalesce(public.dacha_xp(p.id), 0) xp) x
  where p.tg_id is not null on conflict (user_id) do nothing;
insert into public.coin_tx (user_id, amount, kind, note)
  select id, w / 2, 'start', 'Стартовые: половина XP за неделю 08.12–14.12' from (
    select p.id, public.coin_week_xp(p.id, date '2026-12-08', date '2026-12-14') w from public.profiles p where p.tg_id is not null) t
  where w / 2 > 0 and not exists (select 1 from public.coin_tx c where c.user_id = t.id and c.kind = 'start');

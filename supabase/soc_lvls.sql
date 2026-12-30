-- 30.12.2026 (вечер): уровень дачника рядом с каждым человеком и в рейтинге «Общий». Уровень один на всё, что человек делает на Даче (dacha_xp, см. xp_v2.sql).
-- so_earn и так пересчитывается не чаще раза в 5 минут; теперь рядом с монетами там лежит и опыт, поэтому значки у людей ничего лишнего не считают.
alter table so_earn add column if not exists xp int not null default 0;

create or replace function so_earn_run(p_force boolean default false) returns void language plpgsql security definer set search_path to 'public' as $$
declare m date := date_trunc('month', bkk_today())::date;
begin
  if not p_force and exists (select 1 from so_earn where at > now() - interval '5 minutes') and (m <= '2026-12-01' or exists (select 1 from so_earn_m where month = m)) then return; end if;
  if not pg_try_advisory_xact_lock(hashtext('so_earn')) then return; end if;
  insert into so_earn as s (user_id, e, lvl, xp, at)
    select p.id, greatest(0, (c.j ->> 'xp_part')::int + (c.j ->> 'lvl_part')::int + (c.j ->> 'ach_part')::int + coalesce((select sum(amount) from coin_tx t where t.user_id = p.id and t.kind = 'world'), 0)
        - coalesce((select sum(greatest(0, b.amount)) from xp_bonus b where b.user_id = p.id and b.at >= (c.j ->> 'since')::timestamptz), 0))::int, (c.j ->> 'lvl')::int, (c.j ->> 'xp')::int, now()
      from profiles p, lateral (select coin_state(p.id) j) c where p.tg_id is not null and not coalesce(p.locked, false)
    on conflict (user_id) do update set e = excluded.e, lvl = excluded.lvl, xp = excluded.xp, at = excluded.at;
  -- начался новый месяц: запоминаем, с чего он начался. Монеты появились в декабре 2026, поэтому декабрь считается с нуля
  if m > '2026-12-01' and not exists (select 1 from so_earn_m where month = m) then insert into so_earn_m (month, user_id, e) select m, user_id, e from so_earn on conflict do nothing; end if;
end $$;

-- опыт всех дачников: { id: XP }. Свой считается прямо сейчас, остальные берутся из готовых чисел
create or replace function so_lvls() returns jsonb language plpgsql security definer set search_path to 'public' as $$
begin
  if not so_on() then raise exception 'closed'; end if;
  perform so_earn_run();
  return (select coalesce(jsonb_object_agg(s.user_id, s.xp), '{}') from so_earn s join profiles q on q.id = s.user_id and q.tg_id is not null and not coalesce(q.locked, false))
    || jsonb_build_object(auth.uid()::text, dacha_xp(auth.uid()));
end $$;
revoke all on function so_earn_run(boolean), so_lvls() from public, anon, authenticated;
grant execute on function so_lvls() to authenticated;

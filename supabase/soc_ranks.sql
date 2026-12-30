-- 30.12.2026: ранги по играм, от 20-го (начало) до 1-го (самый сильный). Мафия, волейбол, футбол. Пока только через so_on() (владелец).
-- Сила человека 0–800, каждые 40 — один ранг. Победа прибавляет тем больше, чем она была неожиданнее для этой силы, поражение снимает тем больше, чем выше человек стоит.
-- В мафии учитывается сторона: мафия побеждает реже города, маньяк совсем редко, поэтому за такую победу дают больше, а за поражение снимают меньше.
-- Считается каждый раз заново по сыгранному: исправили итог игры — ранг сам встал верно.
create or replace function public.so_rank_e(r double precision, base double precision, s double precision) returns double precision language sql immutable set search_path = public as $$ select 1 / (1 + exp(-(base + (r - 500) / s))) $$;
create or replace function public.so_rank_n(r double precision) returns int language sql immutable set search_path = public as $$ select greatest(1, 20 - floor(r / 40)::int) $$;

create or replace function public.so_ranks_of(k text) returns table(u uuid, r double precision, r0 double precision, n int, w int, l int, d int, last date)
language plpgsql stable security definer set search_path = public as $$
declare x record; cur uuid; kk double precision := case when k = 'mafia' then 70 else 36 end; s double precision := case when k = 'mafia' then 260 else 230 end; e double precision; i int; t int; q int;
begin
  for x in
    select z.* from (
      select st.user_id uid, g.created_at at_, (g.created_at at time zone 'Asia/Bangkok' - interval '6 hours')::date dd, (g.winner = st.team)::int ww, (g.winner <> st.team)::int ll, 0 dr, case st.team when 'city' then .24 when 'mafia' then -.45 else -1.6 end::double precision b
        from seats st join games g on g.id = st.game_id where k = 'mafia' and g.status = 'finished' and g.winner is not null and st.user_id is not null and st.team is not null
      union all
      select v.user_id, ev.day + ev.start_time, ev.day, coalesce(v.wins, 0), coalesce(v.losses, 0), coalesce(v.draws, 0), 0
        from sport_results v join sport_events ev on ev.id = v.event_id where k in ('volley', 'foot') and ev.sport = k and ev.status <> 'removed'
    ) z join profiles p on p.id = z.uid where p.tg_id is not null and not coalesce(p.locked, false) order by z.uid, z.at_
  loop
    if x.uid is distinct from cur then
      if cur is not null then return next; end if;
      cur := x.uid; u := x.uid; r := 0; r0 := 0; n := 0; w := 0; l := 0; d := 0;
    end if;
    if last is distinct from x.dd or n = 0 then r0 := r; end if;   -- сила до последнего игрового дня: видно, поднялся человек или опустился
    last := x.dd; t := x.ww + x.ll; n := n + t + x.dr; w := w + x.ww; l := l + x.ll; d := d + x.dr;
    -- в спорте за день несколько партий без порядка: победы и поражения чередуем поровну
    for i in 1 .. t loop
      q := (i * x.ww) / t - ((i - 1) * x.ww) / t; e := so_rank_e(r, x.b, s); r := least(800, greatest(0, r + kk * (q - e)));
    end loop;
    for i in 1 .. x.dr loop e := so_rank_e(r, x.b, s); r := least(800, greatest(0, r + kk * (.5 - e))); end loop;
  end loop;
  if cur is not null then return next; end if;
end $$;

-- всё для экрана: { mafia: [{u, r: ранг, p: путь до следующего 0–100, up: побед подряд до следующего, m: сдвиг за последний игровой день (плюс — поднялся), n, w, l, d}], volley: [...], foot: [...] }
create or replace function public.so_ranks() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare o jsonb := '{}'; k text;
begin
  if not so_on() then raise exception 'closed'; end if;
  foreach k in array array['mafia', 'volley', 'foot'] loop
    o := o || jsonb_build_object(k, (select coalesce(jsonb_agg(jsonb_build_object('u', q.u, 'r', so_rank_n(q.r), 's', round(q.r::numeric, 1), 'p', case when so_rank_n(q.r) = 1 then 100 else floor((q.r - floor(q.r / 40) * 40) / 40 * 100)::int end,
      'up', case when so_rank_n(q.r) = 1 then 0 else (with recursive z(i, r) as (select 0, q.r union all select i + 1, z.r + case when k = 'mafia' then 70 else 36 end * (1 - so_rank_e(z.r, 0, case when k = 'mafia' then 260 else 230 end)) from z where i < 30 and so_rank_n(z.r) >= so_rank_n(q.r)) select max(i) from z) end,
      'm', so_rank_n(q.r0) - so_rank_n(q.r), 'n', q.n, 'w', q.w, 'l', q.l, 'd', q.d, 'last', q.last) order by q.r desc, q.w desc, q.u), '[]') from so_ranks_of(k) q where q.n > 0));
  end loop;
  return o;
end $$;
do $$ declare f record; begin for f in select p.oid::regprocedure s, p.proname from pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname in ('so_rank_e', 'so_rank_n', 'so_ranks_of', 'so_ranks') loop
  execute format('revoke all on function %s from public, anon, authenticated', f.s); if f.proname = 'so_ranks' then execute format('grant execute on function %s to authenticated', f.s); end if; end loop; end $$;

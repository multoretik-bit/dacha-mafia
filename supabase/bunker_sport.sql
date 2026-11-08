-- 08.11.2026: «Бункерные» подключены к датам, записи, рейтингу и анонсам как третья игра рядом с волейболом и футболом (id 'bunker').
-- Функции ниже — текущие версии из базы, в каждой только добавлено 'bunker' в список игр; кто что может, не менялось.
-- Функции оплаты и wallet_tx здесь НЕ менялись: оплата за Бункерные пока идёт ведущему на месте.

alter table sport_events drop constraint sport_events_sport_check;
alter table sport_events add constraint sport_events_sport_check check (sport in ('volley', 'foot', 'bunker'));
alter table sport_hosts drop constraint sport_hosts_sport_check;
alter table sport_hosts add constraint sport_hosts_sport_check check (sport in ('volley', 'foot', 'bunker'));
alter table sport_series drop constraint sport_series_sport_check;
alter table sport_series add constraint sport_series_sport_check check (sport in ('volley', 'foot', 'bunker'));

CREATE OR REPLACE FUNCTION public.set_sport_host(u uuid, s text, on_ boolean)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if not can_grant_premium() then raise exception 'only tivishka'; end if;
  if s not in ('volley', 'foot', 'bunker') then raise exception 'bad sport'; end if;
  if on_ then insert into sport_hosts (sport, user_id) values (s, u) on conflict do nothing;
  else delete from sport_hosts where sport = s and user_id = u; end if;
end $function$;

CREATE OR REPLACE FUNCTION public.host_signup(g text, e uuid, u uuid, on_ boolean)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if g = 'mafia' then
    if not can_host() then raise exception 'hosts only'; end if;
    if not exists (select 1 from events where id = e) then raise exception 'no date'; end if;
    if on_ then insert into signups (event_id, user_id, role) values (e, u, 'player') on conflict do nothing;
    else delete from signups where event_id = e and user_id = u; end if;
  elsif g in ('volley', 'foot', 'bunker') then
    if not can_sport_host(g) then raise exception 'hosts only'; end if;
    if not exists (select 1 from sport_events where id = e and sport = g) then raise exception 'no date'; end if;
    if on_ then insert into sport_signups (event_id, user_id, role) values (e, u, 'player') on conflict do nothing;
    else delete from sport_signups where event_id = e and user_id = u; end if;
  else raise exception 'bad game'; end if;
end $function$;

CREATE OR REPLACE FUNCTION public.set_notify(all_ boolean, kinds text[])
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if auth.uid() is null then raise exception 'login'; end if;
  update profiles set notify_all = coalesce(all_, true),
    notify_kinds = coalesce((select array_agg(k) from unnest(kinds) k where k in ('mafia', 'volley', 'foot', 'bunker', 'community')), '{}')
  where id = auth.uid();
end $function$;

CREATE OR REPLACE FUNCTION public.set_plus(g text, e uuid, n integer)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if n is null or n < 0 or n > 3 then raise exception 'bad number'; end if;
  if g = 'mafia' then
    update signups set plus = n where event_id = e and user_id = auth.uid() and role = 'player';
  elsif g in ('volley', 'foot', 'bunker') then
    update sport_signups set plus = n where event_id = e and user_id = auth.uid() and role = 'player';
  else raise exception 'bad game'; end if;
  if not found then raise exception 'not signed up'; end if;
end $function$;

-- ведущие Бункерных теперь в общем списке ведущих, тумблер в профиле тот же, что у волейбола и футбола
insert into sport_hosts (sport, user_id) select 'bunker', user_id from shron_hosts on conflict do nothing;
create or replace function sh_can_lead(p uuid default auth.uid()) returns boolean language sql stable security definer set search_path = public as $$
  select can_sport_host('bunker', p)
$$;

-- рейтинг считается сам: попал внутрь = победа. Партии с ботами без второго живого человека и брошенные ведущим не считаются, ведущий без карт не участвует.
create or replace function sh_results() returns table(user_id uuid, day date, win int) language sql stable security definer set search_path = public as $$
  select p, (w.updated_at at time zone 'Asia/Bangkok')::date, case when (w.state->'alive') ? p::text then 1 else 0 end
  from world_games w, unnest(w.players) p
  where w.kind = 'shron' and w.status = 'done' and w.result = 'final' and w.state->>'ended' is null
    and w.lobby->>p::text = 'in' and not sh_is_bot(w.state, p) and p::text is distinct from w.state->>'narrator'
    and (select count(*) from unnest(w.players) q where w.lobby->>q::text = 'in' and not sh_is_bot(w.state, q)) >= 2
$$;
revoke all on function sh_results() from public, anon, authenticated;

create or replace function sport_board(s text, m date default null)
returns table(id uuid, nick text, color text, tg_username text, tg_name text, tg_photo text, games bigint, wins bigint, losses bigint, draws bigint)
language sql stable security definer set search_path = public as $$
  with r0 as (
    select r.user_id u, (r.wins + r.losses + r.draws)::bigint g, r.wins::bigint w, r.losses::bigint l, r.draws::bigint d
    from sport_results r join sport_events e on e.id = r.event_id and e.status <> 'removed' and e.sport = s
    where m is null or date_trunc('month', e.day)::date = m
    union all
    select x.user_id, 1, x.win, 1 - x.win, 0 from sh_results() x where s = 'bunker' and (m is null or date_trunc('month', x.day)::date = m)
  )
  select pr.id, pr.nick, pr.color, pr.tg_username, pr.tg_name, pr.tg_photo, sum(r0.g)::bigint, sum(r0.w)::bigint, sum(r0.l)::bigint, sum(r0.d)::bigint
  from r0 join profiles pr on pr.id = r0.u
  group by pr.id
  order by 8 desc, 7 desc, 2;
$$;

create or replace function sport_stats(p uuid)
returns table(sport text, games bigint, wins bigint, losses bigint, draws bigint, place bigint)
language sql stable security definer set search_path = public as $$
  with r0 as (
    select e.sport sp, r.user_id u, (r.wins + r.losses + r.draws)::bigint g, r.wins::bigint w, r.losses::bigint l, r.draws::bigint d
    from sport_results r join sport_events e on e.id = r.event_id and e.status <> 'removed'
    union all
    select 'bunker', x.user_id, 1, x.win, 1 - x.win, 0 from sh_results() x
  ), b as (select sp, u, sum(g) g, sum(w) w, sum(l) l, sum(d) d from r0 group by 1, 2),
  ranked as (select *, rank() over (partition by sp order by w desc, g desc) rk from b)
  select sp, g::bigint, w::bigint, l::bigint, d::bigint, rk from ranked where u = p;
$$;

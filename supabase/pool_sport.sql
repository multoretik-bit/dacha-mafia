-- 12.12.2026: «Бильярд» (id 'pool') — четвёртая игра рядом с волейболом, футболом и Бункерными: даты, запись, анонсы в боте, уведомления, рейтинг, оплата ведущему.
-- Функции ниже — текущие версии из базы, в каждой только добавлено 'pool' в список игр; кто что может, не менялось. pay_from_balance не тронут (как у Бункерных).

alter table sport_events drop constraint sport_events_sport_check;
alter table sport_events add constraint sport_events_sport_check check (sport in ('volley', 'foot', 'bunker', 'pool'));
alter table sport_hosts drop constraint sport_hosts_sport_check;
alter table sport_hosts add constraint sport_hosts_sport_check check (sport in ('volley', 'foot', 'bunker', 'pool'));
alter table sport_series drop constraint sport_series_sport_check;
alter table sport_series add constraint sport_series_sport_check check (sport in ('volley', 'foot', 'bunker', 'pool'));
alter table wallet_tx drop constraint wallet_tx_game_check;
alter table wallet_tx add constraint wallet_tx_game_check check (game in ('mafia', 'volley', 'foot', 'bunker', 'pool'));

CREATE OR REPLACE FUNCTION public.host_debt(g text, e uuid, u uuid, on_ boolean)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare pr int;
begin
  if not can_grant_premium() then raise exception 'only tivishka'; end if;
  if g = 'mafia' then select price into pr from events where id = e;
  elsif g in ('volley', 'foot', 'bunker', 'pool') then select price into pr from sport_events where id = e and sport = g;
  else raise exception 'bad game'; end if;
  if pr is null or pr <= 0 then raise exception 'no price'; end if;
  if on_ then
    if not exists (select 1 from wallet_tx where user_id = u and event_id = e and purpose = 'debt') then
      insert into wallet_tx (user_id, amount, method, game, event_id, status, purpose, note, created_by, decided_by, decided_at)
      values (u, -pr, 'adjust', g, e, 'confirmed', 'debt', 'Долг за игру', auth.uid(), auth.uid(), now());
    end if;
  else
    delete from wallet_tx where user_id = u and event_id = e and purpose = 'debt';
  end if;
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
  elsif g in ('volley', 'foot', 'bunker', 'pool') then
    if not can_sport_host(g) then raise exception 'hosts only'; end if;
    if not exists (select 1 from sport_events where id = e and sport = g) then raise exception 'no date'; end if;
    if on_ then insert into sport_signups (event_id, user_id, role) values (e, u, 'player') on conflict do nothing;
    else delete from sport_signups where event_id = e and user_id = u; end if;
  else raise exception 'bad game'; end if;
end $function$;

CREATE OR REPLACE FUNCTION public.pay_decide(tx uuid, ok boolean)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r wallet_tx;
begin
  select * into r from wallet_tx where id = tx and status = 'pending';
  if not found then return; end if;
  if r.purpose = 'gamepay' then
    if not (can_grant_premium() or (r.game = 'mafia' and can_host()) or (r.game in ('volley', 'foot', 'bunker', 'pool') and can_sport_host(r.game))) then raise exception 'hosts only'; end if;
    if r.user_id = auth.uid() and not can_grant_premium() then raise exception 'not your own'; end if;
  elsif not can_grant_premium() then raise exception 'only tivishka';
  end if;
  update wallet_tx set status = case when ok then 'confirmed' else 'rejected' end, decided_by = auth.uid(), decided_at = now() where id = tx;
  if ok and r.purpose = 'premium' then perform premium_extend(r.user_id); end if;
end $function$;

CREATE OR REPLACE FUNCTION public.pay_receive(u uuid, amount integer, m text DEFAULT 'cash'::text, e uuid DEFAULT NULL::uuid, g text DEFAULT NULL::text)
 RETURNS uuid
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare rid uuid;
begin
  if m not in ('qr', 'cash') or amount is null or amount < 1 or amount > 100000 then raise exception 'bad payment'; end if;
  if e is null then
    if not can_grant_premium() then raise exception 'only tivishka'; end if;
    insert into wallet_tx (user_id, amount, method, status, purpose, created_by, decided_by, decided_at)
    values (u, amount, m, 'confirmed', 'topup', auth.uid(), auth.uid(), now()) returning id into rid;
  else
    if not (can_grant_premium() or (g = 'mafia' and can_host()) or (g in ('volley', 'foot', 'bunker', 'pool') and can_sport_host(g))) then raise exception 'hosts only'; end if;
    if u = auth.uid() and not can_grant_premium() then raise exception 'not your own'; end if;
    insert into wallet_tx (user_id, amount, method, game, event_id, status, purpose, created_by, decided_by, decided_at)
    values (u, amount, m, g, e, 'confirmed', 'gamepay', auth.uid(), auth.uid(), now()) returning id into rid;
  end if;
  return rid;
end $function$;

CREATE OR REPLACE FUNCTION public.pay_request(amount integer, m text, e uuid DEFAULT NULL::uuid, g text DEFAULT NULL::text)
 RETURNS uuid
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare id_ uuid; pur text := case when e is null then 'topup' else 'gamepay' end;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if m not in ('qr', 'cash') then raise exception 'bad method'; end if;
  if amount is null or amount < 1 or amount > 100000 then raise exception 'bad amount'; end if;
  if g is not null and g not in ('mafia', 'volley', 'foot', 'bunker', 'pool') then raise exception 'bad game'; end if;
  select id into id_ from wallet_tx where user_id = auth.uid() and status = 'pending' and purpose = pur and event_id is not distinct from e limit 1;
  if id_ is not null then
    update wallet_tx set amount = pay_request.amount, method = m, game = coalesce(g, game), created_at = now() where id = id_;
  else
    insert into wallet_tx (user_id, amount, method, game, event_id, purpose, created_by) values (auth.uid(), amount, m, g, e, pur, auth.uid()) returning id into id_;
  end if;
  return id_;
end $function$;

CREATE OR REPLACE FUNCTION public.pay_undo(tx uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare r wallet_tx;
begin
  select * into r from wallet_tx where id = tx;
  if not found then return; end if;
  if r.purpose = 'gamepay' then
    if not (can_grant_premium() or (r.game = 'mafia' and can_host()) or (r.game in ('volley', 'foot', 'bunker', 'pool') and can_sport_host(r.game))) then raise exception 'hosts only'; end if;
  elsif not can_grant_premium() then raise exception 'only tivishka';
  end if;
  update wallet_tx set status = 'rejected', decided_by = auth.uid(), decided_at = now() where id = tx and status in ('pending', 'confirmed') and method <> 'adjust';
end $function$;

CREATE OR REPLACE FUNCTION public.set_date_host(g text, e uuid, u uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if g = 'mafia' then
    if not can_host() then raise exception 'hosts only'; end if;
    if not exists (select 1 from events where id = e) then raise exception 'no date'; end if;
    delete from signups where event_id = e and role = 'host' and user_id is distinct from u;
    if u is not null then insert into signups (event_id, user_id, role) values (e, u, 'host') on conflict (event_id, user_id) do update set role = 'host'; end if;
  elsif g in ('volley', 'foot', 'bunker', 'pool') then
    if not can_sport_host(g) then raise exception 'hosts only'; end if;
    if not exists (select 1 from sport_events where id = e and sport = g) then raise exception 'no date'; end if;
    delete from sport_signups where event_id = e and role = 'host' and user_id is distinct from u;
    if u is not null then insert into sport_signups (event_id, user_id, role) values (e, u, 'host') on conflict (event_id, user_id) do update set role = 'host'; end if;
  else raise exception 'bad game'; end if;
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
  elsif g in ('volley', 'foot', 'bunker', 'pool') then
    update sport_signups set plus = n where event_id = e and user_id = auth.uid() and role = 'player';
  else raise exception 'bad game'; end if;
  if not found then raise exception 'not signed up'; end if;
end $function$;

CREATE OR REPLACE FUNCTION public.set_sport_host(u uuid, s text, on_ boolean)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if not can_grant_premium() then raise exception 'only tivishka'; end if;
  if s not in ('volley', 'foot', 'bunker', 'pool') then raise exception 'bad sport'; end if;
  if on_ then insert into sport_hosts (sport, user_id) values (s, u) on conflict do nothing;
  else delete from sport_hosts where sport = s and user_id = u; end if;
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
    notify_kinds = coalesce((select array_agg(k) from unnest(kinds) k where k in ('mafia', 'volley', 'foot', 'bunker', 'pool', 'community')), '{}')
  where id = auth.uid();
end $function$;

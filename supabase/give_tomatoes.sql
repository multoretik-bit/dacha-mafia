-- 17.11.2026: владелец (@tivishka) выдаёт помидоры кому хочет — в настройках дачника (его профиль).
-- n > 0 — выдать, n < 0 — забрать (не ниже нуля), n = 0 — просто узнать, сколько у него сейчас. Деньги и баланс не трогаются.
create or replace function public.give_tomatoes(u uuid, n integer)
returns integer language plpgsql security definer set search_path to 'public' as $$
declare total int;
begin
  if not public.can_grant_premium() then raise exception 'only @tivishka can give tomatoes'; end if;
  if n is null or n < -1000 or n > 1000 then raise exception 'bad amount'; end if;
  if n = 0 then select tomatoes into total from profiles where id = u; return coalesce(total, 0); end if;
  update profiles set tomatoes = greatest(0, coalesce(tomatoes, 0) + n) where id = u returning tomatoes into total;
  if not found then raise exception 'no such user'; end if;
  return total;
end $$;
revoke all on function public.give_tomatoes(uuid, integer) from public, anon;
grant execute on function public.give_tomatoes(uuid, integer) to authenticated;

-- 03.12.2026: коллекция бумажных карт — дачник фотографирует настоящую карту, приложение её узнаёт.
-- БЕТА: пока пополнять может только @tivishka. Открыть всем = убрать проверку can_grant_premium() в paper_card_add
-- (и условие canGrant в pcRow, index.html; paper_cards_clear тогда удалить).
create table if not exists public.paper_cards (
  user_id uuid not null references public.profiles(id) on delete cascade,
  card text not null check (card ~ '^p[0-9]{2}-[a-z]{3}$'),
  found_at timestamptz not null default now(),
  primary key (user_id, card)
);
alter table public.paper_cards enable row level security;
drop policy if exists paper_cards_own on public.paper_cards;
create policy paper_cards_own on public.paper_cards for select to authenticated using (user_id = auth.uid());
revoke all on public.paper_cards from anon, authenticated;
grant select on public.paper_cards to authenticated;

create or replace function public.paper_card_add(c text) returns boolean
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if auth.uid() is null or not can_grant_premium() then raise exception 'beta'; end if;
  insert into paper_cards (user_id, card) values (auth.uid(), c) on conflict do nothing;
  get diagnostics n = row_count;
  return n > 0;   -- true: новая в коллекции, false: уже была
end $$;
revoke all on function public.paper_card_add(text) from public, anon;
grant execute on function public.paper_card_add(text) to authenticated;

create or replace function public.paper_cards_clear() returns void
language plpgsql security definer set search_path = public as $$
begin
  if not can_grant_premium() then raise exception 'beta'; end if;
  delete from paper_cards where user_id = auth.uid();
end $$;
revoke all on function public.paper_cards_clear() from public, anon;
grant execute on function public.paper_cards_clear() to authenticated;

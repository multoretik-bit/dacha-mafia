-- 14.12: «Я буду» на анонсе «Новый год на Пхукете · ALL STARS»
create table if not exists public.ny_going (
  user_id uuid primary key references public.profiles(id) on delete cascade default auth.uid(),
  created_at timestamptz not null default now()
);
alter table public.ny_going enable row level security;
drop policy if exists ny_going_read on public.ny_going;
create policy ny_going_read on public.ny_going for select to authenticated using (true);
drop policy if exists ny_going_add on public.ny_going;
create policy ny_going_add on public.ny_going for insert to authenticated with check (user_id = auth.uid());
drop policy if exists ny_going_del on public.ny_going;
create policy ny_going_del on public.ny_going for delete to authenticated using (user_id = auth.uid());
grant select, insert, delete on public.ny_going to authenticated;

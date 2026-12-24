-- 24.12.2026: розыгрыш LETO × DACHA (катание на e-foil для двоих). Шаги участия, список для ведущего розыгрыша, ссылки на чат и пост
create table if not exists public.giveaways (
  id text primary key, chat_url text, post_url text, ends_at timestamptz not null
);
insert into giveaways (id, ends_at) values ('efoil', '2027-01-01T00:00:00+07:00') on conflict do nothing;
create table if not exists public.giveaway_steps (
  gid text not null references giveaways(id) on delete cascade,
  user_id uuid not null references profiles(id) on delete cascade,
  k text not null check (k in ('chat', 'tgch', 'post', 'inst', 'card')),
  at timestamptz not null default now(),
  primary key (gid, user_id, k)
);
alter table public.giveaways enable row level security;
alter table public.giveaway_steps enable row level security;
revoke all on public.giveaways, public.giveaway_steps from anon, authenticated;

-- шаг «вечеринка» = отметка «Я буду» на Новый год (ny_going), отдельно не хранится
create or replace function public.giv_state(g text) returns jsonb language sql stable security definer set search_path to 'public' as $$
  select jsonb_build_object('chat_url', w.chat_url, 'post_url', w.post_url, 'ends_at', w.ends_at,
    'mine', coalesce((select jsonb_agg(s.k) from giveaway_steps s where s.gid = w.id and s.user_id = auth.uid()), '[]'::jsonb)
      || case when exists (select 1 from ny_going n where n.user_id = auth.uid()) then '["party"]'::jsonb else '[]'::jsonb end,
    'n', (select count(*) from (select s.user_id from giveaway_steps s join ny_going n on n.user_id = s.user_id where s.gid = w.id group by 1 having count(*) = 5) q))
  from giveaways w where w.id = g and auth.uid() is not null;
$$;

create or replace function public.giv_step(g text, k_ text, on_ boolean) returns void language plpgsql security definer set search_path to 'public' as $$
begin
  if auth.uid() is null or not exists (select 1 from profiles where id = auth.uid() and not coalesce(locked, false)) then raise exception 'no access'; end if;
  if not exists (select 1 from giveaways where id = g and now() < ends_at) then raise exception 'giveaway closed'; end if;
  if on_ then insert into giveaway_steps (gid, user_id, k) values (g, auth.uid(), k_) on conflict do nothing;
  else delete from giveaway_steps where gid = g and user_id = auth.uid() and k = k_; end if;
end $$;

create or replace function public.giv_list(g text) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin
  if not coalesce(can_grant_premium(), false) then raise exception 'no access'; end if;
  return (select coalesce(jsonb_agg(jsonb_build_object('id', q.user_id, 'nick', p.nick, 'tg', p.tg_username, 'n', q.n) order by q.n desc, q.at), '[]'::jsonb)
    from (select s.user_id, count(*) + (case when exists (select 1 from ny_going n where n.user_id = s.user_id) then 1 else 0 end) n, max(s.at) at from giveaway_steps s where s.gid = g group by 1) q
    join profiles p on p.id = q.user_id);
end $$;

create or replace function public.giv_links(g text, chat_ text, post_ text) returns void language plpgsql security definer set search_path to 'public' as $$
begin
  if not coalesce(can_grant_premium(), false) then raise exception 'no access'; end if;
  if coalesce(chat_, '') !~ '^(https://t\.me/[^\s"<>]+)?$' or coalesce(post_, '') !~ '^(https://t\.me/[^\s"<>]+)?$' then raise exception 'bad link'; end if;
  update giveaways set chat_url = nullif(chat_, ''), post_url = nullif(post_, '') where id = g;
end $$;

revoke all on function public.giv_state(text), public.giv_step(text, text, boolean), public.giv_list(text), public.giv_links(text, text, text) from public, anon;
grant execute on function public.giv_state(text), public.giv_step(text, text, boolean), public.giv_list(text), public.giv_links(text, text, text) to authenticated;

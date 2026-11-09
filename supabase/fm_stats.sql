-- 09.11.2026: DACHA FM: сколько людей реально слушают. Приложение засчитывает трек после 30 секунд настоящего воспроизведения.
-- Повтор того же трека тем же человеком в течение 10 минут не считается. Таблицу напрямую не читает никто, цифры видит только @tivishka.
create table if not exists fm_plays (
  id bigserial primary key,
  track text not null,
  user_id uuid not null references profiles(id) on delete cascade,
  at timestamptz not null default now()
);
create index if not exists fm_plays_recent on fm_plays (track, user_id, at desc);
alter table fm_plays enable row level security;
revoke all on fm_plays from anon, authenticated;

create or replace function fm_listen(track_ text) returns void language plpgsql security definer set search_path = public as $$
declare me_ uuid := auth.uid();
begin
  if me_ is null or track_ !~ '^[a-z0-9_-]{1,24}$' or can_grant_premium() then return; end if;   -- прослушивания @tivishka не считаются
  if exists (select 1 from fm_plays where track = track_ and user_id = me_ and at > now() - interval '10 minutes') then return; end if;
  insert into fm_plays (track, user_id) values (track_, me_);
end $$;

create or replace function fm_stats() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare res jsonb;
begin
  if not can_grant_premium() then raise exception 'only tivishka'; end if;
  with x as (select * from fm_plays where user_id not in (select id from profiles where lower(tg_username) = 'tivishka'))
  select jsonb_build_object(
    'listeners', count(distinct user_id),
    'plays', count(*),
    'today', count(distinct user_id) filter (where (at at time zone 'Asia/Bangkok')::date = (now() at time zone 'Asia/Bangkok')::date),
    'tracks', coalesce((select jsonb_object_agg(track, jsonb_build_array(l, p)) from (select track, count(distinct user_id) l, count(*) p from x group by 1) z), '{}'::jsonb)
  ) into res from x;
  return res;
end $$;

revoke all on function fm_listen(text), fm_stats() from public, anon;
grant execute on function fm_listen(text), fm_stats() to authenticated;

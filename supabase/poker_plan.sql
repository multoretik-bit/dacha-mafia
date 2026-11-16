-- 16.11.2026: «Ривер» собирается заранее.
-- Стол на время: приглашённые отвечают «приду / не смогу» (poker_rsvp), стол сам НЕ стартует, когда сел второй;
-- раздачу начинает тот, кто собрал стол (game_start), или его приложение само в назначенное время.
-- Чат стола (game_say / game_chat) работает уже в лобби — он открыт всем, кого позвали.
-- Новые функции; существующие функции игр не меняются.

create or replace function public.poker_plan(g uuid, at_ timestamptz)
returns void language plpgsql security definer set search_path to 'public' as $$
declare r world_games;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'poker' or r.status <> 'invite' or r.a <> auth.uid() then raise exception 'not your game'; end if;
  if at_ is not null and (at_ < now() - interval '1 hour' or at_ > now() + interval '8 days') then raise exception 'bad time'; end if;
  update world_games set opts = coalesce(opts, '{}'::jsonb) || jsonb_build_object('plan', true, 'at', at_), ver = ver + 1, updated_at = now() where id = g;
end $$;

create or replace function public.poker_rsvp(g uuid, ok boolean)
returns void language plpgsql security definer set search_path to 'public' as $$
declare r world_games; me_ uuid := auth.uid(); s text;
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind <> 'poker' or r.status <> 'invite' or coalesce((r.opts->>'plan')::boolean, false) = false then raise exception 'not your invite'; end if;
  s := coalesce(r.lobby->>me_::text, '');
  if me_ = r.a or s not in ('invited', 'in', 'declined') then raise exception 'not your invite'; end if;
  update world_games set lobby = lobby || jsonb_build_object(me_::text, case when ok then 'in' else 'declined' end), ver = ver + 1, updated_at = now() where id = g;
end $$;

revoke all on function public.poker_plan(uuid, timestamptz) from public, anon;
revoke all on function public.poker_rsvp(uuid, boolean) from public, anon;
grant execute on function public.poker_plan(uuid, timestamptz) to authenticated;
grant execute on function public.poker_rsvp(uuid, boolean) to authenticated;

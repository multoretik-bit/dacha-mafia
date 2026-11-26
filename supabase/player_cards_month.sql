-- 27.11.2026: какие карты выпадали игроку за последние 30 дней (только доигранные игры) — для личного рейтинга.
-- n / m — сколько было за столом и сколько из них мафии: по ним видно, сколько мафий «честно» ожидалось.
create or replace function public.player_cards_month(p uuid)
returns table (game_id uuid, played_at timestamptz, role_id text, role_name text, team text, role_art text, won boolean, n int, m int)
language sql stable security definer set search_path to 'public' as $$
  select g.id, g.created_at, s.role_id, s.role_name, s.team, s.role_art, g.winner = s.team,
    (select count(*) from seats x where x.game_id = g.id)::int,
    (select count(*) from seats x where x.game_id = g.id and x.team = 'mafia')::int
  from seats s join games g on g.id = s.game_id
  where s.user_id = p and g.status = 'finished' and g.created_at > now() - interval '30 days'
  order by g.created_at desc
$$;
revoke all on function public.player_cards_month(uuid) from public, anon;
grant execute on function public.player_cards_month(uuid) to authenticated;

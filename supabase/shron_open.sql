-- 08.11.2026: «Я игрок» в Бункерных: игрок не вводит код, а видит открытые столы и садится за них сам.
-- Только чтение: id стола, код (им садится sh_join), ведущий, сколько сидит и не выходил ли отсюда сам игрок.
-- Старые брошенные столы (без движения дольше 90 минут) не показываются.
create or replace function sh_open_tables() returns table(id uuid, code text, host uuid, n int, declined boolean)
language sql stable security definer set search_path = public as $$
  select w.id, w.state->>'code', coalesce((w.state->>'host')::uuid, w.a),
    (select count(*)::int from jsonb_each_text(w.lobby) x where x.value = 'in'),
    coalesce(w.lobby->>auth.uid()::text = 'declined', false)
  from world_games w
  where has_world() and w.kind = 'shron' and w.status = 'invite' and w.updated_at > now() - interval '90 minutes'
  order by w.updated_at desc limit 10
$$;
revoke all on function sh_open_tables() from public, anon;
grant execute on function sh_open_tables() to authenticated;

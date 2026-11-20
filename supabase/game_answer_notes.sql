-- 20.11.2026: бот пишет тому, кто звал в игру, когда приглашение приняли. Таблица — чтобы не написать дважды (только функция tg).
create table if not exists public.game_answer_notes (
  game_id uuid not null,
  user_id uuid not null,
  at timestamptz not null default now(),
  primary key (game_id, user_id)
);
alter table public.game_answer_notes enable row level security;
revoke all on public.game_answer_notes from anon, authenticated, public;

-- 14.11.2026 the third foul could not remove a player: seats.died_how only allowed night / vote / host,
-- the host console writes 'fouls'. The check is widened; nothing else changes.
alter table public.seats drop constraint if exists seats_died_how_check;
alter table public.seats add constraint seats_died_how_check check (died_how in ('night', 'vote', 'host', 'fouls'));
select pg_get_constraintdef(c.oid) def from pg_constraint c where c.conrelid = 'public.seats'::regclass and c.conname = 'seats_died_how_check';

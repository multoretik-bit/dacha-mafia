-- 22.12.2026: общий чат дачников (текст) и доступ к голосовой комнате «dvoice»
create table if not exists chat_msgs (
  id bigint generated always as identity primary key,
  user_id uuid not null references profiles(id) on delete cascade,
  body text not null check (char_length(body) between 1 and 300),
  created_at timestamptz not null default now()
);
create index if not exists chat_msgs_user on chat_msgs (user_id, created_at desc);
alter table chat_msgs enable row level security;
drop policy if exists chat_read on chat_msgs;
create policy chat_read on chat_msgs for select to authenticated using (has_world());
revoke all on chat_msgs from anon, authenticated;
grant select on chat_msgs to authenticated;

create or replace function chat_say(t text) returns bigint language plpgsql security definer set search_path to 'public' as $$
declare b text := left(regexp_replace(trim(coalesce(t, '')), '\s+', ' ', 'g'), 300); r bigint;
begin
  if not has_world() then raise exception 'no access'; end if;
  if b = '' then raise exception 'empty'; end if;
  perform pg_advisory_xact_lock(hashtext('chat' || auth.uid()::text));
  if (select count(*) from chat_msgs where user_id = auth.uid() and created_at > now() - interval '1 minute') >= 15 then raise exception 'too fast'; end if;
  insert into chat_msgs (user_id, body) values (auth.uid(), b) returning id into r;
  if r % 50 = 0 then delete from chat_msgs where created_at < now() - interval '60 days'; end if;
  return r;
end $$;

-- своё убирает автор, любое — владелец
create or replace function chat_del(m bigint) returns boolean language plpgsql security definer set search_path to 'public' as $$
begin
  delete from chat_msgs where id = m and (user_id = auth.uid() or can_grant_premium());
  return found;
end $$;
revoke all on function chat_say(text), chat_del(bigint) from public, anon;
grant execute on function chat_say(text), chat_del(bigint) to authenticated;

do $$ begin
  if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'chat_msgs') then alter publication supabase_realtime add table chat_msgs; end if;
end $$;

-- голос: соединения договариваются через закрытый канал, посторонние в него не попадают
drop policy if exists dvoice_read on realtime.messages;
create policy dvoice_read on realtime.messages for select to authenticated using (realtime.topic() = 'dvoice' and public.has_world());
drop policy if exists dvoice_write on realtime.messages;
create policy dvoice_write on realtime.messages for insert to authenticated with check (realtime.topic() = 'dvoice' and public.has_world());

-- 14.12: монеты в приложении — живое обновление баланса и отметка «бот уже написал»
alter table public.coin_tx add column if not exists notified_at timestamptz;
do $$ begin
  if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'coin_tx') then
    alter publication supabase_realtime add table public.coin_tx;
  end if;
end $$;
-- касса Дачи больше не нужна в живом обновлении
do $$ begin
  if exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'fund_tx') then
    alter publication supabase_realtime drop table public.fund_tx;
  end if;
end $$;

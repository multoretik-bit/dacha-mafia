-- 24.11.2026: раз в минуту — сгоревшие приглашения в игры (invite_expiry.sql) и уборка сообщений бота.
-- Ключ для вызова функции tg лежит только в базе (app_secrets), в коде его нет.
create extension if not exists pg_cron;
create extension if not exists pg_net;
insert into public.app_secrets (name, value) values ('cron_key', md5(random()::text || clock_timestamp()::text) || md5(random()::text))
  on conflict (name) do nothing;
select cron.unschedule(jobid) from cron.job where jobname = 'dacha-invites';
select cron.schedule('dacha-invites', '* * * * *', $job$
  select public.invites_sweep();
  select net.http_post(url := 'https://uiaxlwlllrbulirhtdlo.supabase.co/functions/v1/tg',
    headers := '{"Content-Type": "application/json"}'::jsonb,
    body := jsonb_build_object('action', 'invite_cleanup', 'key', (select value from public.app_secrets where name = 'cron_key')));
$job$);

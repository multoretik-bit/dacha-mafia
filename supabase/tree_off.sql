-- 01.01.2027: ёлка желаний и «Новый год на Даче» убраны навсегда (слово владельца)
-- Ивент закрыт штатно (status = removed): записи людей и их опыт за него остаются.
begin;
select cron.unschedule('dacha-tree-open');
update app_flags set on_ = false where key = 'tree';
update cevents set status = 'removed' where id = '2043683c-798f-4d92-9bed-b27331079c76';
drop trigger if exists ny_merge on public.ny_going;
drop trigger if exists ny_merge_in on public.csignups;
drop trigger if exists ny_merge_out on public.csignups;
drop function if exists public.ny_merge();
-- новости больше не рассказывают про игрушки на ёлке
do $$ declare d text := pg_get_functiondef('public.so_pulse(date,date)'::regprocedure); a int; b int; begin
  a := position('    union all select jsonb_build_object(''k'', ''toy''' in d); b := position('    union all select jsonb_build_object(''k'', ''tom''' in d);
  if a = 0 or b <= a then raise exception 'so_pulse: не нашёл кусок про ёлку'; end if;
  execute left(d, a - 1) || substr(d, b);
end $$;
-- к игрушкам и пожеланиям из приложения больше не попасть
revoke all on public.tree_toys, public.tree_gifts from anon, authenticated;
do $$ declare f regprocedure; begin
  for f in select p.oid::regprocedure from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.proname like 'tree\_%' loop
    execute format('revoke execute on function %s from public, anon, authenticated', f);
  end loop;
end $$;
commit;

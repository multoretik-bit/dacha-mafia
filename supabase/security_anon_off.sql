-- 14.11.2026 Nothing is available without logging in through Telegram.
-- Before: a visitor with the page's public key (no login) could read the sport sign-ups / results (ids only, no names),
-- places, community sign-ups and call 71 functions (each checks auth.uid() itself, but there is no reason to expose them).
-- After: the anon role has no table rights and can execute nothing. Logged-in dachniki keep exactly what they had.
-- Re-run this file after adding new functions (a new function is executable by everybody by default).
revoke all on all tables in schema public from anon;
revoke all on all sequences in schema public from anon;
do $$
declare f record;
begin
  for f in select p.oid::regprocedure as sig, has_function_privilege('authenticated', p.oid, 'execute') as a
           from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prokind = 'f' loop
    execute format('revoke execute on function %s from public, anon', f.sig);
    if f.a then execute format('grant execute on function %s to authenticated', f.sig); end if;
    execute format('grant execute on function %s to service_role', f.sig);
  end loop;
end $$;
alter default privileges in schema public revoke all on tables from anon;
alter default privileges in schema public revoke all on sequences from anon;

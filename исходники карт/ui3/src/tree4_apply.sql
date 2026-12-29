begin;
create or replace function public.tree_open_at() returns timestamptz language sql immutable as $$ select '2027-01-01 00:00:00+07'::timestamptz $$;
create or replace function public.tree_scale(n bigint) returns double precision language sql immutable as $$ select greatest(0.2, least(1, 45.0 / greatest(n, 1)))::double precision $$;
create or replace function public.tree_hang(kind_ text, size_ int, c1_ text, c2_ text, pat_ text, x_ real, y_ real, id_ uuid default null) returns uuid
language plpgsql security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); r_ real := case size_ when 1 then 10 when 2 then 13 else 16 end; out_ uuid; k_ double precision;
begin
  if not tree_on() then raise exception 'closed'; end if;
  if now() >= tree_close_at() then raise exception 'too late'; end if;
  if not tree_inside(x_, y_) then raise exception 'not on tree'; end if;
  perform pg_advisory_xact_lock(hashtext('tree'));
  if id_ is not null and not exists (select 1 from tree_toys where id = id_ and user_id = me_) then raise exception 'not yours'; end if;
  if id_ is null and exists (select 1 from tree_toys where user_id = me_) then raise exception 'three max'; end if;   -- одна игрушка на человека
  select tree_scale(count(*) + case when id_ is null then 1 else 0 end) into k_ from tree_toys;
  if exists (select 1 from tree_toys t where t.id is distinct from id_
      and sqrt(power(t.x - x_, 2) + power(t.y - y_, 2)) < 0.8 * k_ * (r_ + case t.size when 1 then 10 when 2 then 13 else 16 end)) then raise exception 'busy place'; end if;
  if id_ is null then
    insert into tree_toys (user_id, kind, size, c1, c2, pat, x, y) values (me_, kind_, size_, c1_, c2_, pat_, x_, y_) returning id into out_;
  else
    update tree_toys set kind = kind_, size = size_, c1 = c1_, c2 = c2_, pat = pat_, x = x_, y = y_, moved_at = now() where id = id_ returning id into out_;
  end if;
  return out_;
end $$;
revoke execute on function public.tree_scale(bigint) from public, anon;
grant execute on function public.tree_scale(bigint) to authenticated, service_role;
select cron.alter_job((select jobid from cron.job where jobname='dacha-tree-open'), schedule := '0 17 31 12 *');
commit;
select tree_open_at() at time zone 'Asia/Bangkok' o,(select schedule from cron.job where jobname='dacha-tree-open') c;

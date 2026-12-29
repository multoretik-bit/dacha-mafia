begin;
create or replace function public.tree_inside(x real, y real) returns boolean language sql immutable as $$
  with p(i, py, pw) as (values (1, 113.6, 30.4), (2, 135.8, 59.9), (3, 158.1, 52.2), (4, 180.4, 64.5), (5, 202.6, 93.5), (6, 224.9, 72.9), (7, 247.2, 86.0), (8, 269.4, 116.9), (9, 291.7, 105.1), (10, 314.0, 95.4), (11, 336.2, 97.1), (12, 358.5, 129.9), (13, 380.8, 110.0), (14, 403.0, 123.9), (15, 425.3, 169.0), (16, 447.6, 162.4), (17, 469.8, 139.4))
  select coalesce((select abs(x - 199.5) <= a.pw + (b.pw - a.pw) * (y - a.py) / (b.py - a.py) from p a join p b on b.i = a.i + 1 where y >= a.py and y <= b.py order by a.i limit 1), false)
$$;
create or replace function public.tree_hang(kind_ text, size_ int, c1_ text, c2_ text, pat_ text, x_ real, y_ real, id_ uuid default null) returns uuid
language plpgsql security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); r_ real := case size_ when 1 then 10 when 2 then 13 else 16 end; out_ uuid;
begin
  if not tree_on() then raise exception 'closed'; end if;
  if now() >= tree_close_at() then raise exception 'too late'; end if;
  if not tree_inside(x_, y_) then raise exception 'not on tree'; end if;
  perform pg_advisory_xact_lock(hashtext('tree'));
  if id_ is not null and not exists (select 1 from tree_toys where id = id_ and user_id = me_) then raise exception 'not yours'; end if;
  if id_ is null and exists (select 1 from tree_toys where user_id = me_) then raise exception 'three max'; end if;   -- одна игрушка на человека
  if exists (select 1 from tree_toys t where t.id is distinct from id_
      and sqrt(power(t.x - x_, 2) + power(t.y - y_, 2)) < 0.8 * (r_ + case t.size when 1 then 10 when 2 then 13 else 16 end)) then raise exception 'busy place'; end if;
  if id_ is null then
    insert into tree_toys (user_id, kind, size, c1, c2, pat, x, y) values (me_, kind_, size_, c1_, c2_, pat_, x_, y_) returning id into out_;
  else
    update tree_toys set kind = kind_, size = size_, c1 = c1_, c2 = c2_, pat = pat_, x = x_, y = y_, moved_at = now() where id = id_ returning id into out_;
  end if;
  return out_;
end $$;
update public.tree_toys set x = 199.5 where not public.tree_inside(x, y);
select id, x, y, public.tree_inside(x,y) ok, has_function_privilege('anon','public.tree_hang(text,int,text,text,text,real,real,uuid)','execute') an from public.tree_toys;
commit;

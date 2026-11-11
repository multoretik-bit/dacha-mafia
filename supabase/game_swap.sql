-- 11.11.2026: кто не сел за стол — хозяин стола зовёт вместо него другого (или просто убирает), место освобождается.
-- Убрать можно только того, кто ещё не сел (lobby = invited / declined). Кто за столом — остаётся.
create or replace function game_swap(g uuid, out_ uuid, in_ uuid) returns void language plpgsql security definer set search_path = public as $$
declare r world_games; lb jsonb; ps uuid[]; me_ uuid := auth.uid();
begin
  select * into r from world_games where id = g for update;
  if not found or r.kind not in ('durak', 'poker', 'magnat') or not (r.status = 'invite' or (r.status = 'active' and r.kind = 'poker')) then raise exception 'not your game'; end if;
  if not (r.a = me_ or (r.kind = 'poker' and coalesce(r.lobby->>me_::text, '') = 'in')) then raise exception 'not your game'; end if;
  if out_ is null or out_ = r.a or coalesce(r.lobby->>out_::text, 'invited') not in ('invited', 'declined') then raise exception 'already seated'; end if;
  lb := r.lobby - out_::text; ps := array_remove(r.players, out_);
  if in_ is not null then
    if (in_ = any(ps) and coalesce(lb->>in_::text, '') <> 'declined') or not exists (select 1 from profiles where id = in_ and tg_id is not null) then raise exception 'cannot invite'; end if;
    if not in_ = any(ps) then
      -- the newcomer takes the same place in the circle
      ps := array(select case when p = out_ then in_ else p end from unnest(r.players) with ordinality t(p, i) order by i);
    end if;
    lb := lb || jsonb_build_object(in_::text, 'invited');
  end if;
  if array_length(ps, 1) > (case when r.kind = 'magnat' then 6 else 8 end) then raise exception 'too many players'; end if;
  update world_games set players = ps, lobby = lb, ver = ver + 1 where id = g;
end $$;
revoke all on function game_swap(uuid, uuid, uuid) from public, anon;
grant execute on function game_swap(uuid, uuid, uuid) to authenticated;

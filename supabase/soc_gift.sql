-- 30.12.2026 (вечер): «Подарить» на страничке дачника. Монеты уходят прежней coin_send, вещь — so_gift: она целиком переезжает от меня к другому дачнику.
-- Подарок пишется в историю монет обоих нулевой суммой с названием вещи: баланс не меняется, а видно, кто, кому и что подарил.

-- что из моего подарить этому дачнику нельзя: has — такое у него уже есть, lent — вещь сейчас отдана покататься. Чужие вещи, которых нет у меня, не раскрываются
create or replace function so_gift_no(p_to uuid) returns jsonb language plpgsql stable security definer set search_path to 'public' as $$
begin
  if not so_on() then raise exception 'closed'; end if;
  return (select coalesce(jsonb_object_agg(item, why), '{}') from (select o.item, case
      when exists (select 1 from dw_loans l where l.owner_id = auth.uid() and l.item = o.item and l.ended_at is null and l.until_ > now()) then 'lent'
      when exists (select 1 from coin_owned x where x.user_id = p_to and x.item = o.item) or (o.item like 'veh\_%' and dw_has(p_to, o.item)) then 'has' end why
    from coin_owned o where o.user_id = auth.uid()) q where why is not null);
end $$;

create or replace function so_gift(p_to uuid, p_item text, p_note text default null) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare me_ uuid := auth.uid(); n_ text := nullif(left(trim(coalesce(p_note, '')), 80), ''); k text := split_part(coalesce(p_item, ''), '_', 1); rid uuid;
begin
  if not so_on() then raise exception 'closed'; end if;
  if p_to is null or p_to = me_ or not dw_can_get(p_to) then raise exception 'bad receiver'; end if;
  if k not in ('veh', 'frame', 'title', 'cover', 'phone') then raise exception 'bad item'; end if;
  -- обложки видны только в новой Даче: пока она открыта не всем, подаренную обложку человек бы не увидел
  if k = 'cover' and not coalesce((select on_ from app_flags where key = 'soc'), false) then raise exception 'later'; end if;
  if k = 'veh' then perform dw_give(gen_random_uuid(), p_to, p_item, 1);
  else
    perform dw_lock2(me_, p_to);
    if exists (select 1 from coin_owned where user_id = p_to and item = p_item) then raise exception 'has'; end if;
    if (select count(*) from coin_tx where user_id = me_ and kind = 'gift_out' and amount = 0 and created_at > now() - interval '1 day') >= 50 then raise exception 'limit'; end if;
    delete from coin_owned where user_id = me_ and item = p_item;
    if not found then raise exception 'not owned'; end if;
    insert into coin_owned (user_id, item) values (p_to, p_item);
    -- подаренное снимается с того, кто подарил
    update profiles set coin_frame = case when coin_frame = p_item then null else coin_frame end, coin_title = case when coin_title = p_item then null else coin_title end,
      coin_phone = case when coin_phone = p_item then null else coin_phone end where id = me_ and p_item in (coin_frame, coin_title, coin_phone);
    update so_wear set cover = null, updated_at = now() where user_id = me_ and cover = p_item;
  end if;
  insert into coin_tx (user_id, amount, kind, peer_id, item, note) values (me_, 0, 'gift_out', p_to, p_item, n_);
  insert into coin_tx (user_id, amount, kind, peer_id, item, note) values (p_to, 0, 'gift_in', me_, p_item, n_) returning id into rid;
  return jsonb_build_object('tx', rid, 'my', coin_my(null));
end $$;
revoke all on function so_gift_no(uuid), so_gift(uuid, text, text) from public, anon, authenticated;
grant execute on function so_gift_no(uuid), so_gift(uuid, text, text) to authenticated;

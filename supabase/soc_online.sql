-- 30.12.2026: «Ты онлайн». Человек сам включает показ себя на планете: только город (точка грубая) или точное место. Видно, пока открыто приложение: отметка живёт 2,5 минуты.
create table if not exists so_online (user_id uuid primary key references profiles(id) on delete cascade, on_ boolean not null default false, mode text not null default 'city' check (mode in ('city', 'spot')),
  n text, cc text, la double precision, ln double precision, seen_at timestamptz);
alter table so_online enable row level security; revoke all on so_online from public, anon, authenticated;

-- p_do: 'look' только посмотреть, 'on' я здесь (и продлить), 'bye' приложение свернули (настройка остаётся), 'off' выключить
drop function if exists so_here(text, text, text, text, double precision, double precision);
create or replace function so_here(p_do text, p_mode text default null, p_n text default null, p_cc text default null, p_la double precision default null, p_ln double precision default null, p_k text default null) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare u uuid := auth.uid(); x so_online; md text := case when p_mode in ('city', 'spot') then p_mode end; k int;
begin
  if not so_on() then raise exception 'closed'; end if;
  if p_la is not null and (p_ln is null or p_la not between -85 and 85 or p_ln not between -180 and 180) then raise exception 'bad place'; end if;
  if p_do = 'on' then
    select * into x from so_online where user_id = u; md := coalesce(md, x.mode, 'city'); k := case md when 'spot' then 5 else 1 end;
    if p_la is null and (x.la is null or x.mode is distinct from md) then raise exception 'check: выбери город'; end if;
    insert into so_online as o (user_id, on_, mode, n, cc, la, ln, seen_at) values (u, true, md, left(regexp_replace(btrim(coalesce(p_n, '')), '[<>]', '', 'g'), 60), case when p_cc ~ '^[A-Z]{2}$' then p_cc end, round(p_la::numeric, k), round(p_ln::numeric, k), now())
    on conflict (user_id) do update set on_ = true, mode = excluded.mode, seen_at = now(), n = case when p_la is null then o.n else excluded.n end, cc = case when p_la is null then o.cc else excluded.cc end, la = coalesce(excluded.la, o.la), ln = case when excluded.la is null then o.ln else excluded.ln end;
  elsif p_do in ('off', 'bye') then
    -- точное место стираем сразу, грубый город помним, чтобы не спрашивать снова
    update so_online set on_ = case when p_do = 'off' then false else on_ end, seen_at = null, la = case when mode = 'spot' then null else la end, ln = case when mode = 'spot' then null else ln end where user_id = u;
  end if;
  -- дача, в которой человек сейчас: её определил телефон. 'out' — вне дач
  if p_do = 'on' and (so_dacha_ok(p_k) or p_k = 'out') then insert into so_dacha (user_id, dacha) values (u, p_k) on conflict (user_id) do update set dacha = excluded.dacha, updated_at = now() where so_dacha.dacha is distinct from excluded.dacha; end if;
  -- один выключатель на всё: на старой карте человек виден так же, как здесь. Точное место — только пока он сам его показывает
  if p_do = 'on' and md = 'spot' then if p_la is not null then update world_presence set lat = p_la, lng = p_ln, visible = true, pos_at = now(), updated_at = now() where user_id = u; end if;
  elsif p_do in ('on', 'off', 'bye') then update world_presence set visible = false, lat = null, lng = null where user_id = u and visible; end if;
  -- у кого связь пропала, точное место тоже не храним
  update so_online set la = null, ln = null where mode = 'spot' and la is not null and seen_at < now() - interval '10 minutes';
  return jsonb_build_object('me', (select jsonb_build_object('on', on_, 'mode', mode, 'n', n, 'cc', cc, 'la', la, 'ln', ln) from so_online where user_id = u),
    'list', (select coalesce(jsonb_agg(jsonb_build_object('u', o.user_id, 'n', o.n, 'cc', o.cc, 'la', o.la, 'ln', o.ln, 'x', o.mode = 'spot') order by o.seen_at desc), '[]') from so_online o join profiles p on p.id = o.user_id
      where o.on_ and o.la is not null and o.seen_at > now() - interval '150 seconds' and not coalesce(p.locked, false)));
end $$;
revoke all on function so_here(text, text, text, text, double precision, double precision, text) from public, anon, authenticated;
grant execute on function so_here(text, text, text, text, double precision, double precision, text) to authenticated;

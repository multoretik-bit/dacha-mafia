-- когда новая Дача открыта всем, прежний приз первой тройке не платится: его заменяет so_month_prizes (обе таблицы, первые десять мест)
do $$ declare d text := pg_get_functiondef('public.coin_month_prizes(date)'::regprocedure); a text := E'  m := date_trunc(''month'', m)::date;\n'; begin
  if position('so_opened' in d) > 0 then return; end if;
  if position(a in d) = 0 then raise exception 'no anchor'; end if;
  execute replace(d, a, a || E'  if coalesce((select on_ from app_flags where key = ''soc''), false) and exists (select 1 from so_opened where date_trunc(''month'', at at time zone ''Asia/Bangkok'')::date <= m) then return 0; end if;\n');
end $$;

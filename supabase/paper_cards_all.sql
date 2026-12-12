-- 12.12.2026: сканер бумажных карт открыт всем (было: только @tivishka). Очистка коллекции (paper_cards_clear) по-прежнему только владельцу.
CREATE OR REPLACE FUNCTION public.paper_card_add(c text)
 RETURNS boolean
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare n int;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if c is null or c !~ '^p[0-9]{2}-[a-z0-9-]{1,40}$' then raise exception 'bad card'; end if;
  insert into paper_cards (user_id, card) values (auth.uid(), c) on conflict do nothing;
  get diagnostics n = row_count;
  return n > 0;   -- true: новая в коллекции, false: уже была
end $function$;

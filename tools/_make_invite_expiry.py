# 24.11: собирает supabase/invite_expiry.sql — текущие версии game_answer / game_add (из базы) и game_swap (из sea2.sql) + сгорание приглашений
import io, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def live(name):
    q = "select pg_get_functiondef(p.oid) d from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.proname = '%s'" % name
    out = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "db.py"), "sql", q], capture_output=True, text=True, encoding="utf-8").stdout
    return json.loads(out)[0]["d"].rstrip() + ";"

def from_file(src, name):
    a = src.index("CREATE OR REPLACE FUNCTION public.%s(" % name)
    b = src.index("$function$", src.index("AS $function$", a) + 14) + len("$function$")
    return src[a:b] + ";"

def rep(s, a, b):
    assert s.count(a) == 1, (a[:90], s.count(a))
    return s.replace(a, b)

ans, add = live("game_answer"), live("game_add")
swap = from_file(io.open(ROOT / "supabase" / "sea2.sql", encoding="utf-8").read(), "game_swap")

ans = rep(ans, "  if not found then raise exception 'not your invite'; end if;\n",
    "  if not found then raise exception 'not your invite'; end if;\n"
    "  -- 24.11: на приглашение отвечают 10 минут — потом оно сгорает (и бот убирает своё сообщение)\n"
    "  if ok and not invite_live(r, me_) and (coalesce(r.lobby->>me_::text, '') in ('invited', 'expired')\n"
    "     or (r.kind in ('chess', 'checkers', 'sea') and r.status in ('invite', 'declined') and r.b = me_)) then raise exception 'expired'; end if;\n")
add = rep(add, "(u = any(ps) and coalesce(lb->>u::text, '') <> 'declined')", "(u = any(ps) and coalesce(lb->>u::text, '') not in ('declined', 'expired'))")
swap = rep(swap, "coalesce(r.lobby->>out_::text, 'invited') not in ('invited', 'declined')", "coalesce(r.lobby->>out_::text, 'invited') not in ('invited', 'declined', 'expired')")
swap = rep(swap, "(in_ = any(ps) and coalesce(lb->>in_::text, '') <> 'declined')", "(in_ = any(ps) and coalesce(lb->>in_::text, '') not in ('declined', 'expired'))")

head = (ROOT / "tools" / "_invite_expiry_head.sql").read_text(encoding="utf-8")
out = head + "\n-- ---------- текущие версии из базы + 'expired' ----------\n" + ans + "\n\n" + add + "\n\n" + swap + "\n"
io.open(ROOT / "supabase" / "invite_expiry.sql", "w", encoding="utf-8", newline="\n").write(out)
print("ok", len(out))

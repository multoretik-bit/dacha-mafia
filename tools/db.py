"""DACHA: база и функция бота через Supabase Management API (ключ лежит в проекте, а не во временной папке).
  py -X utf8 tools/db.py sql "select 1"         запрос, ответ JSON
  py -X utf8 tools/db.py file supabase/x.sql    выполнить файл
  py -X utf8 tools/db.py gate                   идёт ли игра: код 0 = можно выкладывать, 1 = идёт игра
  py -X utf8 tools/db.py deploy-tg              выложить функцию tg (index.ts + widgets.ts)
Ключ: .secrets/supabase_token.txt — Supabase → аватарка → Account preferences → Access Tokens → Generate new token.
"""
import json, sys, uuid, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = "uiaxlwlllrbulirhtdlo"
TOKEN_FILE = ROOT / ".secrets" / "supabase_token.txt"


def token():
    if not TOKEN_FILE.exists():
        sys.exit(f"нет ключа: положи его в {TOKEN_FILE}")
    return TOKEN_FILE.read_text(encoding="utf-8").strip()


def call(method, path, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(f"https://api.supabase.com/v1/projects/{REF}{path}", data=data, method=method,
                                 headers={"Authorization": "Bearer " + token(), "Content-Type": ctype, "User-Agent": "dacha-tools"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def sql(q):
    code, out = call("POST", "/database/query", {"query": q})
    if code >= 300:
        sys.exit(f"ошибка {code}: {out}")
    return out


def gate():
    """Перед любой выкладкой: не идёт ли партия (онлайн-игры, Бункерные, живая мафия)."""
    r = sql("select (select count(*) from world_games where status = 'active') world, (select count(*) from games where status = 'live') mafia")[0]
    busy = int(r["world"]) + int(r["mafia"])
    print(json.dumps(r), "— ИДЁТ ИГРА, не выкладываю" if busy else "— игр нет, можно")
    return 0 if not busy else 1


def deploy_tg():
    d = ROOT / "supabase" / "functions" / "tg"
    b = uuid.uuid4().hex
    parts = [(f'--{b}\r\nContent-Disposition: form-data; name="metadata"\r\nContent-Type: application/json\r\n\r\n'
              + json.dumps({"entrypoint_path": "index.ts", "name": "tg", "verify_jwt": False}) + "\r\n").encode()]
    for name in ("index.ts", "widgets.ts"):
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: application/typescript\r\n\r\n'.encode()
                     + (d / name).read_bytes() + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    code, out = call("POST", "/functions/deploy?slug=tg", raw=b"".join(parts), ctype=f"multipart/form-data; boundary={b}")
    print(code, out if code >= 300 else {k: out.get(k) for k in ("slug", "version", "status")})
    return 0 if code < 300 else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "sql":
        print(json.dumps(sql(sys.argv[2]), ensure_ascii=False, default=str))
    elif cmd == "file":
        print(json.dumps(sql((ROOT / sys.argv[2]).read_text(encoding="utf-8")), ensure_ascii=False, default=str))
    elif cmd == "gate":
        sys.exit(gate())
    elif cmd == "deploy-tg":
        sys.exit(deploy_tg())
    else:
        print(__doc__)

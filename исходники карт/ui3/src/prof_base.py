import io, json, sys
from playwright.sync_api import sync_playwright
SP = r"C:/Users/ТИВИЩКА/AppData/Local/Temp/claude/facca66202fec819/b836e148-f081-4d9c-abbd-5d050e98396e/scratchpad"
def build(extra=""):
    src = io.open(r"C:/Users/ТИВИЩКА/Documents/DACHA MAFIA/index.html", encoding="utf-8").read()
    assert src.count("  start();\n})();") == 1
    src = src.replace("  start();\n})();", "  window.__t = { coinApply, setMe: (m) => { me = m; }, setPeople: (p) => { people = p; }, sb, go, coinFrames, coinTitles, S: () => S, setGrant: (g) => { canGrant = g; }, toast" + extra + " };\n  start();\n})();")
    src = src.replace("<head>", '<head><base href="file:///C:/Users/ТИВИЩКА/Documents/DACHA MAFIA/"><script>window.WebSocket=class{constructor(){this.readyState=3}send(){}close(){}addEventListener(){}removeEventListener(){}}</script>', 1)
    io.open(SP + "/harness.html", "w", encoding="utf-8").write(src)
PEOPLE = [{"id": f"u{i+1}", "nick": n, "tg_username": u, "tg_photo": None, "games": 24 - i, "wins": 11 - i, "hosted": 0, "is_host": False} for i, (n, u) in enumerate([("Тигран", "tigran"), ("Матвей", "matvey"), ("Алина", "alina"), ("Рома", "roma"), ("Катя", "katya")])]
PROF = {"bio": "Люблю мафию, море и спорить до утра", "created_at": "2026-09-14T10:00:00Z", "birth_day": 14, "birth_month": 5, "birth_src": "me", "notify_all": True, "notify_kinds": [], "theme": None, "locked": False, "premium_until": None, "tomatoes": 12}
def route(r):
    q = r.request; url = q.url; one = "vnd.pgrst.object" in (q.headers.get("accept") or "")
    body = "[]"
    if "/rest/v1/profiles" in url and one: body = json.dumps(PROF)
    elif "/rest/v1/profiles" in url and "bio" in url: body = json.dumps([PROF])
    elif one: body = "null"
    r.fulfill(status=200, body=body, headers={"content-type": "application/json"})
RPC = """async (n, a) => { const M = window.__M || {}; if (n in M) return { data: typeof M[n] === 'function' ? M[n](a) : M[n], error: null };
  return { data: ({ coin_my: { balance: 1640, tomatoes: 12, owned: [] }, dacha_xp: 2410, player_stats: [], sport_stats: [] })[n] ?? null, error: null }; }"""
def boot(p, w=390, h=844):
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2); pg.set_default_timeout(15000)
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.route("**/*supabase.co/**", route)
    pg.goto("file:///" + SP + "/harness.html"); pg.wait_for_timeout(1500)
    pg.evaluate("""(P) => { const t = window.__t; t.setMe({ ...P[0] }); t.setPeople(P); t.sb.rpc = %s; t.coinApply({ balance: 1640, tomatoes: 12, owned: [] });
      document.querySelectorAll('.veil, #blk, .ad, .dx-gate').forEach((x) => x.remove()); }""" % RPC, PEOPLE)
    return b, pg, errs
def clean(pg): pg.evaluate("() => document.querySelectorAll('.ad, .dx-gate, .coin-intro').forEach((x) => (x.closest('.veil') || x).remove())")

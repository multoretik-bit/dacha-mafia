import sys, random; sys.path.insert(0, r"C:/Users/ТИВИЩКА/AppData/Local/Temp/claude/facca66202fec819/b836e148-f081-4d9c-abbd-5d050e98396e/scratchpad")
import prof_base; from prof_base import *; from hm import launch, P
W = int(sys.argv[1]) if len(sys.argv) > 1 else 390
H = int(sys.argv[2]) if len(sys.argv) > 2 else 844
import json, io as _io
GEO = json.load(_io.open(sys.argv[5] if len(sys.argv) > 5 else SP + "/geo3.json", encoding="utf-8"))
build(", TRE, renderTree, drawTreeTile, trLoad, trInside, trFree, trTint, ui3Set")
def hw(y):
    P_ = GEO["prof"]
    if y < P_[0][0] or y > P_[-1][0]: return -1
    for i in range(1, len(P_)):
        if y <= P_[i][0]:
            (y0, w0), (y1, w1) = P_[i - 1], P_[i]; return w0 + (w1 - w0) * (y - y0) / (y1 - y0)
    return -1
random.seed(3)
PAL = ["#E5243B", "#FF7A1A", "#FFC533", "#F3E2B3", "#7ED957", "#13A36B", "#19B5C9", "#4DA3FF", "#2A4BFF", "#8A4DFF", "#FF5FA8", "#FFFFFF", "#C9D1DE"]
R = {1: 10, 2: 13, 3: 16}
toys = []
def inside(x, y): return abs(x - GEO["cx"]) <= hw(y) - .5
tries = 0
while len(toys) < int(sys.argv[3] if len(sys.argv) > 3 else 46) and tries < 20000:
    tries += 1
    y = random.uniform(GEO["prof"][0][0], GEO["prof"][-1][0]); x = random.uniform(30, 370); sz = random.choice([1, 2, 2, 2, 3])
    if not inside(x, y) or any(((t["x"] - x) ** 2 + (t["y"] - y) ** 2) ** .5 < .8 * (R[sz] + R[t["size"]]) + 6 for t in toys): continue
    u = P[len(toys) % len(P)]["id"]
    toys.append({"id": f"t{len(toys)}", "user_id": u if u != "u1" else "u2", "kind": random.choice(["ball", "ball", "ball", "drop", "icicle", "star", "bell", "cone", "heart", "lantern", "pineapple", "coconut", "palm", "flamingo", "tuktuk", "flipflops", "surf", "house", "mask", "tomato", "globe", "ticket"]), "size": sz, "c1": random.choice(PAL), "c2": random.choice(PAL), "pat": random.choice(["none", "none", "stripe", "dots", "snow", "zig"]), "x": round(x, 1), "y": round(y, 1), "created_at": "2026-12-21T10:00:00Z"})
gifts = [{"w": random.choice(PAL), "r": random.choice(PAL), "me": i in (2, 7)} for i in range(int(sys.argv[4]) if len(sys.argv) > 4 else 16)]
MOCK = """(a) => { window.__toys = a.toys; window.__log = [];
  window.__st = { on: true, open: false, open_at: '2026-12-31T00:00:00+07:00', close_at: '2027-01-01T00:00:00+07:00', now: '2026-12-21T12:00:00+07:00', total: a.gifts.length, under: a.gifts,
    mine: [{ id: 'g1', w: '#E5243B', r: '#FFC533', at: 'x', opened: null, body: null, from: null }, { id: 'g2', w: '#2A4BFF', r: '#FFFFFF', at: 'x', opened: null, body: null, from: null }], sent: [{ to: 'u4', w: '#13A36B', r: '#FFC533', body: 'Рома, пусть 2027 будет годом, когда ты наконец выиграешь за мафию!', anon: false, opened: false }] };
  const T = window.__t, F = T.sb.from.bind(T.sb);
  T.sb.from = (n) => { if (n !== 'tree_toys') return F(n); const q = new Proxy(function () {}, { get: (_, k) => k === 'then' ? (r) => r({ data: structuredClone(window.__toys), error: null }) : () => q, apply: () => q }); return q; };
  T.sb.channel = () => ({ on() { return this; }, subscribe() { return this; } }); T.sb.removeChannel = () => {};
  Object.assign(window.__M, { tree_on: true, tree_state: () => structuredClone(window.__st),
    tree_hang: (p) => { __log.push(['hang', p]); if (p.id_) { const t = __toys.find((x) => x.id === p.id_); Object.assign(t, { kind: p.kind_, size: p.size_, c1: p.c1_, c2: p.c2_, pat: p.pat_, x: p.x_, y: p.y_ }); return t.id; } const id = 'n' + __toys.length; __toys.push({ id, user_id: 'u1', kind: p.kind_, size: p.size_, c1: p.c1_, c2: p.c2_, pat: p.pat_, x: p.x_, y: p.y_, created_at: '2026-12-21T12:00:00Z' }); return id; },
    tree_unhang: (p) => { __toys = __toys.filter((x) => x.id !== p.id_); return null; },
    tree_gift_send: (p) => { __log.push(['gift', p]); __st.sent = __st.sent.filter((g) => g.to !== p.to_); __st.sent.unshift({ to: p.to_, w: p.wrap_, r: p.ribbon_, body: p.body_, anon: p.anon_, opened: false }); __st.total++; __st.under.unshift({ w: p.wrap_, r: p.ribbon_, me: false }); return 'gx'; },
    tree_gift_drop: () => null, tree_gift_open: (p) => { __log.push(['open', p]); return null; } });
  T.sb.functions = { invoke: async () => ({}) };
}"""
def snap(pg, n, full=False): pg.wait_for_timeout(700); pg.screenshot(path=f"{SP}/t4_{n}_{W}x{H}.png", full_page=full)
def chk(pg, n):
    r = pg.evaluate("""() => ({ of: document.documentElement.scrollWidth - innerWidth, small: [...document.querySelectorAll('#vTree button, .tr-veil button')].filter((b) => b.offsetHeight && (b.offsetHeight < 34 || b.offsetWidth < 28)).map((b) => (b.textContent || b.getAttribute('aria-label') || '').trim().slice(0, 16) + ':' + b.offsetWidth + 'x' + b.offsetHeight).slice(0, 6),
      clip: [...document.querySelectorAll('.tr-veil *, #vTree .tr-bar *, #vTree .tr-top *')].filter((e) => e.children.length === 0 && e.textContent.trim() && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible' && getComputedStyle(e).textOverflow !== 'ellipsis').map((e) => e.textContent.trim().slice(0, 20)).slice(0, 5) })"""); print(n, r)
def svgpt(pg, x, y): return pg.evaluate("([x, y]) => { const m = document.getElementById('trScene').getScreenCTM(); const p = new DOMPoint(x, y).matrixTransform(m); return [p.x, p.y]; }", [x, y])
with sync_playwright() as p:
    _l = p.chromium.launch; p.chromium.launch = lambda **k: _l(**{**k, "args": ["--allow-file-access-from-files"]})
    b, pg, errs = launch(p, "rich", W, H)
    pg.evaluate(MOCK, {"toys": toys, "gifts": gifts})
    pg.evaluate("()=>{__t.setMe({...window.__M.leaderboard[0],canHost:true});__t.setGrant(true);__t.ui3Set(true)}"); pg.evaluate("() => { __t.TRE.on = null; __t.go('hub'); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => document.getElementById('hubTree').scrollIntoView({ block: 'center' })"); snap(pg, "tile")
    print("tile:", pg.evaluate("() => document.getElementById('hubTree').innerText.replace(/\\n+/g, ' | ')"))
    pg.click("[data-trgo]"); pg.wait_for_timeout(1200); snap(pg, "tree"); chk(pg, "tree")
    print("sub:", pg.evaluate("() => document.querySelector('.tr-ttl').innerText.replace(/\\n+/g, ' | ')"), "| toys drawn:", pg.evaluate("() => document.querySelectorAll('#trToys .tr-toy').length"))
    print("sprites:", pg.evaluate("() => [__t.trTint.size, [...__t.trTint.values()].every((u) => u.startsWith('data:image/png'))]"), "bar top:", pg.evaluate("() => [Math.round(document.getElementById('trBar').getBoundingClientRect().top), Math.round(document.getElementById('trStage').getBoundingClientRect().top), Math.round(document.getElementById('trScene').getBoundingClientRect().height)]"))
    pg.click("[data-trnew]"); pg.wait_for_timeout(500); snap(pg, "ed1"); chk(pg, "ed1")
    pg.click('[data-tred="size"][data-v="3"]'); pg.click('[data-tred="c1"][data-v="#8A4DFF"]'); pg.click('[data-tred="pat"][data-v="dots"]'); pg.click('[data-tred="c2"][data-v="#FFC533"]'); snap(pg, "ed2")
    pg.click('[data-tred="kind"][data-v="pineapple"]'); pg.wait_for_timeout(200); print("dacha: colours shown:", pg.evaluate("() => document.querySelectorAll('.tr-sheet .tr-sw7').length")); snap(pg, "ed_dacha")
    pg.click('[data-tred="kind"][data-v="star"]'); pg.wait_for_timeout(200)
    pg.evaluate("() => document.querySelector('.tr-sh-b').scrollTop = 9999"); snap(pg, "ed3")
    pg.click("[data-trpick]"); pg.wait_for_timeout(400); snap(pg, "place0")
    # free spot: search a point inside and free
    spot = pg.evaluate("""() => { for (let y = 480; y > 120; y -= 5) for (let x = 60; x < 340; x += 5) { if (__t.trInside(x, y) && __t.trInside(x - 4, y) && __t.trInside(x + 4, y) && __t.TRE.toys.every((t) => Math.hypot(t.x - x, t.y - y) >= .8 * Math.max(.2, Math.min(1, 45 / (__t.TRE.toys.length + 1))) * (16 + ({1:10,2:13,3:16})[t.size]) + 2)) return [x, y]; } return null; }""")
    print("spot", spot)
    bx, by = svgpt(pg, toys[3]["x"], toys[3]["y"]); pg.mouse.click(bx, by); pg.wait_for_timeout(300); snap(pg, "place_bad"); ox0, oy0 = svgpt(pg, 20, 200); pg.mouse.click(ox0, oy0); pg.wait_for_timeout(200); print("outside:", pg.evaluate("() => document.getElementById('trBar').innerText.replace(/\\n+/g, ' | ')")); pg.mouse.click(bx, by); pg.wait_for_timeout(200); print("bad bar:", pg.evaluate("() => document.getElementById('trBar').innerText.replace(/\\n+/g, ' | ')"))
    sx, sy = svgpt(pg, *spot); pg.mouse.move(bx, by); pg.mouse.down(); pg.mouse.move((bx + sx) / 2, (by + sy) / 2, steps=5); pg.mouse.move(sx, sy, steps=5); pg.mouse.up(); pg.wait_for_timeout(300); snap(pg, "place_ok"); print("ok bar:", pg.evaluate("() => document.getElementById('trBar').innerText.replace(/\\n+/g, ' | ')"))
    pg.click("[data-trhere]"); pg.wait_for_timeout(900); snap(pg, "hung"); pg.click("[data-trmy]"); pg.wait_for_timeout(300); pg.click("[data-trunsel]"); pg.wait_for_timeout(200); print("log:", pg.evaluate("() => __log.slice(-1)"))
    # select own toy
    nx, ny = svgpt(pg, *spot); pg.mouse.click(nx, ny); pg.wait_for_timeout(400); snap(pg, "sel_mine"); chk(pg, "sel_mine"); print("sel:", pg.evaluate("() => document.getElementById('trBar').innerText.replace(/\\n+/g, ' | ')"))
    pg.click("[data-tredit]"); pg.wait_for_timeout(300); pg.click('[data-tred="size"][data-v="1"]'); pg.click("[data-trsave]"); pg.wait_for_timeout(700); print("edit:", pg.evaluate("() => __log.slice(-1)"))
    pg.click("[data-trunsel]"); pg.wait_for_timeout(200)
    t0 = toys[5]; ox, oy = svgpt(pg, t0["x"], t0["y"]); pg.mouse.click(ox, oy); pg.wait_for_timeout(400); snap(pg, "sel_other"); print("other:", pg.evaluate("() => document.getElementById('trBar').innerText.replace(/\\n+/g, ' | ')"))
    pg.click("[data-trunsel]")
    pg.click("[data-trgifts]"); pg.wait_for_timeout(500); snap(pg, "g_mine"); chk(pg, "g_mine")
    pg.click('[data-trtab="give"]'); pg.wait_for_timeout(300); snap(pg, "g_list"); chk(pg, "g_list")
    pg.fill("[data-trq]", "ал"); pg.wait_for_timeout(200); print("search:", pg.evaluate("() => [...document.querySelectorAll('.tr-ppl b')].map((x) => x.textContent)"))
    pg.click(".tr-ppl [data-trto]"); pg.wait_for_timeout(300)
    pg.click("[data-trsend]"); pg.wait_for_timeout(300)
    pg.fill("[data-trbody]", "Алина, пусть в 2027 году будет много моря, солнца и побед за мирных. С Новым годом, Дача!"); pg.click('[data-trw="w"][data-v="#19B5C9"]'); pg.click('[data-trw="r"][data-v="#FFFFFF"]'); pg.check("[data-tranon]")
    snap(pg, "g_form"); chk(pg, "g_form")
    pg.click("[data-trsend]"); pg.wait_for_timeout(800); print("gift:", pg.evaluate("() => __log.slice(-1)")); snap(pg, "g_after")
    pg.click("[data-trgifts]"); pg.click('[data-trtab="sent"]'); pg.wait_for_timeout(300); snap(pg, "g_sent")
    pg.click('[data-trshx]')
    # 31 декабря
    pg.evaluate("() => { Object.assign(__st, { open: true, now: '2026-12-31T09:00:00+07:00' }); __st.mine[0].body = 'С Новым годом! Пусть 2027 будет годом, в котором ты наконец-то соберёшь всех на дачу и никто не опоздает.'; __st.mine[0].from = 'u3'; __st.mine[1].body = 'Ты лучший ведущий'; }")
    pg.evaluate("() => __t.go('hub')"); pg.wait_for_timeout(300); pg.evaluate("() => { __t.TRE.tile = 0; return __t.drawTreeTile(); }"); pg.wait_for_timeout(800); print("tile open:", pg.evaluate("() => document.getElementById('hubTree').innerText.replace(/\\n+/g, ' | ')"))
    pg.evaluate("() => __t.go('tree')"); pg.wait_for_timeout(1200); pg.click("[data-trgifts]"); pg.wait_for_timeout(400); snap(pg, "o_list")
    pg.click('[data-tropen="g1"]'); pg.wait_for_timeout(300); snap(pg, "o_box"); pg.click("[data-trunwrap]"); pg.wait_for_timeout(1300); snap(pg, "o_open"); chk(pg, "o_open"); print("open:", pg.evaluate("() => __log.slice(-1)"))
    pg.click('[data-trtab="mine"]'); pg.wait_for_timeout(300); pg.click('[data-tropen="g2"]'); pg.wait_for_timeout(300); pg.click("[data-trunwrap]"); pg.wait_for_timeout(1300); snap(pg, "o_anon")
    pg.click('[data-trshx]'); pg.evaluate("() => __t.go('hub')"); pg.wait_for_timeout(500); print("view after back:", pg.evaluate("() => [__t.S().view, document.getElementById('vTree').hidden]"))
    print("errs", errs); b.close()

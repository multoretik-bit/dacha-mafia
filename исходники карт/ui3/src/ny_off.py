# 01.01.2027: ёлка желаний и «Новый год на Даче» убраны навсегда (слово владельца).
# Запускать последним, после любой сборки index.html: python -X utf8 ny_off.py <index.html>
import io, re, sys
P = sys.argv[1]
s = io.open(P, encoding="utf-8", newline="").read()
NL = "\r\n" if "\r\n" in s[:5000] else "\n"
s = s.replace("\r\n", "\n"); n0 = len(s)

def cut(a, b, lim):
    """убрать от a до b (b остаётся); оба ровно по одному разу, размер не больше lim"""
    global s
    assert s.count(a) == 1, (s.count(a), a)
    i = s.index(a); j = s.index(b, i + len(a))
    assert 0 < j - i < lim, (j - i, a)
    s = s[:i] + s[j:]

def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)

# --- стили
cut("/* ---------- 14.12: Новый год на Пхукете · ALL STARS ---------- */", "/* 8. a tall ticket on a short screen", 30000)
cut("/* ========== 21–22.12 Ёлка желаний ========== */", "/* ========== 22.12 UI3, второй вид: лента дачи.", 60000)
cut("/* ========== 30.12 Новый год: ёлка на новой главной, билеты одним окном ========== */", "/* ========== 22.12 пульт ведущего: кто играет", 6000)
r(":not(#hubInv):not(#hubTree) {", ":not(#hubInv) {")
r(".ny-go .wk-faces > :nth-child(n+4) { display: none; } ", "")
r(", .ny-more:focus-visible {", " {")
# --- разметка
r('    <div id="hubTree"></div>\n', "")
r('  <section id="vTree" hidden></section>\n', "")
# --- экран ёлки
r('"vFmP", "vTree", "vPlans"', '"vFmP", "vPlans"')
r('{ tree: "vTree", plans:', "{ plans:")
r(' || view === "tree" || view === "map"', ' || view === "map"')
r('    if (id !== "vTree") try { trStop(); } catch {}\n', "")
r("vTree: renderTree, ", "")
r('    if (deep === "tree") startView = "tree";\n', "")
cut("  /* =================== 21.12 Ёлка желаний:", "  /* ========== 22.12 UI3 — пересборка:", 70000)
r('"deck", "tree", "fm", "crew"]', '"deck", "fm", "crew"]')
r(' drawTreeTile().catch(() => {});', "")
r('hub.append(day, $("hubTree"), who, low)', "hub.append(day, who, low)")
# --- афиша Нового года
cut("  /* ---------- 14.12: анонс «Новый год на Пхукете", "  const drawPoster = () => {", 30000)
r("{ drawNY(box); return; }", '{ box.innerHTML = ""; box.dataset.h = ""; return; }')
r('    const ny = x.target.closest(".ny"); if (ny) return nyClick(x, ny);\n', "")
r('    { const ny = e.target.closest(".ny"); if (ny) return nyClick(e, ny); }\n', "")
# --- ивент Нового года
cut("  /* ========== 30.12 Новый год: ивент «Новый год на Даче»", "  /* ---------- 22.12 пульт ведущего в новом виде", 8000)
r("    if (nyeIs(x.e)) return `<div data-nyslot></div>`;\n", "")
r('u3Put($("weekList"), wkH); nyeSlot();', 'u3Put($("weekList"), wkH);')
r("const free = (x) => !nyeIs(x.e) && (top.today || !x0 || x.e.id !== x0.e.id || x.day !== x0.day);", "const free = (x) => top.today || !x0 || x.e.id !== x0.e.id || x.day !== x0.day;")
r('const ny = nyeIs(e); if (!ny || !on) toast(on ? "Записал тебя ✓" : "Запись отменена"); if (ny && on) nyeSheet(true);', 'toast(on ? "Записал тебя ✓" : "Запись отменена");')
r("await loadCevents(); if (ny) nyGoLoad(true).catch(() => {}); return true;", "await loadCevents(); return true;")
r(' : nyeIs(e) ? "билеты от 6 000 ฿" : "бесплатно"', ' : "бесплатно"')
r('${ok && nyeIs(e) ? nyeBtn() : ""}', "")
r('${com && !past && nyeIs(e) ? nyeBtn() : ""}', "")
r(' : com && nyeIs(e) ? "Билеты от 6\\u00a0000\\u00a0฿" : "Бесплатно"', ' : "Бесплатно"')
r('      ${com && ph !== "over" && nyeIs(e) ? nyeBtn() : ""}\n', "")
# --- закончившийся розыгрыш ссылался на список гостей
m = re.search(r"<small>\$\{nyGo\.list\.length \? .{0,260}? : \"Самый большой ивент Дачи\"\}</small>", s); assert m
s = s[:m.start()] + "<small>Самый большой ивент Дачи</small>" + s[m.end():]
r('<button class="gv-2" type="button" data-gny>Программа и билеты</button>', "")
r('const key = s.k + (s.k === "party" ? nyGo.list.length : "");', "const key = s.k;")
r('      if (s.k === "party") nyGoLoad(true).catch(() => {});\n', "")
i = s.index('      if (q("[data-gny]")) {'); j = s.index("\n", i); assert j - i < 420; s = s[:i] + s[j + 1:]
r('draw(); nyGoLoad().then(() => { if (GV.v === v && !own && GV_STEPS[i]?.k === "party") draw(); }).catch(() => {});', "draw();")

left = re.findall(r"(?<![\w$-])(?:ny[A-Z]\w*|NY_\w+|nye[A-Z]\w*|drawNY|renderTree|trTile|trStop|trLoad|drawTreeTile|TRE\.|vTree|hubTree|data-ny\w*)", s)
assert not left, left[:10]
io.open(P, "w", encoding="utf-8", newline="").write(s.replace("\n", NL))
print("убрано символов:", n0 - len(s))

# 27.11: карточки v3 — каждый человек в каждой роли; в одной игре одно лицо выпадает только раз.
# Список берётся из cards/v3/list.json (tools/cards_v3.py build). Повторный запуск обновляет только список.
import io, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "index.html"
s = io.open(p, encoding="utf-8").read()
lst = json.load(open(ROOT / "cards" / "v3" / "list.json", encoding="utf-8"))
v3 = "const CARD_V3 = " + json.dumps(lst, ensure_ascii=False, separators=(",", ":")) + ";"

if "const CARD_V3 = " in s:
    s, n = re.subn(r"const CARD_V3 = \{.*?\};", lambda m: v3, s, count=1)
    assert n == 1
else:
    def rep(a, b):
        global s
        assert s.count(a) == 1, (s.count(a), a[:90])
        s = s.replace(a, b)
    rep('''  // retired variants: stay in the deck view, locked, and are never dealt
  const LOCKED_ART = {};''', '''  // 27.11: every person of the deck in every role — cards/v3/<person>-<role>.webp (tools/cards_v3.py)
  ''' + v3 + '''
  Object.entries(CARD_V3).forEach(([r, l]) => { CARD_ART[r] = [...(CARD_ART[r] || []), ...l]; });
  const ART_PERSON = { "cards/doc.webp": "p01", "cards/don.webp": "p02", "cards/kom.webp": "p03", "cards/kom-3.webp": "p04", "cards/kur-2.webp": "p05",
    "cards/maf-2.webp": "p06", "cards/maf-4.webp": "p08", "cards/maf.webp": "p09", "cards/man.webp": "p10", "cards/man-2.webp": "p11",
    "cards/mir-1.webp": "p12", "cards/mir-2.webp": "p13", "cards/mir-3.webp": "p14", "cards/mir-4.webp": "p15", "cards/pat.webp": "p16", "cards/pri.webp": "p17" };
  const artPerson = (src) => ART_PERSON[src] || (/cards\\/v3\\/(p\\d+)-/.exec(src) || [])[1] || src;

  // retired variants: stay in the deck view, locked, and are never dealt
  const LOCKED_ART = {};''')
    # one face per game: a person already dealt to someone is not dealt again while others are left
    rep('''  const pickArts = (deck) => {
    const pools = {};
    return deck.map((id) => {
      const all = CARD_ART[id];
      if (!all?.length) return null;
      if (!pools[id]?.length) pools[id] = shuffle([...all]);
      return pools[id].pop();
    });
  };''', '''  const pickArts = (deck) => {
    const faces = new Set(), cards = new Set();
    return deck.map((id) => {
      const all = CARD_ART[id];
      if (!all?.length) return null;
      const a = all.filter((x) => !faces.has(artPerson(x)) && !cards.has(x)), b = all.filter((x) => !cards.has(x));
      const pool = a.length ? a : b.length ? b : all, src = pool[rnd(pool.length)];
      faces.add(artPerson(src)); cards.add(src);
      return src;
    });
  };''')
    rep('''${CARD_ART[r.id].length > 1 ? ` · ${CARD_ART[r.id].length} варианта` : ""}''',
        '''${CARD_ART[r.id].length > 1 ? ` · ${CARD_ART[r.id].length} ${plural(CARD_ART[r.id].length, "вариант", "варианта", "вариантов")}` : ""}''')
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("ok", {k: len(v) for k, v in lst.items()})

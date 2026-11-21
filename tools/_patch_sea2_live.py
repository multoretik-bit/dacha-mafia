# 21.11 (вечер): союзники видят корабли друг друга, пока расставляют (sea2_draft), задетые корабли сдвигаются по одному
import io
from pathlib import Path
p = Path(__file__).resolve().parent.parent / "index.html"
s = io.open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); s = s.replace(a, b)

rep('''    if (phase === "place" && !iReady && (G.s2DraftFor !== r.id || !G.s2Draft)) { G.s2Draft = s2Random(mateShips.flat()); G.s2DraftFor = r.id; G.s2Sel = null; G.seaDropAt = Date.now(); }
    // напарник поставил корабли, пока я двигал свои: если задели — переставляю мои
    if (phase === "place" && !iReady && G.s2Draft && mateShips.length && !G.s2Draft.every((s) => s2Fits([], s, -1, mateShips.flat()))) {
      G.s2Draft = s2Random(mateShips.flat()); G.s2Sel = null; G.seaDropAt = Date.now(); toast(`${personOf(mate).nick} поставил корабли рядом с твоими — я переставил твои`); }''',
'''    // мой черновик: уже сохранённый (открыл игру заново) или новый — и сразу показываю его напарнику
    if (phase === "place" && !iReady && (G.s2DraftFor !== r.id || !G.s2Draft)) { const saved = ours[me.id], keep = saved?.length === 10 && saved.every((x) => s2Fits([], x, -1, mateShips.flat()));
      G.s2Draft = keep ? saved.map((x) => [...x]) : s2Random(mateShips.flat()); G.s2DraftFor = r.id; G.s2Sel = null; G.seaDropAt = Date.now(); if (!keep) s2Push(); }
    // напарник подвинул корабль вплотную к моим: сдвигаю только задетые мои
    if (phase === "place" && !iReady && G.s2Draft && mateShips.length && s2Fix(G.s2Draft, mateShips.flat())) { G.s2Sel = null; s2Push(); toast(`${personOf(mate).nick} поставил корабль рядом — твой я сдвинул`); }''')
rep('''  const s2Team = (r, u) =>''', '''  // сдвинуть только мои корабли, которые задевают корабли напарника
  const s2Fix = (D, block) => { let moved = false;
    D.forEach((x, i) => { if (s2Fits(D, x, i, block)) return;
      for (let k = 0; k < 800; k++) { const n = s2Ship(Math.floor(Math.random() * S2N * S2N), x.length, Math.random() < 0.5); if (s2Fits(D, n, i, block)) { D[i] = n; moved = true; return; } } });
    return moved; };
  // черновик расстановки → на сервер: его видит только напарник (sea2_ours), соперники — нет
  const s2Push = () => { clearTimeout(G.s2PushT); const id = G.row?.id;
    G.s2PushT = setTimeout(async () => { const r = G.row; if (!r || r.id !== id || r.kind !== "sea2" || r.state?.phase !== "place" || r.state?.ready?.[me.id] || !G.s2Draft) return;
      const { error } = await sb.rpc("sea2_draft", { g: r.id, ships: G.s2Draft }); if (error && /touches mate/.test(error.message)) refreshGame(); }, 450); };
  const s2Team = (r, u) =>''')
rep('''`Поле одно на двоих: ты и ${esc(personOf(mate).nick)}. Твои 10 кораблей не касаются даже углами ни друг друга, ни кораблей напарника${mateShips.length ? " — его корабли уже на поле, бледные" : ""}`''',
    '''`Поле одно на двоих: ты и ${esc(personOf(mate).nick)}. Корабли напарника видны бледными — он так же видит твои, пока вы оба расставляете. Твои 10 кораблей не касаются даже углами ни друг друга, ни его кораблей`''')
rep('''        if (s2Fits(D, n, i, blk)) { D[i] = n; haptic("tap"); sfx("flip"); } else''', '''        if (s2Fits(D, n, i, blk)) { D[i] = n; haptic("tap"); sfx("flip"); s2Push(); } else''')
rep('''    if (s2Fits(D, n, G.s2Sel, blk)) { D[G.s2Sel] = n; G.s2Sel = null; haptic("tap"); sfx("card"); } else''', '''    if (s2Fits(D, n, G.s2Sel, blk)) { D[G.s2Sel] = n; G.s2Sel = null; haptic("tap"); sfx("card"); s2Push(); } else''')
rep('''{ G.s2Draft = s2Random(s2MateCells()); G.s2Sel = null; G.seaDropAt = Date.now(); haptic("tap"); sfx("deal"); return drawSea2(); }''', '''{ G.s2Draft = s2Random(s2MateCells()); G.s2Sel = null; G.seaDropAt = Date.now(); haptic("tap"); sfx("deal"); s2Push(); return drawSea2(); }''')
rep('''      if (/touches mate/.test(error.message)) { G.s2Draft = null; await refreshGame(); drawSea2(); return toast("Напарник только что поставил корабли рядом — я переставил твои, проверь и жми «в бой»"); }''',
    '''      if (/touches mate/.test(error.message)) { await refreshGame(); if (G.s2Draft) s2Fix(G.s2Draft, s2MateCells()); drawSea2(); s2Push(); return toast("Напарник только что поставил корабль рядом — твой я сдвинул, проверь и жми «в бой»"); }''')
rep('''    G.busy = true; const { error } = await sb.rpc("sea2_place", { g: G.row.id, ships: D }); G.busy = false;''', '''    clearTimeout(G.s2PushT); G.busy = true; const { error } = await sb.rpc("sea2_place", { g: G.row.id, ships: D }); G.busy = false;''')
io.open(p, "w", encoding="utf-8", newline="").write(s); print("ok")

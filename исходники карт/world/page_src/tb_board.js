  /* игры на доске: шашки (образец), шахматы и нарды добавляются сюда же */
  // b — 64 клетки, last — [откуда, куда, …снятые], sel — выбранная, can — чем можно ходить, tgt — куда, flip — я играю тёмными, pub — открытое всем состояние для тех, кто смотрит со стороны
  TB.kinds.checkers = (v) => {
    const st = gState(), b = st.board || ckInit(), turn = st.turn || "w", mine = G.local ? !G.local.over && !(G.local.bot && (G.local.thinking || turn === G.local.bot)) : v.st === "active" && G.row.turn === me.id;
    const mv = mine ? ckMoves(b, turn) : []; v.b = b; v.turn = turn; v.last = (st.last || []).slice(0, 14); v.sel = mine ? G.sel ?? null : null;
    v.can = [...new Set(mv.map((m) => m.from))]; v.tgt = v.sel == null ? [] : [...new Set(mv.filter((m) => m.from === v.sel).map((m) => m.to))]; v.flip = !G.local && G.row.a !== me.id && G.row.b === me.id;
    v.seats.forEach((s, i) => { s.side = i ? "b" : "w"; const n = 12 - [...b].filter((x) => ckCol(x) === (i ? "w" : "b")).length; if (n > 0 && v.st !== "invite") s.note = `взял ${n}`; });
    const o = G.local?.over; if (o && o.res === "win") { v.seats.forEach((s) => (s.win = s.side === o.winC)); const w = v.seats.find((s) => s.win); v.line = w.me && G.local.bot ? "Ты победил!" : `Победил ${w.nick}`; if (!G.local.bot) v.seats[1].win ? (v.line = "Победили красные") : (v.line = "Победили белые"); }
    if (!G.local?.bot && G.local && !o) v.line = turn === "w" ? "Ходят белые" : "Ходят красные";
    v.pub = `${b},${turn},${v.last.slice(0, 2).join(".")}`; };

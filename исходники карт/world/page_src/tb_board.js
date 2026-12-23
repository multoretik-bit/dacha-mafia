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
  // шахматы: b — 64 клетки буквами FEN, chk — клетка короля под шахом, остальное как в шашках
  TB.kinds.chess = (v) => {
    const st = gState(); if (typeof Chess === "undefined") return; const L = G.local, ch = st.fen ? new Chess(st.fen) : new Chess(), turn = ch.turn(), over = v.st === "done", live = v.st === "active" && !over;
    const mine = L ? !L.over && !(L.bot && (L.thinking || turn === L.bot)) : v.st === "active" && G.row.turn === me.id, mv = mine ? ch.moves({ verbose: true }) : [];
    v.b = ch.board().flat().map((q) => (q ? (q.color === "w" ? q.type.toUpperCase() : q.type) : ".")).join(""); v.turn = turn; v.last = (st.last || []).slice(0, 2); v.sel = mine ? G.sel ?? null : null;
    v.can = [...new Set(mv.map((m) => sqIdx(m.from)))]; v.tgt = v.sel == null ? [] : [...new Set(mv.filter((m) => sqIdx(m.from) === v.sel).map((m) => sqIdx(m.to)))]; v.flip = !L && G.row.a !== me.id && G.row.b === me.id;
    const chk = v.st !== "invite" && ch.in_check(); v.chk = chk ? v.b.indexOf(turn === "w" ? "K" : "k") : null;
    v.seats.forEach((s, i) => { s.side = i ? "b" : "w"; if (L && live) s.act = s.side === turn; const n = 16 - [...v.b].filter((x) => x !== "." && (x < "a") === !!i).length; if (n > 0 && v.st !== "invite") s.note = `взял ${n}`; });
    if (L && live) v.line = L.bot ? (turn === L.bot ? "Бот думает" : "Твой ход") : turn === "w" ? "Ходят белые" : "Ходят чёрные";
    if (live && chk) v.line = `Шах! ${v.line}`;
    const o = L?.over; if (o) { if (o.res === "win") { v.seats.forEach((s) => (s.win = s.side === o.winC)); const w = v.seats.find((s) => s.win); v.line = L.bot ? (w.me ? "Мат! Ты победил" : "Мат! Победил бот") : `Мат! Победили ${o.winC === "w" ? "белые" : "чёрные"}`; } else v.line = o.why === "Пат" || (ch.in_stalemate && ch.in_stalemate()) ? "Пат. Ничья" : "Ничья"; }
    v.pub = `${v.b},${turn},${v.last.join(".")},${v.chk ?? ""}`; };
  // нарды: p — 24 пункта (белые > 0, тёмные < 0), off — выброшено, V — чей цвет ближе ко мне, src/sel/tgt — номера по пути того, кто ходит (24 — выброс), rem — неиспользованные кубики, can — можно бросать
  TB.kinds.nardy = (v) => {
    const X = ndCtx(), { L, r, st, turnC, dice, meC, mine, W } = X, s = W ? W.s : X.base, live = v.st === "active", legal = live && W && !G.busy ? ndLegal(W.s, turnC, W.left, W.h, W.hm) : [];
    v.p = s.p.slice(); v.off = s.off.slice(); v.V = meC; v.turn = live ? turnC : null; v.dice = live && dice ? dice.slice(0, 2) : null; v.n = L ? L.n : st.n || 0; v.rem = W ? W.left.slice() : null; v.can = live && mine && !dice && !G.busy;
    v.src = [...new Set(legal.map((x) => x.from))]; v.sel = W && W.sel != null && v.src.includes(W.sel) ? W.sel : null; v.tgt = v.sel == null ? [] : [...ndReach(W, turnC, v.sel).keys()];
    v.seats.forEach((q, i) => { q.side = i ? "b" : "w"; if (L && live) q.act = q.side === turnC; if (v.off[i] && v.st !== "invite") q.note = `выбросил ${v.off[i]}`; });
    const o = L?.over || (r?.status === "done" && r.winner ? { winC: r.winner === r.a ? "w" : "b", mars: r.result === "mars" } : null), cw = (c) => (c === "w" ? "белые" : "чёрные"), many = L && !L.bot, dd = dice && dice[0] === dice[1];
    if (o) { v.seats.forEach((q) => (q.win = q.side === o.winC)); const m = o.mars ? " марсом" : ""; v.line = L ? (L.bot ? (o.winC === L.bot ? `Бот победил${m}` : `Ты победил${m}!`) : `Победили ${cw(o.winC)}${o.mars ? ", марс" : ""}`) : r.winner === me.id ? `Ты победил${m}! +${o.mars ? 45 : 30} XP.${r.result === "resign" ? " Соперник сдался" : r.result === "timeout" ? " Время вышло" : ""}` : `Победил ${personOf(r.winner).nick}${m}, тебе +${["resign", "timeout"].includes(r.result) ? 5 : 10} XP`; }
    else if (live) { const who = many ? `Ходят ${cw(turnC)}` : mine ? "Твой ход" : L ? "Ходит бот" : v.line;
      if (!dice) v.line = many ? `Бросают ${cw(turnC)}` : mine ? (!st.n && st.start ? "Ты начинаешь: брось кубики" : "Брось кубики") : L ? "Бот бросает кубики" : v.line;
      else if (mine && W && !legal.length && !W.steps.length) v.line = `${dice.join(" и ")}: ходов нет`;
      else if (mine && W && W.steps.length && W.left.length) v.line = `Осталось: ${W.left.join(" и ")}`;
      else v.line = `${who}: ${dd ? `дубль ${dice[0]}` : dice.join(" и ")}`;
      // первая кнопка всегда на месте: плашка не меняет высоту, камера не прыгает
      v.btns.unshift(W ? { t: "Вернуть ход", s: "[data-ndundo]", off: !W.steps.length || !legal.length } : { t: "Бросить", s: "[data-ndroll]", main: v.can, off: !v.can }); }
    v.pub = `${v.p.join(".")},${v.off.join(".")},${v.turn || ""},${v.dice ? v.dice.join(".") : ""}`; };

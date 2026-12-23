  /* морской бой за столом: 1 на 1 (sea, 10×10) и 2 на 2 (sea2, 14×14). Правила — готовые функции доски, здесь только снимок и перестановка корабля одним движением */
  // N — сторона поля, ph — invite|place|wait|fire|done|off, fl — мои корабли, mt — корабли напарника, ef — флот соперника (только после конца), ek — мои выстрелы по чужому полю, mk — чужие по нашему
  // строка поля: «.» пусто, m мимо, h ранен, k потоплен, o клетка возле потопленного. can — можно стрелять, last — последний выстрел {c, on: e|m, res, by}, tm — команда каждого места (0 — моя)
  const seaStr = (sh, N) => { let s = ""; for (let c = 0; c < N * N; c++) s += (sh || {})[c] || "."; return s; };
  // прохожему: только выстрелы, две клетки в одной букве; расстановка сюда не попадает
  const seaPack = (s) => { if (!/[mhko]/.test(s)) return "-"; let o = ""; for (let i = 0; i < s.length; i += 2) o += String.fromCharCode(65 + ".mhko".indexOf(s[i]) * 5 + ".mhko".indexOf(s[i + 1])); return o; };
  const seaCopy = (a) => (a || []).map((s) => s.map(Number)), seaShips = (n) => `${n} ${plural(n, "корабль", "корабля", "кораблей")}`;
  TB.kinds.sea = (v) => {
    const L = G.local, r = G.row, st = L || r.state || {}, opp = L ? "bot" : r.a === me.id ? r.b : r.a, N = 10; v.N = N;
    if (L) { v.seats[1] = { id: "bot", nick: "Тренер Мяч", me: false, bot: true, act: false, note: "Бот" }; v.demo = false; }
    const done = L ? !!L.over : r.status === "done", ready = L ? !!L.ready.me : !!st.ready?.[me.id], oppReady = L || !!st.ready?.[opp];
    const ph = (v.ph = L ? (done ? "done" : L.phase) : r.status === "invite" ? "invite" : r.status === "declined" ? "off" : done ? "done" : (st.phase || "place") === "place" ? (ready ? "wait" : "place") : "fire");
    const my = L ? "me" : me.id, by = (o) => (L ? L[o]?.[my] : st[o]?.[me.id]), op = (o) => st[o]?.[opp];
    v.fl = ph === "invite" || ph === "off" ? [] : seaCopy(ph === "place" ? (G.seaDraftFor === (L ? "local" : r.id) && G.seaDraft) || [] : seaFleetMine()); v.mt = [];
    v.ek = seaStr(by("shots"), N); v.mk = seaStr(op("shots"), N); v.ef = done ? seaCopy(L ? L.ships.bot : st.fleets?.[opp]) : [];
    const turn = L ? L.turn : r.turn; v.can = ph === "fire" && turn === my; v.n = +st.n || 0; const l = st.last; v.last = l ? { c: +l.c, on: l.by === my ? "e" : "m", res: l.res, by: v.seats.findIndex((s) => (L ? (s.me ? "me" : "bot") : s.id) === l.by) } : null; v.tm = v.seats.map((s) => (s.me ? 0 : 1));
    const downE = (by("sunk") || []).length, oN = v.seats.find((s) => !s.me)?.nick || "соперник"; v.seats.forEach((s) => { if (L) s.act = (ph === "place" && !!s.me) || (ph === "fire" && (s.me ? turn === "me" : turn === "bot")); if (!s.me) s.note = ph === "fire" || done ? (downE < 10 ? seaShips(10 - downE) : "флот на дне") : ph === "place" || ph === "wait" ? (L ? "Бот" : oppReady ? "флот готов" : "расставляет флот") : s.note; });
    if (ph === "place") { v.line = "Тяни корабли, касание повернёт"; v.btns = [{ t: "Случайно", s: "[data-seamix]" }, { t: "Готово", s: "[data-seago]", main: true }, ...v.btns.filter((b) => b.s === "!resign")]; }
    if (ph === "wait") v.line = oppReady ? "Начинаем" : `Ждём, пока ${oN} расставит флот`;
    if ((ph === "place" || ph === "wait") && r) v.left = Math.max(0, Math.ceil((SEA_PLACE_MS - (Date.now() - new Date(r.updated_at).getTime())) / 1000));
    if (ph === "fire") { v.line = v.can ? (l?.by === my && l.res !== "m" ? (l.res === "k" ? "Потопил! Стреляй ещё" : "Попал! Стреляй ещё") : "Твой выстрел") : `Стреляет ${oN}`; v.first = (st.first === my ? "Ты стреляешь первым" : `Первым стреляет ${oN}`); }
    if (L && done) { v.seats[0].win = !!L.over.win; v.seats[1].win = !L.over.win; v.line = L.over.win ? "Ты победил! Флот бота на дне" : "Бот потопил твой флот"; }
    else if (done && r.winner && r.winner !== me.id && r.result !== "win") v.line = v.line.replace("+7 XP", "+3 XP"); if (done && r?.result === "timeout" && st.phase === "place") v.line = r.winner === me.id ? "Ты победил! +20 XP. Соперник не расставил флот" : v.line;
    if (!L && (done || ph === "off") && !v.btns.length && $("gameBox").querySelector("[data-seaagain]")) v.btns = [{ t: ph === "off" ? "Позвать снова" : "Реванш", s: "[data-seaagain]", main: true }];
    const A = v.seats[0].me, [a, b] = A ? [v.mk, v.ek] : [v.ek, v.mk]; v.pub = `10,${seaPack(a)},${seaPack(b)},${v.last ? ((v.last.on === "m") === A ? 0 : 1) + "." + v.last.c : ""}`; };
  TB.kinds.sea2 = (v) => {
    const r = G.row, st = r.state || {}, N = S2N, my = s2Team(r, me.id), en = 1 - my, mate = s2Mate(r), done = r.status === "done", ready = !!st.ready?.[me.id], ours = G.s2For === r.id ? G.s2Ours || {} : {}; v.N = N;
    const ph = (v.ph = r.status === "invite" ? "invite" : r.status === "declined" ? "off" : done ? "done" : (st.phase || "place") === "place" ? (ready ? "wait" : "place") : "fire"), live = ph !== "invite" && ph !== "off";
    v.tm = v.seats.map((s) => (s2Team(r, s.id) === my ? 0 : 1)); v.fl = live ? seaCopy(ph === "place" ? (G.s2DraftFor === r.id && G.s2Draft) || [] : ours[me.id] || st.fleets?.[me.id]) : []; v.mt = live ? seaCopy(ours[mate] || st.fleets?.[mate]) : [];
    const foes = gPlayers(r).filter((u) => s2Team(r, u) === en); v.ef = done ? seaCopy(foes.flatMap((u) => st.fleets?.[u] || [])) : [];
    v.ek = seaStr(st.shots?.[my], N); v.mk = seaStr(st.shots?.[en], N); v.can = ph === "fire" && r.turn === me.id; v.n = +st.n || 0;
    const l = st.last, nick = (u) => personOf(u).nick; v.last = l ? { c: +l.c, on: +l.t === my ? "e" : "m", res: l.res, by: v.seats.findIndex((s) => s.id === l.by) } : null;
    const ord = st.order || [];
    v.seats.forEach((s, i) => { const t = v.tm[i] ? "соперник" : "напарник"; if (s.me) return; s.note = ph === "place" || ph === "wait" ? (st.ready?.[s.id] ? `${t}, готов` : t) : ph === "fire" && s.id !== r.turn && ord.includes(s.id) ? `${t}, ${ord.indexOf(s.id) + 1}-й` : t; });
    if (ph === "place") { v.line = "Тяни свои корабли, касание повернёт"; v.btns = [{ t: "Случайно", s: "[data-seamix]" }, { t: "Готово", s: "[data-seago]", main: true }, ...v.btns.filter((b) => b.s === "!resign")]; }
    if (ph === "wait") v.line = st.ready?.[mate] ? "Ждём флот соперников" : `Ждём, пока ${nick(mate)} расставит флот`;
    if (ph === "place" || ph === "wait") v.left = Math.max(0, Math.ceil((SEA2_PLACE_MS - (Date.now() - new Date(r.updated_at).getTime())) / 1000));
    if (ph === "fire") { v.line = v.can ? (l?.by === me.id && l.res !== "m" ? (l.res === "k" ? "Потопил! Стреляй ещё" : "Попал! Стреляй ещё") : "Твой выстрел") : r.turn ? (r.turn === mate ? `Стреляет напарник ${nick(mate)}` : `Стреляет ${nick(r.turn)}`) : "Ждём выстрела"; v.first = +st.first === my ? "Первой стреляет твоя команда" : "Первыми стреляют соперники"; }
    if (done) { const won = +st.wt === my; v.seats.forEach((s, i) => (s.win = (v.tm[i] === 0) === won)); v.line = won ? `Твоя команда победила! +20 XP${r.result === "resign" ? ". Соперники сдались" : r.result === "timeout" ? ". Время вышло" : ""}` : `Победили ${foes.map(nick).join(" и ")}, тебе +7 XP`; }
    if ((done || ph === "off") && $("gameBox").querySelector("[data-gnew2]")) v.btns = [{ t: "Новая партия", s: "[data-gnew2]", main: true }];
    const T0 = s2Team(r, v.seats[0].id) === my, [a, b] = T0 ? [v.mk, v.ek] : [v.ek, v.mk]; v.pub = `14,${seaPack(a)},${seaPack(b)},${v.last ? ((v.last.on === "m") === T0 ? 0 : 1) + "." + v.last.c : ""}`; };
  // переставить корабль: «!sea:номер:клетка носа:стоит ли вдоль». Те же проверки, что и у нажатий по доске
  { const act0 = TB.act; TB.act = (s) => { const m = /^!sea:(\d+):(\d+):([01])$/.exec(s); if (!m) return act0(s);
    const two = gKind() === "sea2", L = G.local, r = G.row, i = +m[1], D = two ? G.s2Draft : G.seaDraft; if (!D?.[i] || (L ? L.phase !== "place" : r.status !== "active" || r.state?.phase !== "place" || r.state?.ready?.[me.id])) return false;
    const n = (two ? s2Ship : seaShip)(+m[2], D[i].length, m[3] === "1"); if (!(two ? s2Fits(D, n, i, s2MateCells()) : seaFits(D, n, i))) { toast(two ? "Корабли не касаются даже углами, и с кораблями напарника тоже" : "Корабли не касаются даже углами"); TB.last = ""; TB.soon(); return false; }
    D[i] = n; haptic("tap"); if (two) { G.s2Sel = null; s2Push(); drawSea2(); } else { G.seaSel = null; drawSea(); } TB.soon(); return true; }; }

# 21.11: «Морской бой 2 на 2» (kind sea2, supabase/sea2.sql): сбор стола с выбором напарника, лобби на четверых,
# общее поле команды 14×14, расстановка рядом с кораблями напарника, очередь из четырёх, «Наши воды».
import io
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "index.html"
s = io.open(p, encoding="utf-8").read()
n0 = s.count("\n")

def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:120])
    s = s.replace(a, b)

# ---------- names, kinds, lists ----------
rep('sea: { name: "Морской бой", code: "SEA" }, magnat:', 'sea: { name: "Морской бой", code: "SEA" }, sea2: { name: "Морской бой 2×2", code: "SEA2" }, magnat:')
rep('const gMulti = (g) => ["durak", "poker", "magnat"].includes(g?.kind);', 'const gMulti = (g) => ["durak", "poker", "magnat", "sea2"].includes(g?.kind);')
rep('SEA_PLACE_MS = 3 * 60 * 1000;', 'SEA_PLACE_MS = 3 * 60 * 1000, SEA2_PLACE_MS = 4 * 60 * 1000;')
rep('const seaMustPlace = (g) => g.kind === "sea" && g.status', 'const seaMustPlace = (g) => (g.kind === "sea" || g.kind === "sea2") && g.status')
rep('g.kind === "sea" && g.state?.phase === "place" && Date.now() - new Date(g.updated_at).getTime() > SEA_PLACE_MS)',
    '(g.kind === "sea" || g.kind === "sea2") && g.state?.phase === "place" && Date.now() - new Date(g.updated_at).getTime() > (g.kind === "sea2" ? SEA2_PLACE_MS : SEA_PLACE_MS))')
rep(': g.kind === "sea" && g.state?.phase === "place" ? (g.state?.ready?.[me.id] ? "ждём, пока расставит флот" : "расставь флот")',
    ': (g.kind === "sea" || g.kind === "sea2") && g.state?.phase === "place" ? (g.state?.ready?.[me.id] ? (g.kind === "sea2" ? "ждём, пока расставят флоты" : "ждём, пока расставит флот") : "расставь флот")')
rep('${k === "sea" ? `<small class="gt-next">10×10 · попал — стреляй ещё</small>` : ""}<div class="w-gacts"><button type="button" data-gnew="${k}">позвать</button><button type="button" data-glocal="${k}">с ботом</button></div>',
    '${k === "sea" ? `<small class="gt-next">10×10 · попал — стреляй ещё · или командами 2 на 2</small>` : ""}<div class="w-gacts"><button type="button" data-gnew="${k}">позвать</button><button type="button" data-glocal="${k}">с ботом</button>${k === "sea" ? `<button type="button" data-gnew="sea2">2 на 2</button>` : ""}</div>')
rep('const GR_K = [["all", "Все игры"], ["sea", "Морской бой"],', 'const GR_K = [["all", "Все игры"], ["sea", "Морской бой"], ["sea2", "Морской бой 2×2"],')

# ---------- refresh & dispatch ----------
rep('if (gMulti(data) && data.kind !== "magnat" && data.status !== "invite") {', 'if (gMulti(data) && data.kind !== "magnat" && data.kind !== "sea2" && data.status !== "invite") {')
rep('const ops = before && gMulti(data) && data.kind !== "magnat" ? fxDiff(before, data) : [];', 'const ops = before && gMulti(data) && data.kind !== "magnat" && data.kind !== "sea2" ? fxDiff(before, data) : [];')
rep('''    if (data.kind === "sea" && before && changed) seaDiff(before, data);''', '''    if (data.kind === "sea" && before && changed) seaDiff(before, data);
    // 2 на 2: флоты своей команды (мой и напарника); пока идёт расстановка — свежие при каждом обновлении
    if (data.kind === "sea2" && ["active", "done"].includes(data.status) && (G.s2For !== data.id || !G.s2Ours || data.state?.phase === "place")) { const { data: f, error: fe } = await sb.rpc("sea2_ours", { g: data.id }); if (!fe) { G.s2Ours = f || {}; G.s2For = data.id; } }
    if (data.kind === "sea2" && before && changed) s2Diff(before, data);''')
rep('''    if (gKind() === "sea") return drawSea();''', '''    if (gKind() === "sea") return drawSea();
    if (gKind() === "sea2" && !["invite", "declined"].includes(G.row.status)) return drawSea2();''')

# ---------- new table: who is the mate ----------
rep('if (k === "durak" || k === "poker" || k === "magnat") return openTableSetup(k, uid);', 'if (k === "durak" || k === "poker" || k === "magnat" || k === "sea2") return openTableSetup(k, uid);')
rep('const maxF = k === "magnat" ? 5 : 7;', 'const maxF = k === "magnat" ? 5 : k === "sea2" ? 3 : 7; let mate = pre || null;')
rep('const goTxt = () => (!sel.size ? "выбери, кого позвать" :', 'const goTxt = () => (k === "sea2" ? (sel.size < 3 ? `выбери ещё ${3 - sel.size}` : `позвать троих · ${personOf(mate).nick} с тобой`) : !sel.size ? "выбери, кого позвать" :')
rep('''${k === "magnat" ? "Дачный магнат · участки, домики, сделки" : k === "poker" ? "Ривер · 2 карты в руке, 5 на столе" : "Дурак · подкидной · 52 карты"}</div>
        <h2 class="h2">Кого зовём за стол?</h2><small>до ${maxF} друзей · ${sel.size ? `выбрано ${sel.size}` : "выбери хотя бы одного"}</small></div></div>''',
    '''${k === "sea2" ? "Морской бой 2 на 2 · поле 14×14, по 20 кораблей" : k === "magnat" ? "Дачный магнат · участки, домики, сделки" : k === "poker" ? "Ривер · 2 карты в руке, 5 на столе" : "Дурак · подкидной · 52 карты"}</div>
        <h2 class="h2">${k === "sea2" ? "Кого зовём в бой?" : "Кого зовём за стол?"}</h2><small>${k === "sea2" ? `напарник и двое соперников · ${sel.size ? `выбрано ${sel.size} из 3` : "выбери троих"}` : `до ${maxF} друзей · ${sel.size ? `выбрано ${sel.size}` : "выбери хотя бы одного"}`}</small></div></div>
      ${k === "sea2" && sel.size ? `<div class="ts-mate" role="group" aria-label="Напарник"><span class="ts-lab">Кто с тобой в команде?</span>${[...sel].map((id) => `<button type="button" data-tmate="${id}" aria-pressed="${id === mate}">${avaP({ ...personOf(id), id })}<b>${esc(personOf(id).nick)}</b></button>`).join("")}</div>` : ""}''')
rep('<button class="pill wide ts-go" type="button" data-tgo ${sel.size ? "" : "disabled"}>${goTxt()}</button>', '<button class="pill wide ts-go" type="button" data-tgo ${(k === "sea2" ? sel.size === 3 : sel.size) ? "" : "disabled"}>${goTxt()}</button>')
rep('const g0 = v.querySelector("[data-tgo]"); g0.disabled = !sel.size; g0.textContent = goTxt(); };', 'const g0 = v.querySelector("[data-tgo]"); g0.disabled = !(k === "sea2" ? sel.size === 3 && mate : sel.size); g0.textContent = goTxt(); };')
rep('''      const ch0 = e.target.closest("[data-tcheat]");''', '''      const mt0 = e.target.closest("[data-tmate]"); if (mt0) { mate = mt0.dataset.tmate; haptic("tap"); return sync(); }
      const ch0 = e.target.closest("[data-tcheat]");''')
rep('''if (sel.size >= maxF) return toast(k === "magnat" ? "В магната играют до 6 человек" : "За столом максимум 8 человек"); sel.add(id); }
        r0.setAttribute''', '''if (sel.size >= maxF) return toast(k === "sea2" ? "В 2 на 2 зовут троих: напарника и двоих соперников" : k === "magnat" ? "В магната играют до 6 человек" : "За столом максимум 8 человек"); sel.add(id); }
        if (k === "sea2" && !sel.has(mate)) mate = [...sel][0] || null;
        r0.setAttribute''')
rep('''        if (v.dataset.busy) return; v.dataset.busy = "1";
        const ids = [...sel], planAt''', '''        if (k === "sea2" && (sel.size !== 3 || !mate)) { return toast("Позови троих и выбери напарника"); }
        if (v.dataset.busy) return; v.dataset.busy = "1";
        const ids = [...sel], planAt''')
rep('{ k, opps: ids, o: k === "durak" ? { cheat } :', '{ k, opps: ids, o: k === "sea2" ? { mate } : k === "durak" ? { cheat } :')
rep('const what = k === "magnat" ? "сыграть в Дачного магната"', 'const what = k === "sea2" ? "сыграть в морской бой 2 на 2" : k === "magnat" ? "сыграть в Дачного магната"')

# ---------- lobby for four ----------
rep('${r.kind === "poker" ? "стол на компанию" : r.kind === "magnat" ? "2–6 дачников" : "подкидной"}', '${r.kind === "sea2" ? "2 на 2" : r.kind === "poker" ? "стол на компанию" : r.kind === "magnat" ? "2–6 дачников" : "подкидной"}')
rep('<small>${r.kind === "magnat" ? `У всех по 1500', '<small>${r.kind === "sea2" ? "Две команды по двое · у команды поле 14×14 и 20 кораблей · стреляют двое одной команды, потом двое другой · попал — стреляй ещё" : r.kind === "magnat" ? `У всех по 1500')
rep('<small>${u === r.a ? "собрал стол · " : ""}', '<small>${r.kind === "sea2" ? (ps.indexOf(u) < 2 ? `команда ${hostNick} · ` : "соперники · ") : ""}${u === r.a ? "собрал стол · " : ""}')
rep('<p class="lob-note">${dead ? "Никто не сел — можно собрать новый стол." : plan ?', '<p class="lob-note">${r.kind === "sea2" && !dead ? `Бой начнётся сам, когда сядут все четверо${inN < 4 ? ` · ждём ${4 - inN}` : ""}.${host && gNoShow(r).length ? " Кто не может — замени его, команда останется той же." : ""}` : dead ? "Никто не сел — можно собрать новый стол." : plan ?')
rep('<button class="pill" type="button" data-lbstart ${inN >= 2 ? "" : "disabled"}>${plan ? "начать раздачу" : "начать"} · ${inN} ${plural(inN, "игрок", "игрока", "игроков")}</button>',
    '${r.kind === "sea2" ? "" : `<button class="pill" type="button" data-lbstart ${inN >= 2 ? "" : "disabled"}>${plan ? "начать раздачу" : "начать"} · ${inN} ${plural(inN, "игрок", "игрока", "игроков")}</button>`}')
rep('const gMaxP = (r) => (r.kind === "magnat" ? 6 : 8);', 'const gMaxP = (r) => (r.kind === "magnat" ? 6 : r.kind === "sea2" ? 4 : 8);')

# ---------- placing clock, taps, buttons ----------
rep('''      const left = SEA_PLACE_MS - (Date.now() - new Date(r.updated_at).getTime()), sec = Math.max(0, Math.ceil(left / 1000)), mine = !r.state?.ready?.[me.id];''',
    '''      const PM = r.kind === "sea2" ? SEA2_PLACE_MS : SEA_PLACE_MS, left = PM - (Date.now() - new Date(r.updated_at).getTime()), sec = Math.max(0, Math.ceil(left / 1000)), mine = !r.state?.ready?.[me.id];''')
rep('<i style="width:${Math.max(0, Math.min(100, (left / SEA_PLACE_MS) * 100))}%"></i><span>На расстановку', '<i style="width:${Math.max(0, Math.min(100, (left / PM) * 100))}%"></i><span>На расстановку')
rep('''  const seaTap = (b, c) => {
''', '''  const seaTap = (b, c) => {
    if (gKind() === "sea2") return s2Tap(b, c);
''')
rep('''    if (b.hasAttribute("data-seamix")) {''', '''    if (b.hasAttribute("data-seamix") && gKind() === "sea2") { G.s2Draft = s2Random(s2MateCells()); G.s2Sel = null; G.seaDropAt = Date.now(); haptic("tap"); sfx("deal"); return drawSea2(); }
    if (b.hasAttribute("data-seamix")) {''')
rep('''    if (b.hasAttribute("data-seago")) return seaGo();''', '''    if (b.hasAttribute("data-seago")) return gKind() === "sea2" ? s2Go() : seaGo();''')

# ---------- the game itself ----------
GAME = r'''  /* ---------- «Морской бой 2 на 2»: у команды одно поле 14×14 и два флота; стреляют двое одной команды, потом двое другой ---------- */
  const S2N = 14, S2_LET = "АБВГДЕЖЗИКЛМНО";
  const s2Near = (a, b) => Math.abs(Math.floor(a / S2N) - Math.floor(b / S2N)) <= 1 && Math.abs((a % S2N) - (b % S2N)) <= 1;
  const s2Vert = (s) => s.length > 1 && s[1] - s[0] === S2N;
  const s2Ship = (head, len, v) => { const r = Math.floor(head / S2N), c = head % S2N; if (head < 0 || head >= S2N * S2N || (v ? r + len > S2N : c + len > S2N)) return null; return Array.from({ length: len }, (_, i) => head + i * (v ? S2N : 1)); };
  const s2ShipAt = (cell, len, v) => { let r = Math.floor(cell / S2N), c = cell % S2N; if (v) r = Math.min(r, S2N - len); else c = Math.min(c, S2N - len); return s2Ship(r * S2N + c, len, v); };
  // block — клетки кораблей напарника: свои корабли их не касаются даже углами
  const s2Fits = (ships, cells, skip = -1, block = []) => !!cells && cells.every((y) => !block.some((x) => s2Near(x, y))) && ships.every((s, i) => i === skip || s.every((x) => cells.every((y) => !s2Near(x, y))));
  const s2Random = (block = []) => {
    for (let t = 0; t < 300; t++) { const out = []; let ok = true;
      for (const len of SEA_SIZES) { let put = false;
        for (let k = 0; k < 600 && !put; k++) { const cells = s2Ship(Math.floor(Math.random() * S2N * S2N), len, Math.random() < 0.5); if (s2Fits(out, cells, -1, block)) { out.push(cells); put = true; } }
        if (!put) { ok = false; break; } }
      if (ok) return out; }
    return null;
  };
  const s2Team = (r, u) => +(r?.state?.teams?.[u] ?? (gPlayers(r).indexOf(u) < 2 ? 0 : 1));
  const s2Mate = (r) => gPlayers(r).find((u) => u !== me.id && s2Team(r, u) === s2Team(r, me.id));
  const s2MateCells = () => { const m = s2Mate(G.row); return ((G.s2For === G.row?.id && G.s2Ours?.[m]) || []).flat(); };
  const S2_SIZES = SEA_SIZES.flatMap((n) => [n, n]);
  const s2Tally = (sunk) => { const k = {}; (sunk || []).forEach((s) => (k[s.length] = (k[s.length] || 0) + 1));
    return `<span class="sea-tally s2-tally" aria-hidden="true">${S2_SIZES.map((n) => { const dead = k[n] > 0 && k[n]--; return `<i class="${dead ? "dead" : ""}">${"<b></b>".repeat(n)}</i>`; }).join("")}</span>`; };
  const s2Diff = (a, b) => { const s0 = a.state || {}, s1 = b.state || {}, myT = s2Team(b, me.id);
    if (s0.phase === "place" && s1.phase === "fire") { G.seaStart = Date.now(); sfx("ping"); haptic("card"); }
    if (s1.last && (s1.n || 0) !== (s0.n || 0)) { const f = { mine: +s1.last.t === myT, c: s1.last.c, res: s1.last.res, at: Date.now() }; G.s2Fresh = f; seaPlayFx(f); }
    if (s1.skip && JSON.stringify(s1.skip) !== JSON.stringify(s0.skip || null)) toast(s1.skip.by === me.id ? "Ты не выстрелил за минуту — ход ушёл дальше" : `${personOf(s1.skip.by).nick} не выстрелил за минуту — ход ушёл дальше`);
    if (b.status === "active" && b.turn === me.id && a.turn !== me.id) sfx("turn", 0.7);
    if (a.status === "active" && b.status === "done") setTimeout(() => sfx(+s1.wt === myT ? "win" : "lose"), 900);
  };
  const s2Board = (o) => { const N = S2N, P = 100 / N, mk = o.marks || {}, fr = o.fresh;
    const cells = Array.from({ length: N * N }, (_, c) => { const m = mk[c], can = o.target && !m;
      return `<button type="button" class="sea-c${m ? " m-" + m : ""}${fr && fr.c === c ? " fresh" : ""}${can ? " can" : ""}" data-b="${o.id}" data-sc="${c}"${o.target || o.place ? "" : ` tabindex="-1"`} aria-label="${S2_LET[c % N]}${Math.floor(c / N) + 1}${m === "h" ? ", ранен" : m === "k" ? ", потоплен" : m ? ", мимо" : ""}">${m ? `<i class="mk"></i>` : ""}</button>`; }).join("");
    const ship = ({ s, cls = "", i = -1 }, k) => { const v = s2Vert(s), r = Math.floor(s[0] / N), c = s[0] % N;
      return `<span class="sea-ship len${s.length} ${v ? "v" : "h"} ${cls}${i >= 0 && o.sel === i ? " sel" : ""}" style="left:${c * P}%;top:${r * P}%;width:${(v ? 1 : s.length) * P}%;height:${(v ? s.length : 1) * P}%;--i:${k}"><i></i></span>`; };
    return `<div class="sea-frame n14${o.sm ? " sm" : ""}${o.target ? " tgt" : ""}${o.place ? " place" : ""}"><div class="sea-let" aria-hidden="true">${[...S2_LET].map((x) => `<span>${x}</span>`).join("")}</div><div class="sea-num" aria-hidden="true">${Array.from({ length: N }, (_, i) => `<span>${i + 1}</span>`).join("")}</div><div class="sea-grid${o.shake ? " shake" + (o.shake === "k" ? " big" : "") : ""}" id="sea-${o.id}"><div class="sea-water"></div>${(o.ships || []).map(ship).join("")}${o.radar ? `<div class="sea-radar"></div>` : ""}<div class="sea-cells">${cells}</div>${o.flash ? `<div class="sea-flash ${o.flash.cls}">${o.flash.text}</div>` : ""}</div></div>`;
  };
  const drawSea2 = () => {
    const box = $("gameBox"); if (!box || S.view !== "game") return;
    const r = G.row, st = r.state || {}, ps = gPlayers(r), myT = s2Team(r, me.id), enT = 1 - myT, mate = s2Mate(r);
    const done = r.status === "done", phase = r.status === "declined" ? "off" : st.phase || "place", iReady = !!st.ready?.[me.id];
    const ours = G.s2For === r.id ? G.s2Ours || {} : {}, mateShips = (done ? st.fleets?.[mate] : ours[mate]) || [];
    if (phase === "place" && !iReady && (G.s2DraftFor !== r.id || !G.s2Draft)) { G.s2Draft = s2Random(mateShips.flat()); G.s2DraftFor = r.id; G.s2Sel = null; G.seaDropAt = Date.now(); }
    // напарник поставил корабли, пока я двигал свои: если задели — переставляю мои
    if (phase === "place" && !iReady && G.s2Draft && mateShips.length && !G.s2Draft.every((s) => s2Fits([], s, -1, mateShips.flat()))) {
      G.s2Draft = s2Random(mateShips.flat()); G.s2Sel = null; G.seaDropAt = Date.now(); toast(`${personOf(mate).nick} поставил корабли рядом с твоими — я переставил твои`); }
    const myShips = phase === "place" && !iReady ? G.s2Draft || [] : ours[me.id] || st.fleets?.[me.id] || [];
    const shotsE = st.shots?.[myT] || {}, shotsUs = st.shots?.[enT] || {}, sunkE = st.sunk?.[myT] || [], sunkUs = st.sunk?.[enT] || [];
    const myTurn = phase === "fire" && r.status === "active" && r.turn === me.id, won = done && +st.wt === myT;
    const enemies = ps.filter((u) => s2Team(r, u) === enT), enemyFleet = done ? enemies.flatMap((u) => st.fleets?.[u] || []) : [];
    const fr = G.s2Fresh && Date.now() - G.s2Fresh.at < 1500 ? G.s2Fresh : null, fE = fr?.mine ? fr : null, fM = fr && !fr.mine ? fr : null;
    const drop = G.seaDropAt && Date.now() - G.seaDropAt < 900, startFx = G.seaStart && Date.now() - G.seaStart < 2400;
    const turnU = r.status === "active" && phase === "fire" ? r.turn : null, turnT = turnU ? s2Team(r, turnU) : null;
    // порядок выстрелов: двое одной команды, потом двое другой
    const ord = st.order?.length ? st.order : [...ps.filter((u) => s2Team(r, u) === myT), ...enemies];
    const teamBox = (t) => { const us = ord.filter((u) => s2Team(r, u) === t), left = 20 - (t === myT ? sunkUs : sunkE).length;
      return `<div class="s2-team ${t === myT ? "us" : "them"}${turnT === t ? " act" : ""}"><span class="s2-th"><b>${t === myT ? "Твоя команда" : "Соперники"}</b>${phase === "fire" || done ? `<small>${left} ${plural(left, "корабль", "корабля", "кораблей")} на плаву</small>` : ""}</span>
        ${us.map((u) => `<span class="s2-p${u === turnU ? " now" : ""}">${avaP({ ...personOf(u), id: u })}<span><b>${u === me.id ? "Ты" : esc(personOf(u).nick)}</b><small>${phase === "place" ? (st.ready?.[u] ? "флот готов" : "расставляет") : u === turnU ? "стреляет" : `${ord.indexOf(u) + 1}-й в очереди`}</small></span></span>`).join("")}
        ${phase === "fire" || done ? s2Tally(t === myT ? sunkUs : sunkE) : ""}</div>`; };
    let line;
    if (phase === "off") line = "Партия отменена";
    else if (done) line = won ? `+6 XP каждому${r.result === "resign" ? " · соперники сдались" : r.result === "timeout" ? " · у соперников вышло время" : ""}` : `Победили ${enemies.map((u) => esc(personOf(u).nick)).join(" и ")} · тебе +2 XP`;
    else if (phase === "place") line = iReady ? (st.ready?.[mate] ? "Ваш флот на позиции. Ждём соперников…" : `Твой флот готов. Ждём ${esc(personOf(mate).nick)}…`) : G.s2Sel != null ? "Нажми клетку — корабль встанет туда. Ещё раз на корабль — повернуть" : "Нажми на свой корабль, чтобы передвинуть или повернуть его";
    else if (myTurn) line = st.last?.by === me.id && st.last.res !== "m" ? (st.last.res === "k" ? "Потопил! Стреляй ещё" : "Попал! Стреляй ещё") : "Твой залп — выбери клетку";
    else line = turnU === mate ? `Стреляет напарник ${esc(personOf(mate).nick)}…` : turnU ? `Стреляет ${esc(personOf(turnU).nick)}…` : "Ждём выстрела…";
    const flash = (f, mine) => (f && f.res !== "m" ? { cls: f.res, text: f.res === "k" ? (mine ? "Потоплен!" : "Наш корабль потоплен") : mine ? "Ранил!" : "Попадание!" } : null);
    const newSunk = fE?.res === "k" ? sunkE.find((x) => x.includes(fE.c)) : null;
    const enemyB = () => s2Board({ id: "e", target: myTurn, radar: myTurn, marks: shotsE, fresh: fE, shake: fE && fE.res !== "m" ? fE.res : null,
      flash: startFx ? { cls: "start", text: `К бою!<small>${+st.first === myT ? "Первой стреляет твоя команда" : "Первыми стреляют соперники"}</small>` } : flash(fE, true),
      ships: [...sunkE.map((x) => ({ s: x, cls: "sunk enemy" + (x === newSunk ? " new" : "") })), ...enemyFleet.filter((x) => !sunkE.some((y) => y[0] === x[0])).map((x) => ({ s: x, cls: "ghost" }))] });
    const ourB = (o) => s2Board({ id: "m", marks: shotsUs, fresh: fM, shake: fM && fM.res !== "m" ? fM.res : null, flash: flash(fM, false), ...o,
      ships: [...mateShips.map((x) => ({ s: x, cls: "mate" + (x.every((c) => shotsUs[c] === "k") ? " sunk" : "") })),
        ...myShips.map((x, i) => ({ s: x, i: phase === "place" && !iReady ? i : -1, cls: (x.every((c) => shotsUs[c] === "k") ? "sunk" : "") + (drop ? " drop" : "") }))] });
    let body;
    if (phase === "off") body = `<div class="g-line">${line}</div>`;
    else if (phase === "place") body = `<div class="sea-step"><b>${iReady ? "Флот готов" : "Расставь свой флот"}</b><small>${iReady ? "Бой начнётся, когда флоты расставят все четверо. Какая команда стреляет первой, решит жребий" : `Поле у тебя с ${esc(personOf(mate).nick)} одно на двоих. Твои 10 кораблей не касаются даже углами ни друг друга, ни кораблей напарника${mateShips.length ? " — его корабли уже на поле, бледные" : ""}`}</small></div>
        ${teamBox(myT)}${ourB({ place: !iReady, sel: G.s2Sel, radar: iReady })}<div class="g-line">${line}</div><div class="g-clock" id="seaClock"></div>`;
    else body = `${done ? `<div class="sea-end ${won ? "win" : "lose"}"><b>${won ? "Победа команды!" : "Наш флот на дне"}</b><small>${line}</small></div>` : ""}
        ${teamBox(enT)}${enemyB()}${done ? "" : `<div class="g-line ${myTurn ? "mine" : ""}">${line}</div>`}${r.status === "active" ? `<div class="g-clock" id="gClock"></div>` : ""}
        <div class="sea-mine"><span class="sea-cap">Наши воды</span>${ourB({ sm: true })}</div>${teamBox(myT)}`;
    const acts = phase === "place" && !iReady && r.status === "active" ? `<button class="pill ghost" type="button" data-seamix>перемешать</button><button class="pill" type="button" data-seago>в бой!</button>`
      : done || phase === "off" ? `<button class="pill" type="button" data-gnew2="sea2">новая партия</button>` : "";
    const resign = r.status === "active" ? `<button class="pill sm ghost" type="button" data-gresign>сдаться</button>` : "";
    box.innerHTML = `<div class="g-wrap g-sea g-sea2"><div class="g-title"><span class="gt-code">SEA2 · 2 на 2</span><b>Морской бой</b></div>${body}<div class="g-acts">${acts}${resign}<button class="pill sm ghost" type="button" data-gworld>к играм</button></div></div>`;
    moveClock(); seaPlaceClock(); mountGameChat(); fxAfterDraw();
  };
  const s2Tap = (b, c) => {
    const r = G.row, st = r?.state || {};
    if (b === "e") return st.phase === "fire" ? s2Fire(c) : null;
    if (b !== "m" || r.status !== "active" || st.phase !== "place" || st.ready?.[me.id] || !G.s2Draft) return;
    const D = G.s2Draft, blk = s2MateCells(), i = D.findIndex((x) => x.includes(c));
    if (i >= 0) {
      if (G.s2Sel === i && D[i].length > 1) { const n = s2ShipAt(D[i][0], D[i].length, !s2Vert(D[i]));
        if (s2Fits(D, n, i, blk)) { D[i] = n; haptic("tap"); sfx("flip"); } else toast("Тут не развернуть — мешает край или соседний корабль"); }
      else { G.s2Sel = i; haptic("tap"); }
      return drawSea2();
    }
    if (G.s2Sel == null) return toast("Сначала нажми на свой корабль");
    const sh = D[G.s2Sel], n = s2ShipAt(c, sh.length, s2Vert(sh));
    if (s2Fits(D, n, G.s2Sel, blk)) { D[G.s2Sel] = n; G.s2Sel = null; haptic("tap"); sfx("card"); } else toast("Сюда не встанет: корабли не касаются даже углами — и с кораблями напарника тоже");
    drawSea2();
  };
  const s2Go = async () => { const D = G.s2Draft; if (!D || G.busy) return;
    G.busy = true; const { error } = await sb.rpc("sea2_place", { g: G.row.id, ships: D }); G.busy = false;
    if (error) {
      if (/touches mate/.test(error.message)) { G.s2Draft = null; await refreshGame(); drawSea2(); return toast("Напарник только что поставил корабли рядом — я переставил твои, проверь и жми «в бой»"); }
      return toast(/bad fleet/.test(error.message) ? "Флот стоит неправильно — нажми «перемешать»" : /already/.test(error.message) ? "Флот уже на позиции" : /not now/.test(error.message) ? "Расстановка уже закончилась" : "Не получилось: " + humanErr(error));
    }
    haptic("card"); sfx("ping"); refreshGame();
  };
  const s2Fire = async (c) => {
    if (G.busy) return; const r = G.row, shots = r.state?.shots?.[s2Team(r, me.id)] || {};
    if (shots[c]) return toast("Сюда уже стреляли");
    if (r.turn !== me.id) return toast(r.turn === s2Mate(r) ? "Сейчас стреляет напарник" : "Сейчас стреляют соперники");
    haptic("tap"); document.querySelector(`#sea-e [data-sc="${c}"]`)?.classList.add("aim");
    G.busy = true; const { error } = await sb.rpc("sea2_fire", { g: r.id, c }); G.busy = false;
    if (error) toast(/not your turn/.test(error.message) ? "Сейчас не твой выстрел" : /already/.test(error.message) ? "Сюда уже стреляли" : "Не получилось: " + humanErr(error));
    refreshGame();
  };
  /* ---------- «Дачный магнат»: участки Пхукета на 2–6 дачников, всё решает сервер ---------- */'''
rep('''  /* ---------- «Дачный магнат»: участки Пхукета на 2–6 дачников, всё решает сервер ---------- */''', GAME)

# ---------- styles ----------
rep('''.sea-mine { display: grid;''', '''.sea-frame.n14 .sea-let { grid-template-columns: repeat(14, 1fr); } .sea-frame.n14 .sea-num { grid-template-rows: repeat(14, 1fr); }
.sea-frame.n14 .sea-cells { grid-template-columns: repeat(14, minmax(0, 1fr)); grid-template-rows: repeat(14, minmax(0, 1fr)); }
.sea-frame.n14 .sea-let span, .sea-frame.n14 .sea-num span { font-size: 9px; } .sea-frame.n14.sm { max-width: 290px; } .sea-frame.n14.sm span { font-size: 7px; }
.sea-frame.n14 .sea-ship, html.ui2 .sea-frame.n14 .sea-ship { padding: .75%; }
.sea-ship.mate i { opacity: .55; filter: saturate(.55); } .sea-ship.mate.sunk i { opacity: .9; filter: none; }
.s2-team { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 14px; padding: 10px 12px; border-radius: 16px; background: #F3F6FD; color: var(--navy-ink); }
.s2-team.act { background: #FFF6D6; box-shadow: inset 0 0 0 2px #FFC83D; }
.s2-th { flex: 1 0 100%; display: flex; justify-content: space-between; gap: 8px; } .s2-th b { font: 800 13px/1.2 var(--f-body); } .s2-th small { font: 600 12px/1.2 var(--f-body); color: var(--muted); }
.s2-p { display: flex; align-items: center; gap: 8px; min-width: 0; } .s2-p > span:last-child { display: grid; gap: 1px; min-width: 0; }
.s2-p b { font: 800 14px/1.2 var(--f-body); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .s2-p small { font: 600 11.5px/1.2 var(--f-body); color: var(--muted); }
.s2-p.now b { color: #0A3BFF; } .s2-team .s2-tally { flex: 1 0 100%; justify-content: flex-start; max-width: none; }
.ts-mate { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; } .ts-mate .ts-lab { flex: 1 0 100%; font: 700 13px/1.3 var(--f-body); color: var(--navy-ink); }
.ts-mate button { display: flex; align-items: center; gap: 7px; padding: 4px 12px 4px 4px; border: 0; border-radius: 99px; background: #F3F6FD; font: 700 13px/1 var(--f-body); color: var(--navy-ink); cursor: pointer; }
.ts-mate button[aria-pressed="true"] { background: #0A3BFF; color: #fff; }
.sea-mine { display: grid;''')
rep('''html.ui2[data-v="game"][data-g="sea"] { --sky1: #1E7BE0; --sky2: #0C55B4; --sky-ink: #fff; }''', '''html.ui2[data-v="game"][data-g="sea"], html.ui2[data-v="game"][data-g="sea2"] { --sky1: #1E7BE0; --sky2: #0C55B4; --sky-ink: #fff; }''')

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("ok", n0, "->", s.count("\n"))

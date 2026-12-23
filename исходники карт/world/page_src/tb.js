  /* ---------- 23.12 партия за настоящим столом: скрытая доска остаётся «мозгом», мир получает простой снимок и рисует его предметами ---------- */
  // TB.kinds[вид] = (v) => дополнить снимок v своими полями (правила берём из G и готовых функций, ничего не пересчитываем)
  const TB = { kinds: {}, last: "", end: null, id: null, ob: null, tm: 0, raf: 0,
    // Элемент скрытой доски, по которому «нажимают» из мира
    act(s) { if (s === "!resign") return TB.resign(); if (s === "!close") return dwBoardOff(); const el = $("gameBox").querySelector(s); if (!el) return false; el.click(); TB.soon(); return true; },
    resign: async () => { const r = G.row; if (!r) return; const quit = r.status === "invite"; const { error } = await sb.rpc("game_resign", { g: r.id }); if (error) return toast("Не получилось: " + humanErr(error)); if (quit) { loadMyGames().catch(() => {}); return dwBoardOff(); } refreshGame(); },
    // 16-ричный мусор и длинные строки в мир не отдаём: ник — как в приложении
    seat(u, r) { const b = r?.state?.bots?.[u], p = b ? null : personOf(u); return { id: u, nick: (b && (b.nick || b.n || (typeof b === "string" ? b : ""))) || p?.nick || "Бот", me: u === me.id, act: false, bot: !!b, note: "" }; },
    snap() {
      const L = G.local, r = G.row, k = gKind(); if (!L && !r) return null; if (!GAMES_W[k] || k === "shron") return { id: String(gameId), k, seats: [], flat: true };
      if (L && String(gameId).split(":")[1] !== k) return null; /* новая партия ещё открывается, G.local пока от прошлой */
      const v = { id: L ? String(gameId) : r.id, k, name: GAMES_W[k].name, left: null, btns: [], line: "", demo: !!G.demo };
      if (L) {
        const over = L.over, mine = !L.bot || (L.turn || "w") !== L.bot; v.st = over ? "done" : "active"; v.local = true;
        v.seats = [{ id: me.id, nick: me.nick, me: true, act: !over && mine && (!!L.bot || (L.turn || "w") === "w"), note: "" }, L.bot ? { id: "bot", nick: "Тренер Мяч", bot: true, act: !over && !mine, note: "" } : { id: "guest", nick: "Гость", guest: true, act: !over && (L.turn || "w") !== "w", note: "" }];
        v.line = over ? "Партия окончена" : L.bot ? (mine ? "Твой ход" : "Бот думает") : `Ходит ${v.seats[v.seats[1].act ? 1 : 0].nick}`;
        v.btns = [{ t: over ? "Ещё раз" : "Заново", s: "[data-grestart]", main: !!over, ...(over ? {} : { ask: "Точно заново?" }) }];
        return v;
      }
      const lb = { ...(r.lobby || {}) }, ps = gPlayers(r), host = r.a === me.id, multi = gMulti(r);
      ps.forEach((u) => { if (lb[u] === "invited" && !invFresh(r, u)) lb[u] = "expired"; });
      v.st = r.status === "invite" ? "invite" : r.status === "active" ? "active" : "done"; v.dead = r.status === "declined"; v.res = r.result || null; v.ver = r.ver;
      v.seats = ps.filter((u) => u === me.id || !["declined", "expired"].includes(lb[u]) || v.st !== "invite").map((u) => { const s = TB.seat(u, r); if (v.st === "invite" && u !== r.a && (multi ? lb[u] !== "in" : true)) s.st = "wait"; if (v.st === "active") s.act = r.turn === u; if (v.st === "done" && r.winner) s.win = r.winner === u; return s; });
      if (v.st === "active" && !G.demo && r.turn) v.left = Math.max(0, Math.ceil((MOVE_MS - (Date.now() - new Date(r.updated_at).getTime())) / 1000));
      const nick = (u) => personOf(u).nick, inN = ps.filter((u) => lb[u] === "in").length;
      if (v.st === "invite") {
        const invited = multi ? lb[me.id] === "invited" : r.b === me.id, opp = v.seats.find((s) => s.st === "wait" && !s.me);
        if (invited) { v.line = `${nick(r.a)} зовёт сыграть`; v.btns = [{ t: "Играть", s: "[data-gaccept]", main: true }, { t: "Не могу", s: "[data-gdecline]" }]; }
        else if (multi) { const e = $("gameBox").querySelector("[data-lbstart]"); v.line = `За столом ${inN} из ${ps.length}`; if (host) { if (e) v.btns.push({ t: "Начать", s: "[data-lbstart]", main: true, off: e.disabled }); if ($("gameBox").querySelector("[data-lbadd]")) v.btns.push({ t: "Позвать ещё", s: "[data-lbadd]" }); } v.btns.push({ t: host ? "Отменить" : "Выйти", s: "!resign", ask: host ? "Точно отменить?" : "Точно выйти?" }); }
        else { v.line = `Ждём: ${opp?.nick || "соперник"}`; v.btns = [{ t: "Отменить", s: "!resign", ask: "Точно отменить?" }]; }
      } else if (v.st === "active") { const a = v.seats.find((s) => s.act); v.line = a?.me ? "Твой ход" : a ? `Ходит ${a.nick}` : "Партия идёт"; v.btns = ps.includes(me.id) ? [{ t: "Сдаться", s: "!resign", ask: "Точно сдаться?" }] : []; }
      else {
        const why = r.result === "resign" ? (r.winner === me.id ? " Соперник сдался" : "") : r.result === "timeout" ? " Время вышло" : "";
        v.line = v.dead ? (r.result === "expired" ? "Никто не ответил за 10 минут" : "Партия отменена") : r.result === "draw" ? "Ничья! +10 XP" : r.winner === me.id ? `Ты победил! +20 XP.${why}` : r.winner ? `Победил ${nick(r.winner)}, тебе +7 XP.${why}` : "Партия окончена";
        const b = v.dead ? null : $("gameBox").querySelector("[data-grm]"); if (b) { const g = G.rm?.for === r.id ? G.rm.g : null; v.btns = [{ t: g && g.a !== me.id ? "Принять реванш" : "Реванш", s: "[data-grm]", main: true }]; }
      }
      // чат партии: только живые соперники, последние слова — пузырями над головой
      if (!G.demo && ps.includes(me.id) && v.st !== "invite" && gcOthers(r).length) { v.chat = true; if (GC.gid === r.id) v.msgs = GC.msgs.slice(-3).map((m) => ({ k: String(gcKey(m)), u: m.from_id, t: String(m.body || "").slice(0, 200) })); }
      return v;
    },
    // отдать миру свежий снимок: только если что-то поменялось; время мир отсчитывает сам
    push() {
      TB.raf = 0; if (!DWG.board || !DWG.g?.play || S.view !== "game") return; const box = $("gameBox");
      let v = null; try { v = TB.snap(); if (v && !v.flat) TB.kinds[v.k]?.(v); } catch (e) { console.warn("tb", e); v = v ? { ...v, flat: true } : null; }
      if (!v) { if (box.querySelector(".wait")) return; const h = box.querySelector("h2")?.textContent; if (!h) return; if (box.querySelector("[data-regame]")) return dwFlat(); toast(h); return dwBoardOff(); }
      const { left, ...q } = v, s = JSON.stringify(q), end = left == null ? null : Date.now() + left * 1000; if (s === TB.last && (end == null) === (TB.end == null) && (end == null || Math.abs(end - TB.end) < 2500)) return;
      TB.last = s; TB.end = end; TB.v = v; if (v.flat || TB.no?.has(v.k)) return dwFlat(); DWG.g.play(v);
    },
    soon() { if (!TB.raf) TB.raf = setTimeout(TB.push, 16); },
    on() { TB.off(); BOT.cap = 420; TB.last = ""; TB.end = null; TB.ob = new MutationObserver(TB.soon); TB.ob.observe($("vGame"), { childList: true, subtree: true, attributes: true, attributeFilter: ["disabled"] }); TB.tm = setInterval(TB.push, 1000); TB.soon(); },
    off() { BOT.cap = 1500; TB.ob?.disconnect(); TB.ob = null; clearInterval(TB.tm); clearTimeout(TB.raf); TB.raf = 0; TB.last = ""; TB.v = null; },
    get gid() { return gameId; } };

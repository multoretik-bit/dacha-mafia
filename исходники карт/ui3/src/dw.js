  /* ---------- 22.12 Dacha World: игра на острове. Открыта всем: средняя вкладка сразу ведёт на остров, все мини-игры внутри ---------- */
  const DW_V="18"; const DWG = { g: null, busy: false, fail: false, board: null, was: null, seen: new Set() };
  const dwCan = () => !!me && !!sb;
  const dwCard = () => { const box = $("hubOnline"); if (!box || !u3On() || !me) return; box.querySelector(".dw-card")?.remove();
    if (dwCan()) box.insertAdjacentHTML("afterbegin", `<button class="dw-card" type="button" data-dw><img src="world/icon.webp?v=${DW_V}" alt="" draggable="false"><b>Dacha World</b><small>Домик на Пхукете, дачные зомби и друзья рядом</small><i>Играть</i></button>`); };
  // на компьютере игра сразу во весь экран: в Телеграме — его командой, в браузере — обычной
  const dwPC = matchMedia("(hover:hover) and (pointer:fine)").matches, dwFull = { mine: false, on: () => !!(tg?.isFullscreen || document.fullscreenElement),
    set(v) { try { if (inTG && tg?.isVersionAtLeast?.("8.0") && tg.requestFullscreen) { if (v !== !!tg.isFullscreen) v ? tg.requestFullscreen() : tg.exitFullscreen(); } else if (v) document.fullscreenElement || document.documentElement.requestFullscreen?.()?.catch?.(() => {}); else if (document.fullscreenElement) document.exitFullscreen()?.catch?.(() => {}); } catch {} }, toggle() { const v = !this.on(); this.mine = v; this.set(v); } };
  const dwOpen = async (from, tab, mode, shop) => { if (DWG.g || DWG.busy || !dwCan()) return; DWG.busy = true; haptic("medium"); if (dwPC && !dwFull.on()) { dwFull.mine = true; dwFull.set(true); }
    // жёлтое поле с ромбами раскрывается из карточки, под ним подгружается игра
    const r = from?.getBoundingClientRect(), v = document.createElement("div"); v.className = "dw-go"; v.style.setProperty("--x", (r ? r.left + r.width / 2 : innerWidth / 2) + "px"); v.style.setProperty("--y", (r ? r.top + r.height / 2 : innerHeight / 2) + "px");
    v.innerHTML = `<img src="world/logo.webp" alt="Dacha World">`; document.body.append(v);
    const done = () => { dwBoardOff(true); const bad = DWG.bad; DWG.bad = false; DWG.g = null; window.__dw = null; if (dwFull.mine) { dwFull.mine = false; if (dwFull.on()) dwFull.set(false); } try { if (inTG && (S.view === "hub" || document.documentElement.classList.contains("u3-root"))) tg?.BackButton?.hide(); } catch {} CH.off?.(); vExit(); try { if (updateReady) applyUpdate(); } catch {} if (bad && !DWG.again) { DWG.fail = true; if (S.view !== "online") go("online"); navStack.length = 0; } DWG.again = false; };
    try { const [m] = await Promise.all([import("./world/world.js?v=" + DW_V), new Promise((ok) => setTimeout(ok, 620))]);
      const p = m.open({ sb, me: { id: me.id, nick: me.nick, tg_photo: me.tg_photo }, esc, haptic, logo: "logo-dacha-hub.webp", full: dwPC ? dwFull : null, onClose: done, onError: (e) => console.warn("dw", e), games: dwGames, chat: dwChat, browser: () => { const u = location.origin + "/"; inTG && tg?.openLink ? tg.openLink(u) : window.open(u, "_blank"); }, onFail: () => { DWG.bad = true; }, onRetry: () => { setTimeout(() => dwOpen(null, tab, mode, shop), 80); }, onAgain: () => { DWG.again = true; },
        invite: async (to) => { const { data, error } = await sb.functions.invoke("tg", { body: { action: "world_invite", to, what: "в игру Dacha World" } }); if (error || data?.error) throw error || new Error(data.error); } });
      window.__dw = DWG; try { if (inTG) tg?.BackButton?.show(); } catch {} requestAnimationFrame(() => v.remove()); DWG.g = await p; if (!document.getElementById("dw")) done(); else if (!DWG.bad) { DWG.fail = false; dwNews(); if (mode) DWG.g.mode?.(mode); else if (shop) DWG.g.shop?.(); else if (tab) DWG.g.games(tab); }
    } catch (e) { v.remove(); DWG.bad = true; done(); toast("Остров не открылся. Проверь интернет"); } finally { DWG.busy = false; } };
  $("hubOnline").addEventListener("click", (e) => { const b = e.target.closest("[data-dw]"); if (b) dwOpen(b); });
  // мини-игры внутри острова: игра просит, приложение даёт свои партии, ботов и доску
  const DW_K = (k) => (k === "sea2" ? "sea" : k), DW_IMG = (k) => `ui3/${DW_K(k)}.webp?v=1`;
  const dwInvite = async (k, u) => { const q = gMulti({ kind: k }) ? await sb.rpc("game_create", { k, opps: [u], o: {} }) : await sb.rpc("game_invite", { k, opp: u }); if (q.error) throw q.error; return q.data; };
  const dwGames = {
    list: () => Object.keys(U3_G).map((k) => ({ k, name: GAMES_W[k].name, sub: U3_G[k], about: U3_GT[k], img: DW_IMG(k), bot: !gMulti({ kind: k }), two: ["nardy", "chess", "checkers"].includes(k), multi: gMulti({ kind: k }), team: k === "sea" })),
    load: () => Promise.all([loadMyGames(), people.length ? 0 : loadPeople(), W.grate && Date.now() - (W.grateAt || 0) < 60000 ? 0 : ((W.grateAt = Date.now()), loadGamesRating())]),
    mine: () => W.games.filter((g) => GAMES_W[g.kind] && g.kind !== "shron").map((g) => { const inv = gInv(g), my = g.status === "active" && (g.turn === me.id || seaMustPlace(g)), n = gPlayers(g).length; return { id: g.id, name: GAMES_W[g.kind].name, img: DW_IMG(g.kind), who: n > 2 ? `Игроков: ${n}` : personOf(gPlayers(g).find((u) => u !== me.id)).nick, hot: inv || my, st: inv ? "Зовёт сыграть" : my ? "Твой ход" : g.status === "active" ? "Ход соперника" : "Ждём ответа" }; }).sort((a, b) => b.hot - a.hot),
    top: () => W.grate && grList("all").slice(0, 20).map((a) => ({ nick: personOf(a.u).nick, p: a.p, w: a.w, me: a.u === me.id })),
    wait: () => u3Wait().filter((g) => g.kind !== "shron").length,
    invite: dwInvite,
    accept: async (id, ok = true, quiet) => { const { error } = await sb.rpc("game_answer", { g: id, ok }); if (error) throw error; if (ok && !quiet) sb.functions.invoke("tg", { body: { action: "game_answered", game: id } }).catch(() => {}); loadMyGames().catch(() => {}); },
    cancel: (id) => sb.rpc("game_resign", { g: id }).then(() => {}, () => {}),
    open: (id) => go("game", id), close: () => dwBoardOff(), leave: () => { if (!dwBoardOff()) DWG.g?.play?.(null); }, act: (s) => TB.act(s), flat: () => dwFlat(), chat: (t) => gcSend(t), say: (t) => toast(t),
    bot: (k) => go("game", `local:${k}:bot`), two: (k) => go("game", "local:" + k), friend: (k, u) => newGame(k, u), team: () => openTableSetup("sea2") };
  // партия играется за столом на острове: экран партии переезжает за край и работает «мозгом» (tb.js), а мир рисует её предметами.
  // если для игры ещё нет набора или он сломался — dwFlat показывает этот же экран поверх острова
  const dwFlat = (on = true) => { const p = DWG.board; if (!p || p.classList.contains("hid") !== on) return; p.classList.toggle("hid", !on); p.inert = !on; on ? p.removeAttribute("aria-hidden") : p.setAttribute("aria-hidden", "true"); if (on) { p.scrollTop = 0; try { drawGame(); } catch {} } DWG.g?.hold(on); };
  const dwBoard = (id) => { const was = gameId; if (id) gameId = id; let p = DWG.board; if (p && id && id !== was) dwFlat(false); if (p) TB.last = ""; const x = $("vGame"), R = document.documentElement;
    if (!p) { p = DWG.board = document.createElement("div"); p.className = "dwg hid"; p.inert = true; p.setAttribute("aria-hidden", "true"); p.innerHTML = `<div class="dwg-t"><b></b><button type="button">На остров</button></div><div class="dwg-b app"></div>`; p.querySelector("button").onclick = () => { haptic("tap"); dwBoardOff(); }; DWG.was = [S.view, x.nextSibling, x.parentNode, R.dataset.v]; p.querySelector(".dwg-b").append(x); document.body.append(p); TB.on(); }
    const s = String(gameId), k = s.startsWith("local:") ? s.split(":")[1] : W.games.find((g) => g.id === gameId)?.kind; const t = p.querySelector("b"); t.textContent = GAMES_W[k]?.name || "Партия"; S.view = "game"; R.dataset.v = "game"; x.hidden = false; p.scrollTop = 0; try { ui2Game(); } catch {}
    renderGame().then(() => { const g = GAMES_W[G.row?.kind]; if (g && DWG.board === p) t.textContent = g.name; }).catch(() => {}); };
  const dwBoardOff = (shut) => { const p = DWG.board; if (!p) return false; const over = !!G.row && !["invite", "active"].includes(G.row.status), x = $("vGame"), [v, nx, par, dv] = DWG.was, flat = !p.classList.contains("hid"); TB.off(); DWG.board = null; clearInterval(G.poll); clearInterval(gTick); x.hidden = true; nx && nx.parentNode === par ? par.insertBefore(x, nx) : par.append(x); p.remove(); S.view = v === "game" ? "hub" : v; document.documentElement.dataset.v = dv || S.view; try { tg?.disableClosingConfirmation?.(); } catch {} if (!shut) { if (flat) DWG.g?.hold(over ? null : false); DWG.g?.play?.(null); dwNews(); } return true; };
  // пришёл ход или приглашение, пока игрок на острове
  const dwNews = async () => { if (!DWG.g || !sb) return; try { if (!W.gchan) W.gchan = sb.channel("mygames").on("postgres_changes", { event: "*", schema: "public", table: "world_games" }, worldAgain).subscribe(); if (!people.length) await loadPeople(); await loadMyGames(); drawOnlineBadge(); } catch {}
    const L = W.games.filter((g) => gInv(g) && g.kind !== "shron" && !DWG.seen.has(g.id)); if (!DWG.board || (G.local && DWG.board.classList.contains("hid"))) { L.forEach((g) => DWG.seen.add(g.id)); if (L.length) DWG.g?.news(L.map((g) => ({ id: g.id, name: GAMES_W[g.kind].name, img: DW_IMG(g.kind), who: personOf(g.a).nick, from: g.a }))); } DWG.g?.g?.ui.stat(); };
  // все переходы «к играм» ведут на остров; доска в игре открывается поверх него
  const dwGo = (view, arg) => { const open = !!DWG.g && !!document.getElementById("dw");
    if (open) { if (view === "game" && !DWG.bad) { dwBoard(arg); return true; } if (view === "online" && !DWG.bad) { dwBoardOff(); DWG.g.games("all"); return true; }
      if (DWG.board || window.event?.type === "click") { const w = DWG.g; dwBoardOff(true); w.close(); } return false; }
    if (view !== "online" || !navReady || navBack || DWG.fail || !u3On() || !dwCan() || DWG.busy) return false;
    dwOpen(document.querySelector('#ui2Tab [data-t="2"]'), S.view === "game" ? "all" : ""); return true; };

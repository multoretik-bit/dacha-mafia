  /* ---------- 22.12 общий чат дачников: текст и живой голос. Один и тот же на острове и в приложении ---------- */
  const CH = { msgs: [], un: 0, box: null, subs: new Set(), key: () => "chatSeen:" + me.id };
  const chTell = (k, m) => { CH.subs.forEach((f) => { try { f(k, m); } catch (e) { console.warn("chat", e); } }); };
  const chSeen = () => { let v = 0; try { v = +localStorage.getItem(CH.key()) || 0; } catch {} return v; };
  const chRead = () => { const l = CH.msgs.at(-1)?.id || 0; CH.un = 0; try { if (l > chSeen()) localStorage.setItem(CH.key(), l); } catch {} chBadge(); };
  const chBadge = () => { document.querySelectorAll("[data-chn]").forEach((e) => { e.hidden = !CH.un; e.textContent = CH.un > 9 ? "9+" : CH.un; }); chTell("un"); };
  const chPut = (m) => { if (CH.msgs.some((x) => x.id === m.id)) return false; CH.msgs = CH.msgs.filter((x) => !(x.tmp && x.user_id === m.user_id && x.body === m.body)); CH.msgs.push(m); CH.msgs.sort((a, b) => (a.tmp ? 1 : 0) - (b.tmp ? 1 : 0) || a.id - b.id); if (CH.msgs.length > 200) CH.msgs.shift(); return true; };
  const chLoad = async () => { if (!sb || !me || CH.busy) return; CH.busy = true; const was = CH.for === me.id ? CH.msgs.filter((m) => !m.tmp).at(-1)?.id || 0 : 0;
    try { if (!people.length) await loadPeople(); const { data, error } = await sb.from("chat_msgs").select("id,user_id,body,created_at").order("id", { ascending: false }).limit(80); CH.err = !!error; if (error) return; CH.msgs = [...(data || []).reverse(), ...CH.msgs.filter((m) => m.tmp)]; CH.for = me.id; const s = chSeen();
      if (!s && !CH.box && CH.msgs.length) CH.un = 0, localStorage.setItem(CH.key(), CH.msgs.at(-1).id); else CH.un = CH.box ? 0 : CH.msgs.filter((m) => m.id > s && m.user_id !== me.id).length;
      if (was) CH.msgs.filter((m) => m.id > was && m.user_id !== me.id).slice(-3).forEach(chNew); chDraw(); CH.box ? chRead() : chBadge(); } catch { CH.err = true; chDraw(); } finally { CH.busy = false; } };
  const chNew = (m) => chTell("msg", { u: m.user_id, n: personOf(m.user_id).nick, t: m.body });
  const chStart = () => { if (!sb || !me) return; if (CH.chan && CH.uid === me.id) return; if (CH.chan) sb.removeChannel(CH.chan); CH.uid = me.id; let first = true;
    CH.chan = sb.channel("chat").on("postgres_changes", { event: "*", schema: "public", table: "chat_msgs" }, (p) => {
      if (p.eventType === "DELETE") { CH.msgs = CH.msgs.filter((m) => m.id !== p.old.id); return chDraw(); }
      const m = p.new; if (!m?.id || !chPut(m)) return; if (m.user_id !== me.id) { chNew(m); if (CH.box) haptic("tap"); else CH.un++; } chDraw(); CH.box ? chRead() : chBadge(); })
      .subscribe((s) => { if (s === "SUBSCRIBED") { if (!first) chLoad(); first = false; } }); chLoad(); };
  document.addEventListener("visibilitychange", () => { if (!document.hidden && CH.chan) chLoad(); });

  // ---- голос на острове: говоришь — слышат те, кто стоит рядом. Говорящий сам соединяется с ближайшими, слушать можно без микрофона
  const V = { in: false, mic: false, want: false, sid: "", track: null, stream: null, out: new Map(), inn: new Map(), near: new Map(), mute: new Set(), ch: null, pool: [], R: 70, max: 12 };
  const V_ICE = [{ urls: ["stun:stun.l.google.com:19302", "stun:stun1.l.google.com:19302"] }, { urls: "stun:stun.cloudflare.com:3478" }];
  const vSend = (to, d) => V.ch?.send({ type: "broadcast", event: "n", payload: { to, f: me.id, d } }), vTell = () => chTell("voice"), vId = () => Math.random().toString(36).slice(2, 12);
  const vFlush = async (p) => { for (const c of p.q.splice(0)) await p.pc.addIceCandidate(c).catch(() => {}); };
  const vCut = (M, k) => { const p = M.get(k); if (!p) return; M.delete(k); try { p.pc.close(); } catch {} if (p.el) { p.el.srcObject = null; V.pool.push(p.el); } };
  const vConn = (u, cid, side) => { const pc = new RTCPeerConnection({ iceServers: V_ICE }), p = { pc, u, cid, q: [], at: Date.now() }; pc.onicecandidate = (e) => { if (e.candidate) vSend(u, { c: e.candidate.toJSON(), cid, side }); }; return p; };
  const vCall = async (u) => { const cid = vId(), p = vConn(u, cid, "s"); V.out.set(u, p); p.pc.addTransceiver(V.track, { direction: "sendonly", streams: [V.stream] }); await p.pc.setLocalDescription(await p.pc.createOffer()); vSend(u, { o: p.pc.localDescription.sdp, cid }); };
  const vSignal = async ({ to, f, d }) => { if (!V.in || to !== me.id || !f || f === me.id || !d?.cid) return; try {
    if (d.bye) return vCut(V.inn, d.cid);
    if (d.o) { if (V.inn.size > 14 || typeof d.o !== "string" || d.o.length > 2e4) return; for (const [k, p] of V.inn) if (p.u === f) vCut(V.inn, k); const p = vConn(f, d.cid, "l"); V.inn.set(d.cid, p);
      p.pc.ontrack = (e) => { const a = (p.el = V.pool.pop() || vAudio()); a.srcObject = new MediaStream([e.track]); vVol(p); a.play().catch(() => {}); };
      p.pc.onconnectionstatechange = () => { if (["failed", "closed"].includes(p.pc.connectionState)) vCut(V.inn, d.cid); };
      await p.pc.setRemoteDescription({ type: "offer", sdp: d.o }); await p.pc.setLocalDescription(await p.pc.createAnswer()); vSend(f, { a: p.pc.localDescription.sdp, cid: d.cid }); return await vFlush(p); }
    const p = d.a || d.side === "l" ? V.out.get(f) : V.inn.get(d.cid); if (!p || p.cid !== d.cid) return;
    if (d.a) { if (p.pc.signalingState === "have-local-offer") { await p.pc.setRemoteDescription({ type: "answer", sdp: d.a }); await vFlush(p); } } else if (d.c) p.pc.remoteDescription ? await p.pc.addIceCandidate(d.c).catch(() => {}) : p.q.push(d.c); } catch (e) { console.warn("voice", e); } };
  // айфон играет звук только из плееров, которых коснулись: готовим их при первом нажатии
  const vAudio = () => { const a = document.createElement("audio"); a.autoplay = true; a.setAttribute("playsinline", ""); a.hidden = true; document.body.append(a); return a; };
  const V_HUSH = "data:audio/wav;base64,UklGRiwAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQgAAACAgICAgICAgA==";
  const vWake = () => { if (!V.in) return; if (!V.woke) { V.woke = true; for (let i = 0; i < 8; i++) { const a = vAudio(); a.src = V_HUSH; a.play().catch(() => {}); a.onended = () => a.removeAttribute("src"); V.pool.push(a); } } for (const p of V.inn.values()) if (p.el?.paused) p.el.play().catch(() => {}); };
  document.addEventListener("touchend", vWake, true); document.addEventListener("click", vWake, true);
  const vVol = (p) => { if (!p.el) return; const d = V.near.get(p.u) ?? 99; p.el.muted = d > V.R + 12 || V.mute.has(p.u); try { p.el.volume = Math.max(0.08, Math.min(1, 1 - (d - 7) / (V.R + 4))); } catch {} };
  // комната закрытая: сервер пускает в неё только дачников
  const vEnter = () => { if (V.in || !sb || !me) return; V.in = true; onMark(); const ch = (V.ch = sb.channel("dvoice", { config: { private: true, broadcast: { self: false } } }).on("broadcast", { event: "n" }, ({ payload }) => vSignal(payload || {}))); ch.subscribe((s) => { if (V.ch === ch) V.ok = s === "SUBSCRIBED"; }); V.tick = setInterval(vLevels, 350); };
  const vExit = () => { if (!V.in) return; V.in = V.mic = V.want = false; onMark(); clearInterval(V.tick); clearTimeout(V.cool); vHush(); [...V.inn.keys()].forEach((k) => vCut(V.inn, k)); V.pool.splice(0).forEach((a) => a.remove()); V.woke = false; V.near.clear(); const c = V.ch; V.ch = null; if (c) sb.removeChannel(c); };
  const vHush = () => { for (const [u, p] of [...V.out]) { vSend(u, { bye: 1, cid: p.cid }); vCut(V.out, u); } V.stream?.getTracks().forEach((t) => t.stop()); V.stream = V.track = null; };
  // игра раз в полсекунды говорит, кто как далеко
  const vNear = (L) => { V.near = new Map(L); for (const p of V.inn.values()) vVol(p); for (const [u, p] of [...V.out]) { const d = V.near.get(u) ?? 99, st = p.pc.connectionState; if (d > V.R + 10 || st === "failed" || (st !== "connected" && Date.now() - p.at > 9000)) { vSend(u, { bye: 1, cid: p.cid }); vCut(V.out, u); } }
    if (!V.mic || !V.track || !V.ok) return; for (const [u, d] of [...L].sort((a, b) => a[1] - b[1]).slice(0, V.max)) if (d <= V.R && !V.out.has(u) && V.out.size < V.max) vCall(u).catch((e) => { console.warn("voice", e); vCut(V.out, u); }); };
  // почему не вышло: у каждой причины своё объяснение, а не вечное «нет доступа»
  const V_WHY = { denied: "Микрофон закрыт для DACHA. Как открыть: твой профиль, «Настройки», «Микрофон»", busy: "Микрофон занят звонком или другим приложением. Заверши звонок и нажми ещё раз", none: "Микрофон не найден. Подключи его и нажми ещё раз", old: "Здесь голос не работает. Открой DACHA в обычном браузере", err: "Микрофон не включился. Нажми ещё раз" };
  const vName = (e) => { const n = e?.name || ""; return /NotAllowed|Security|PermissionDenied/.test(n) ? "denied" : /NotReadable|TrackStart|Abort/.test(n) ? "busy" : /NotFound|DevicesNotFound/.test(n) ? "none" : "err"; };
  const vPerm = async () => { try { return (await navigator.permissions.query({ name: "microphone" })).state; } catch { return ""; } };
  // сначала с чисткой звука, потом попроще: часть телефонов отказывает из-за настроек, а не из-за доступа
  const vGet = async () => { let e; for (const [t, a] of [[0, { echoCancellation: true, noiseSuppression: true, autoGainControl: true }], [350, true], [900, true]]) { if (t) await new Promise((r) => setTimeout(r, t)); try { return await navigator.mediaDevices.getUserMedia({ audio: a }); } catch (x) { e = x; const w = vName(x); if (w === "none" || (w === "denied" && (await vPerm()) !== "granted")) break; } } throw e; };
  const vOpen = async () => { if (!window.RTCPeerConnection || !navigator.mediaDevices?.getUserMedia) return "old"; if (V.track?.readyState === "live") return ""; if (V.track) vHush(); if (V.get) return V.get; return (V.get = (async () => { try { const s = await vGet(); if (!V.in) { s.getTracks().forEach((t) => t.stop()); return ""; } V.stream = s; V.track = s.getAudioTracks()[0]; V.track.onended = () => { V.mic = false; vHush(); vTell(); }; return ""; } catch (e) { console.warn("mic", e?.name, e?.message); return vName(e); } finally { V.get = null; } })()); };
  // «Разрешить микрофон» из настроек: спросить заново и показать, слышно ли человека
  const vAsk = async () => { clearTimeout(V.cool); if (V.track && !V.mic) vHush(); const w = await vOpen(); if (!w && V.track) { V.track.enabled = true; try { V.ac?.close(); } catch {} try { const c = (V.ac = new (window.AudioContext || window.webkitAudioContext)()); c.resume?.(); V.an = c.createAnalyser(); V.an.fftSize = 512; c.createMediaStreamSource(V.stream).connect(V.an); } catch { V.an = null; } } return w; };
  const vLevel = () => { if (!V.an || !V.track) return 0; const d = new Uint8Array(V.an.fftSize); V.an.getByteTimeDomainData(d); let m = 0; for (const x of d) m = Math.max(m, Math.abs(x - 128)); return Math.min(1, m / 60); };
  const vAskEnd = () => { try { V.ac?.close(); } catch {} V.ac = V.an = null; if (!V.mic) vHush(); };
  const vWhere = () => { const p = tg?.platform || "", ua = navigator.userAgent; return { tg: !!inTG, ios: p === "ios" || /iPhone|iPad/.test(ua), android: /android/.test(p) || /Android/.test(ua), frame: window.self !== window.top }; };
  const vMic = async (on) => { V.want = on; clearTimeout(V.cool); if (!on) { V.mic = false; if (V.track) V.track.enabled = false; V.cool = setTimeout(vHush, 15000); vTell(); return ""; }
    { const w = await vOpen(); if (w) { V.want = false; return { why: w, text: V_WHY[w] }; } if (!V.track) return ""; }
    V.mic = V.want; V.track.enabled = V.mic; if (!V.mic) V.cool = setTimeout(vHush, 15000); vNear([...V.near]); vTell(); return ""; };
  // кто говорит прямо сейчас
  const vLevels = () => { for (const p of V.inn.values()) if (p.el && !p.el.muted && !p.lb) { p.lb = 1; p.pc.getStats().then((R) => R.forEach((r) => { if (r.type !== "inbound-rtp" || r.totalAudioEnergy == null) return; if (r.totalAudioEnergy - (p.en ?? r.totalAudioEnergy) > 4e-5) p.tk = Date.now() + 650; p.en = r.totalAudioEnergy; })).catch(() => {}).finally(() => { p.lb = 0; }); } };
  const vTalk = (u) => { for (const p of V.inn.values()) if (p.u === u && p.tk > Date.now()) return true; return false; };
  addEventListener("pagehide", () => { if (V.in) vHush(); });

  // ---- кто сейчас на острове: зелёный кружок с числом на вкладке WORLD. Смотрят все, отмечаются только игроки
  const ON = { ch: null, uid: null, ok: false, n: 0, mark: false };
  const onDraw = () => { const b = document.querySelector('#ui2Tab [data-t="2"]'); if (!b) return; let e = b.querySelector(".on-n"); if (!u3On()) return void e?.remove(); if (!e) { e = document.createElement("i"); e.className = "on-n"; b.append(e); } e.hidden = !ON.n; e.textContent = ON.n > 99 ? "99+" : ON.n; b.setAttribute("aria-label", ON.n ? `WORLD, сейчас в игре: ${ON.n}` : "WORLD"); };
  const onMark = () => { const v = V.in && !document.hidden; if (!ON.ch || !ON.ok || v === ON.mark) return; ON.mark = v; try { v ? ON.ch.track({ w: 1 }) : ON.ch.untrack(); } catch {} };
  const onStart = () => { if (!sb || !me || ON.uid === me.id) return; if (ON.ch) try { sb.removeChannel(ON.ch); } catch {} Object.assign(ON, { uid: me.id, ok: false, mark: false, n: 0 }); const ch = (ON.ch = sb.channel("dw-on", { config: { presence: { key: me.id } } }));
    ch.on("presence", { event: "sync" }, () => { if (ON.ch !== ch) return; ON.n = Object.keys(ch.presenceState()).length; onDraw(); }).subscribe((s) => { if (ON.ch !== ch) return; ON.ok = s === "SUBSCRIBED"; if (ON.ok) { ON.mark = false; onMark(); } }); };
  document.addEventListener("visibilitychange", () => { onMark(); });
  setInterval(() => { if (document.hidden) return; try { onStart(); onDraw(); } catch (e) { console.warn("online", e); } }, 3000);

  // ---- окно чата
  const chDay = (d) => { const a = new Date(d), n = new Date(); return a.toDateString() === n.toDateString() ? "Сегодня" : a.toDateString() === new Date(n - 864e5).toDateString() ? "Вчера" : a.toLocaleDateString("ru-RU", { day: "numeric", month: "long" }); };
  const chDraw = () => { const l = CH.box?.querySelector(".gc2-list"); if (!l) return; const low = l.scrollHeight - l.scrollTop - l.clientHeight < 90; let prev = null, day = "";
    l.innerHTML = CH.msgs.length ? CH.msgs.map((m) => { const mine = m.user_id === me.id, dd = chDay(m.created_at), nd = dd !== day; day = dd; const first = nd || prev !== m.user_id; prev = m.user_id;
      return `${nd ? `<div class="chv-d">${dd}</div>` : ""}<div class="gc2-row ${mine ? "me" : ""} ${first ? "first" : ""}">${mine ? "" : `<button type="button" class="gc2-av" ${first ? `data-cp="${m.user_id}" aria-label="${esc(personOf(m.user_id).nick)}"` : "tabindex=\"-1\""}>${first ? avaP({ ...personOf(m.user_id), id: m.user_id }) : ""}</button>`}<div class="ch-msg ${mine ? "me" : ""}"${(mine || canGrant) && !m.tmp ? ` data-cm="${m.id}"` : ""}>${!mine && first ? `<b class="gc2-nm">${esc(personOf(m.user_id).nick)}</b>` : ""}${esc(m.body)}<i>${m.tmp ? "отправляю" : new Date(m.created_at).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" })}</i></div></div>`; }).join("") : `<div class="gc-empty">${CH.err ? "Чат не загрузился. Проверь интернет" : "Здесь пока тихо. Напиши что-нибудь, увидят все дачники"}</div>`;
    if (low || CH.jump) { CH.jump = false; l.scrollTop = l.scrollHeight; } };
  const chFit = () => { const b = CH.box, v = b && (b.closest(".dw-sh") || b), vv = window.visualViewport; if (v && vv && vv.scale < 1.02) { v.style.height = vv.height + "px"; v.style.top = vv.offsetTop + "px"; v.style.bottom = "auto"; if (CH.vh !== vv.height) { CH.vh = vv.height; const l = b.querySelector(".gc2-list"); if (l) l.scrollTop = l.scrollHeight; } } };
  window.visualViewport?.addEventListener("resize", chFit); window.visualViewport?.addEventListener("scroll", chFit);
  const CH_BODY = `<div class="gc2-list"></div><form class="gc2-bar"><input maxlength="300" placeholder="Сообщение" autocomplete="off" enterkeyhint="send" aria-label="Сообщение"><button type="submit" aria-label="Отправить"><svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M3.400 20.400 21.500 12 3.400 3.600 3.400 10 15 12 3.400 14z"/></svg></button></form>`;
  const chWire = (v, off) => {
    v.addEventListener("click", (e) => { const q = (s) => e.target.closest(s); let x; if ((x = q("[data-cp]"))) { if (window.__dw) { const i = v.querySelector("input"), n = personOf(x.dataset.cp).nick + ", "; if (!i.value.startsWith(n)) i.value = n + i.value; return i.focus(); } off(); return go("profile", x.dataset.cp); }
      if ((x = q("[data-cm]"))) { const id = +x.dataset.cm, del = async () => { const { data, error } = await sb.rpc("chat_del", { m: id }); if (error || !data) return toast("Не получилось удалить"); CH.msgs = CH.msgs.filter((m) => m.id !== id); chDraw(); }; if (window.__dw) { if (x.classList.contains("sure")) return del(); v.querySelectorAll(".sure").forEach((k) => k.classList.remove("sure")); return x.classList.add("sure"); } return sheet({ eyebrow: "Чат дачников", title: "Удалить сообщение?", text: "Оно исчезнет у всех.", ok: "Удалить", okClass: "red", onOk: del }); } });
    v.querySelector("form").onsubmit = async (e) => { e.preventDefault(); const i = v.querySelector("input"), t = i.value.trim().replace(/\s+/g, " "); if (!t) return; i.value = ""; const tmp = { id: Date.now() * 1e3, tmp: 1, user_id: me.id, body: t, created_at: new Date().toISOString() }; CH.msgs.push(tmp); CH.jump = true; chDraw(); haptic("tap");
      const { data, error } = await sb.rpc("chat_say", { t }).catch((x) => ({ error: x })); CH.msgs = CH.msgs.filter((m) => m !== tmp); if (error) { chDraw(); if (!i.value) i.value = t; const w = /too fast/.test(error.message) ? "Слишком быстро. Подожди немного" : "Не отправилось. Проверь интернет"; i.placeholder = w; setTimeout(() => (i.placeholder = "Сообщение"), 4000); return window.__dw || toast(w); } chPut({ ...tmp, id: data, tmp: 0 }); chTell("msg", { u: me.id, n: me.nick, t }); CH.jump = true; chDraw(); chRead(); };
    CH.jump = true; chDraw(); chFit(); chRead(); chLoad(); };
  const chOpen = () => { if (!me || !sb) return go("auth"); if (CH.box) return; chStart(); const v = (CH.box = document.createElement("div")); v.className = "veil chv";
    v.innerHTML = `<div class="chv-s" role="dialog" aria-modal="true" aria-label="Чат дачников"><div class="gc2-h">${stk("chat")}<span class="gc2-t"><b>Чат дачников</b><small>Видят все. Голосом — в WORLD</small></span><button class="gc-x" type="button" data-cx aria-label="Закрыть чат">×</button></div>${CH_BODY}</div>`;
    const off = () => { if (CH.box !== v) return; CH.box = null; v.remove(); }; CH.off = off; v.addEventListener("click", (e) => { if (e.target === v || e.target.closest("[data-cx]")) { haptic("tap"); off(); } }); document.body.append(v); chWire(v, off); };
  // тот же чат внутри окна «Дачники» на острове
  const chMount = (host, text) => { chStart(); host.className = "chv chv-in"; host.innerHTML = CH_BODY; const off = () => { if (CH.box === host) CH.box = null; }; CH.box = host; CH.off = off; chWire(host, off); if (text) { const i = host.querySelector("input"); i.value = text; i.focus(); } return off; };
  // то, что игра берёт из приложения
  const dwChat = { mount: chMount, unread: () => CH.un, enter: vEnter, leave: vExit, near: vNear, mic: vMic, micAsk: vAsk, micLevel: vLevel, micEnd: vAskEnd, micPerm: vPerm, micWhere: vWhere, micWhy: V_WHY, on: () => V.mic, hot: () => !!V.track, heard: () => V.out.size, talk: vTalk, muted: (u) => V.mute.has(u), mute: (u) => { V.mute.has(u) ? V.mute.delete(u) : V.mute.add(u); for (const p of V.inn.values()) vVol(p); return V.mute.has(u); }, sub: (f) => { CH.subs.add(f); chStart(); return () => CH.subs.delete(f); } };

  /* ========== 30.12 мафия глазами игрока: ожидание, раздача, карта, стол. Только новый вид; если отрисовка упала, остаётся прежний экран ==========
     Логика прежняя: карту открывает и закрывает старый обработчик #cStage (проверка места, mark_seen, ночь), заметки лежат в S.notes, ночные ходы рисует drawNight в #nightBox */
  const MP = { was: "", fresh: false, burst: null, dealt: null, busy: 0, pid: null, pick: null, lay: null, drag: null, seen: 0, inp: null };
  const mpCalm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  const MP_IC = { back: '<path d="m14.500 5-7 7 7 7"/>', plus: '<path d="M12 5v14M5 12h14"/>', x: '<path d="m6.500 6.500 11 11M17.500 6.500l-11 11"/>' };
  const mpI = (k) => u3Svg(MP_IC[k]);
  const mpSet = (el, h) => { if (el && el.mpH !== h) { el.mpH = h; el.innerHTML = h; return true; } return false; };
  // имя целиком: переносится по словам, по «_» и по второй заглавной (АлександраВладимировна), слово не рвётся
  const mpSp = (n) => String(n || "Дачник").replace(/([\s_.-]+)/g, "$1\u0001").replace(/([a-zа-яё])([A-ZА-ЯЁ])/g, "$1\u0001$2").split("\u0001").filter(Boolean), mpW = (n) => Math.max(4, ...mpSp(n).map((q) => [...q.trim()].length));
  const mpNm = (n, tag = "b") => `<${tag} class="pn-n" style="--w:${mpW(n)}">${mpSp(n).map(esc).join("<wbr>")}</${tag}>`;
  const mpT = (p, o) => pTile(p, o).replace(/<b class="pn-n"[^]*?<\/b>/, () => mpNm(p?.nick));
  const mpB = (c = "", st = "") => `<span class="mp-b ${c}"${st ? ` style="${st}"` : ""}><img src="logo-dacha-hub.webp" alt="" draggable="false"></span>`;
  // цвет роли и одна строка о ней; у своих ролей цвет команды и слова ведущего
  const MP_R = {
    maf: ["#E0182C", "Ночью вместе с семьёй выбираешь, кого убрать"], don: ["#E0182C", "Стреляешь вместе с мафией и каждую ночь ищешь комиссара"], man: ["#8A2BE2", "Играешь только за себя и каждую ночь убираешь одного игрока"],
    kom: ["#0FA64B", "Каждую ночь узнаёшь об одном игроке, мафия он или нет"], pat: ["#10B8B0", "Тоже проверяешь игроков, а если комиссара убьют, занимаешь его место"], doc: ["#3D7BFF", "Каждую ночь лечишь одного игрока, и выстрел его не возьмёт"],
    kur: ["#FF7A1A", "Приходишь ночью к игроку: его ход пропадает, а мафия в него не попадёт"], pri: ["#9AA5C4", "Ты за город, ночной ход подскажет ведущий"], mir: ["#FFC533", "Ночью спишь, а днём ищешь мафию и голосуешь"] };
  const mpRole = (r) => { const m = MP_R[r.id]; return { c: m ? m[0] : { mafia: "#E0182C", solo: "#8A2BE2" }[r.team] || "#3D7BFF", t: m ? m[1] : String(r.desc || "").trim() || "Что делает эта роль, расскажет ведущий" }; };
  // лицо карты: картинка из колоды, а у своей роли такая же карточка с наклейкой и именем роли
  const mpFace = (r) => `<span class="mp-own" style="--c:${mpRole(r).c}">${stk(r.team === "mafia" ? "mafia" : r.team === "solo" ? "fall" : "cards")}<span><b style="--w:${pnW(r.name)}">${esc(r.name)}</b></span></span>`;
  const mpFront = (el, r) => { if (!r.art) { el.innerHTML = mpFace(r); return; } showFront(el, r, my.seat.seat); el.className = "mp-f fr"; const i = el.querySelector("img"); if (i) { i.draggable = false; i.onerror = () => { el.innerHTML = mpFace(r); }; } };
  const mpOff = (id) => { const v = $(id); if (v.classList.contains("mp")) { v.classList.remove("mp"); if (id === "vCard") v.insertBefore($("nightCol"), $("cStage")); } return false; };
  // «Назад» со стола ведёт к карте, с карты туда, откуда пришли: переходы туда-сюда не копятся
  const mpNav = (v) => { const a = navStack, own = ["card", "notes", "player"]; let c = 0; while (a.length && own.includes(a[a.length - 1].v)) { if (a.pop().v !== "notes") c = 1; } if (v === "notes" && c) a.push({ v: "card", a: undefined }); };
  const mpTry = (id, draw) => { try { draw(); $(id).classList.add("mp"); $("topbar").hidden = true; return true; } catch (e) { console.warn("mafp", e); mpOff(id); $("topbar").hidden = false; return false; } };
  function mpCard() { return socOn() ? mpTry("vCard", mpCardDraw) : mpOff("vCard"); }
  function mpNotes() { return socOn() ? mpTry("vNotes", mpTabDraw) : mpOff("vNotes"); }
  function mpBack() { if (!socOn() || S.view !== "notes" || !MP.pid) return false; if (MP.pick) { MP.pick = null; mpSheet(); } else mpShut(); return true; }

  /* ---------- карта ---------- */
  const mpDia = [[4, 9, 22, 0], [90, 3, 10, 0], [95, 26, 15, 1], [89, 19, 24, 2], [2, 39, 22, 2], [94, 62, 21, 1], [97, 56, 12, 0], [3, 72, 20, 1], [94, 92, 18, 0], [7, 98, 21, 0], [88, 78, 11, 2], [11, 5, 12, 1], [98, 104, 16, 2], [1, 58, 10, 0]].map(([x, y, z, c]) => `<i style="left:${x}%;top:${y}%;--z:${z}px;--q:${["#FFC533", "#fff", "#7FA4FF"][c]}"></i>`).join("");
  const mpRoot = () => {
    let el = $("mpCard"); if (el) return el;
    el = document.createElement("div"); el.id = "mpCard"; el.className = "mp-r mp-cd";
    el.innerHTML = `<header class="mp-ct"><button class="mp-bk" type="button" data-mp="back" aria-label="Назад">${mpI("back")}</button><h1></h1><p></p></header>
      <div class="mp-nt"></div><div class="mp-wt"></div>
      <div class="mp-st"><div class="mp-fan">${mpB("k1")}${mpB("k2")}${mpB("k3")}${mpB("k4")}</div><div class="mp-fl"></div><div class="mp-ds">${mpDia}</div>
        <div class="mp-c" role="button" tabindex="0" aria-label="Открыть карту"><div class="mp-ci"><div class="mp-f">${mpB()}</div><div class="mp-f fr"></div></div></div></div>
      <div class="mp-rl" aria-live="polite"></div><div class="mp-fm"></div><footer class="mp-ft"></footer>`;
    $("vCard").append(el); el.querySelector(".mp-nt").append($("nightCol"));
    el.addEventListener("click", (e) => { const k = e.target.closest("[data-mp]")?.dataset.mp; if (!k) return; if (k === "back") return goBack(); haptic("tap"); if (k === "open") mpOpen(); else if (k === "hide") mpHide(); else if (k === "table") go("notes"); });
    // карту можно нажать или потянуть вверх
    const c = el.querySelector(".mp-c"); let y0 = null, dy = 0;
    const up = (ok) => { if (y0 == null) return; y0 = null; c.classList.remove("pull"); c.style.removeProperty("--dy"); if (ok && dy < -46 && !my.open) mpOpen(); };
    c.addEventListener("pointerdown", (e) => { if (MP.busy) return; y0 = e.clientY; dy = 0; });
    c.addEventListener("pointermove", (e) => { if (y0 == null || my.open) return; dy = Math.max(-150, Math.min(0, e.clientY - y0)); if (dy < -6) { c.classList.add("pull"); try { c.setPointerCapture(e.pointerId); } catch {} } c.style.setProperty("--dy", dy + "px"); });
    c.addEventListener("pointerup", () => up(true)); c.addEventListener("pointercancel", () => up(false));
    c.addEventListener("touchmove", (e) => { if (!my.open && e.cancelable) e.preventDefault(); }, { passive: false });
    c.addEventListener("dragstart", (e) => e.preventDefault()); c.addEventListener("click", () => { if (Math.abs(dy) > 8) { dy = 0; return; } my.open ? mpHide() : mpOpen(); });
    c.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); my.open ? mpHide() : mpOpen(); } });
    return el;
  };
  const mpPhase = () => { const g = canHost() && S.on.gameId && live.game?.id === S.on.gameId ? live.game : my.seat?.games; return g ? { p: g.phase, r: g.round || 0 } : null; };
  function mpCardDraw() {
    mpNav("card"); const el = mpRoot(), q = (s) => el.querySelector(s), s = my.seat, H = q("h1"), P = q(".mp-ct p"), ft = q(".mp-ft"); q(".mp-nt").append($("nightCol")); drawNight();
    { const pop = document.querySelector(".inv-pop"); if (pop && /твой ход|пришла карта|Ведущий ответил/.test(pop.textContent)) pop.remove(); }   // плашка привела сюда, дальше не мешает
    if (!sb || !s) {
      MP.was = ""; MP.busy = 0; el.dataset.s = "wait"; q(".mp-c").classList.remove("op"); q(".mp-f.fr").innerHTML = ""; mpSet(q(".mp-rl"), ""); mpSet(q(".mp-fm"), ""); el.style.removeProperty("--rc");
      mpSet(H, sb ? "Ждём раздачи" : "Нет связи"); mpSet(P, "");
      const ad = MP.ad ??= noAds() ? "" : adHTML("");
      mpSet(q(".mp-wt"), `<div class="mp-dk">${[4, 3, 2, 1, 0].map((i) => mpB("", `--i:${i}`)).join("")}</div><b class="mp-big">${sb ? "Карта придёт сама" : "Проверь интернет и зайди ещё раз"}</b><div class="mp-me">${pTile(me, { tag: "span", c: "me" })}</div>`);
      mpSet(ft, `${S.notes.players.length ? '<button class="mp-go" type="button" data-mp="table">Открыть стол</button>' : ""}${ad}`); return;
    }
    const id = s.id, seen = !!s.seen_at, fresh = MP.was.split("|")[0] !== id, was = MP.was.endsWith("|1"), turn = nxNight() && nxNeed(), r = my.open ? seatRole(s) : null;
    MP.was = `${id}|${my.open ? 1 : 0}`; MP.ad = null; mpSet(q(".mp-wt"), ""); el.dataset.s = my.open ? "open" : seen ? "shut" : "new"; el.classList.toggle("turn", turn);
    mpSet(H, "Твоя карта"); mpSet(P, `Место ${s.seat} за столом`);
    const c = q(".mp-c"), fr = q(".mp-f.fr"); c.setAttribute("aria-label", my.open ? "Спрятать карту" : "Открыть карту");
    if (my.open) { const m = mpRole(r); el.style.setProperty("--rc", m.c); mpSet(q(".mp-rl"), `<b style="--w:${pnW(r.name)}">${esc(r.name)}</b><span>${esc(m.t)}</span>`); if (!fr.firstChild) mpFront(fr, r);
      const fam = my.family.filter((f) => f.user_id !== me.id); mpSet(q(".mp-fm"), fam.length ? `<h2>Твоя семья</h2><div>${fam.map((f) => mpT(f.user_id ? { ...personOf(f.user_id), id: f.user_id, nick: f.profiles?.nick || personOf(f.user_id).nick } : { nick: f.guest_name }, { tag: "span", n: f.seat, sub: esc(f.role_name), attr: `style="width:${Math.max(78, Math.round(mpW(f.profiles?.nick || f.guest_name) * 8.2))}px"` })).join("")}</div>` : "");
      if (!was) mpFlip(c, el); c.classList.add("op");
    } else {
      if (was || fresh) mpWipe(!was); mpSet(q(".mp-rl"), seen ? "" : "<em>Убедись, что никто не смотрит</em>"); mpSet(q(".mp-fm"), ""); if (fresh && !seen) mpDeal(el, id);
    }
    el.classList.toggle("fam", !!q(".mp-fm").firstChild);
    mpSet(ft, my.open ? '<button class="mp-go" type="button" data-mp="table">Открыть стол</button><button class="mp-gh" type="button" data-mp="hide">Спрятать карту</button>'
      : `<button class="mp-go" type="button" data-mp="open">Открыть карту</button>${seen ? '<button class="mp-gh" type="button" data-mp="table">Открыть стол</button>' : ""}`);
  }
  // закрыть лицо: роль сразу уходит со страницы, вместе с подписью и семьёй
  function mpWipe(now) { const el = $("mpCard"); if (!el) return; const c = el.querySelector(".mp-c"), fr = el.querySelector(".mp-f.fr"); c.classList.remove("op"); if (now) { mpSet(el.querySelector(".mp-rl"), ""); mpSet(el.querySelector(".mp-fm"), ""); } $("cFront").innerHTML = ""; el.style.removeProperty("--rc"); clearTimeout(MP.wT); if (now || mpCalm()) fr.innerHTML = ""; else MP.wT = setTimeout(() => { if (!my.open) fr.innerHTML = ""; }, 380); }
  function mpHide(now) { if (!my.open) return; my.open = false; if (now) mpWipe(true); if (S.view === "card") mpCard(); else mpWipe(true); }
  async function mpOpen() {
    if (!my.seat || my.open || MP.busy) return; const id = my.seat.id, me0 = (MP.busy = Date.now()), b = $("mpCard")?.querySelector('[data-mp="open"]'); MP.fresh = !my.seat.seen_at;
    b?.setAttribute("aria-busy", "true"); const art = seatRole(my.seat).art;
    if (art) { const i = new Image(); i.src = art; await Promise.race([i.decode().catch(() => {}), new Promise((r) => setTimeout(r, 1500))]); }
    if (MP.busy === me0) MP.busy = 0; b?.removeAttribute("aria-busy"); if (my.seat?.id !== id || my.open || S.view !== "card" || document.hidden) return;
    lockUntil = 0; $("cStage").click();
  }
  // колода прилетает веером и ложится стопкой, верхняя карта встаёт в центр: один раз на раздачу
  function mpDeal(el, id) {
    if (MP.dealt === id) return; MP.dealt = id; try { if (sessionStorage.getItem("mpDealt") === id) return; sessionStorage.setItem("mpDealt", id); } catch {}
    if (mpCalm()) return; const st = el.querySelector(".mp-st"), W = innerWidth, H = innerHeight; el.classList.add("dealing");
    const fly = [...el.querySelectorAll(".mp-fan .mp-b")], extra = Array.from({ length: 5 }, () => { const d = document.createElement("span"); d.className = "mp-b ex"; d.innerHTML = '<img src="logo-dacha-hub.webp" alt="">'; st.querySelector(".mp-fan").prepend(d); return d; }), all = [...extra, ...fly, el.querySelector(".mp-c")];
    all.forEach((x, i) => { const top = i === all.length - 1, to = top ? "none" : getComputedStyle(x).transform, d = 90 * i + (top ? 160 : 0), a = (i - 4) * 13;
      x.animate([{ transform: `translate(${W * .75}px, ${-H * .62}px) rotate(${150 + a}deg) scale(.7)`, opacity: 1 }, { transform: `translate(${(i % 2 ? -1 : 1) * 34}px, ${-26 - i * 3}px) rotate(${a}deg) scale(1.03)`, opacity: 1, offset: .74, easing: "cubic-bezier(.4,0,.3,1)" }, { transform: to, opacity: 1 }], { duration: top ? 720 : 620, delay: d, easing: "cubic-bezier(.2,.7,.3,1)", fill: "backwards" }); });
    setTimeout(() => { extra.forEach((x) => x.remove()); el.classList.remove("dealing"); if (S.view === "card") haptic("card"); }, 90 * all.length + 760);
  }
  // переворот; вспышка и ромбы только в первый раз
  function mpFlip(c, el) {
    if (mpCalm()) return; const first = MP.fresh && MP.burst !== my.seat.id, ci = c.querySelector(".mp-ci"); el.classList.toggle("first", first);
    ci.animate(first ? [{ transform: "translateY(0) scale(1) rotateY(0deg)" }, { transform: "translateY(-26px) scale(1.09) rotateY(70deg)", offset: .42 }, { transform: "translateY(-14px) scale(1.07) rotateY(196deg)", offset: .8 }, { transform: "translateY(0) scale(1) rotateY(180deg)" }] : [{ transform: "rotateY(0deg)" }, { transform: "rotateY(180deg)" }], { duration: first ? 900 : 320, easing: first ? "cubic-bezier(.35,.1,.25,1)" : "ease-out" });
    if (!first) return; MP.burst = my.seat.id; setTimeout(() => haptic("card"), 430);
    el.querySelector(".mp-fl").animate([{ opacity: 0 }, { opacity: 1, offset: .25 }, { opacity: 0 }], { duration: 950, delay: 380, easing: "ease-out", fill: "backwards" });
    const bx = el.querySelector(".mp-ds"), R = bx.getBoundingClientRect();
    [...bx.children].forEach((x, i) => { const r = x.getBoundingClientRect(), dx = R.left + R.width / 2 - r.left - r.width / 2, dy = R.top + R.height / 2 - r.top - r.height / 2; x.animate([{ transform: `translate(${dx}px, ${dy}px) rotate(45deg) scale(.2)`, opacity: 0 }, { opacity: 1, offset: .15 }, { transform: `translate(${-dx * .16}px, ${-dy * .16}px) rotate(${225 + i * 20}deg) scale(1.15)`, opacity: 1, offset: .7 }, { transform: "rotate(405deg)", opacity: 1 }], { duration: 1050, delay: 420 + i * 12, easing: "cubic-bezier(.15,.8,.3,1)", fill: "backwards" }); });
    for (let i = 0; i < 18; i++) { const x = document.createElement("i"), a = i / 18 * 6.283 + .2, d = 210 + (i * 53) % 150; x.style.cssText = `left:50%;top:50%;--z:${9 + (i * 7) % 15}px;--q:${["var(--rc)", "#FFC533", "#fff"][i % 3]}`; bx.append(x); x.animate([{ transform: "rotate(45deg) scale(.3)", opacity: 1 }, { transform: `translate(${Math.cos(a) * d}px, ${Math.sin(a) * d}px) rotate(${300 + i * 25}deg) scale(1)`, opacity: 0 }], { duration: 950, delay: 420, easing: "cubic-bezier(.1,.7,.3,1)", fill: "both" }).onfinish = () => x.remove(); }
  }
  // ушёл со страницы или свернул приложение: карта закрыта, роли на странице нет
  document.addEventListener("visibilitychange", () => { if (document.hidden && socOn()) mpHide(true); });
  addEventListener("pagehide", () => { if (socOn()) mpHide(true); });
  try { tg?.onEvent?.("deactivated", () => { if (socOn()) mpHide(true); }); } catch {}
  new MutationObserver(() => { if ($("vCard").hidden && $("vCard").classList.contains("mp")) mpHide(true); }).observe($("vCard"), { attributes: true, attributeFilter: ["hidden"] });

  /* ---------- стол ---------- */
  // раскладка: овал, я внизу. Размер портрета самый крупный, при котором никто ни на кого не наезжает, а имена видны целиком; на больших столах люди садятся через одного в два кольца
  const mpCx = document.createElement("canvas").getContext("2d"), mpTw = new Map();
  const mpText = (t, f) => { const k = f + t; let w = mpTw.get(k); if (w == null) { mpCx.font = `800 ${f}px Manrope, system-ui, sans-serif`; w = mpCx.measureText(t).width; mpTw.set(k, w); } return w; };
  const mpName = (n, f, max, low) => { const T = mpSp(n); while (f > low && T.some((t) => mpText(t.trim(), f) > max)) f -= .5; const L = [""]; T.forEach((t) => { const x = L[L.length - 1] + t; if (L[L.length - 1] && mpText(x.trim(), f) > max) L.push(t); else L[L.length - 1] = x; }); return { f, n: L.length, w: Math.ceil(Math.max(...L.map((x) => mpText(x.trim(), f)))) + 19, h: Math.round(L.length * f * 1.14) + 7 }; };
  const mpHit = (a, b, g) => a.x0 - g < b.x1 && a.x1 + g > b.x0 && a.y0 - g < b.y1 && a.y1 + g > b.y0;
  const mpCr = (r, x, y) => Math.hypot(x - Math.max(r.x0, Math.min(x, r.x1)), y - Math.max(r.y0, Math.min(y, r.y1)));
  const mpLay = (ps, W, H, min) => {
    const n = ps.length, me0 = ps.findIndex((p) => p.self), cx = W / 2;
    const make = (sz, zig, mw, low) => {
      const f = sz >= 62 ? 13.5 : sz >= 50 ? 12.5 : 11.5, N = ps.map((p) => mpName(p.name, f, mw, low)), lh = Math.max(...N.map((x) => x.h)), R = sz / 2 + 7, y0 = R + 7, y1 = H - R - lh - 3, rx = W / 2 - R - 4, ry = (y1 - y0) / 2, cy = (y0 + y1) / 2; if (ry < sz) return null;
      const P = [], E = 2.5; let len = 0; for (let i = 0; i <= 360; i++) { const a = Math.PI / 2 + i * Math.PI / 180, c = Math.cos(a), s = Math.sin(a), k = (Math.abs(c) ** E + Math.abs(s) ** E) ** (-1 / E), x = c * k * rx, y = s * k * ry; if (i) len += Math.hypot(x - P[i - 1].x, y - P[i - 1].y); P.push({ x, y, l: len }); }
      const st = me0 < 0 ? .5 : 0, ring = (k) => (zig && k % 2 ? 1 : 0), gap = Array.from({ length: n }, (_, k) => (zig && ring(k) === ring((k + 1) % n) ? 1.55 : 1)), dx = sz * .98 + 12, dy = sz + 14, zone = (w) => { const h = w ? w * .41 + 31 : 27, d = Math.max(54, w / 2 + 6); return { x0: cx - d, x1: cx + d, y0: cy - h, y1: cy + h }; }, z = zone(low > 10 || (n < 10 && low > 9) ? 84 : 0), any = low < 9.1;
      // кому тесно, тем промежуток шире: длинные имена раздвигают соседей
      for (let turn = 0; turn < 22; turn++) { const sum = gap.reduce((a, b) => a + b, 0), O = []; let at = 0, bad = 0;
      for (let k = 0; k < n; k++) { const l = ((at / sum + st) % 1) * len; at += gap[k]; let j = 0; while (P[j].l < l) j++; let { x, y } = P[j]; if (ring(k)) { x *= 1 - dx / rx; y *= 1 - dy / ry; }
        const i = ((me0 < 0 ? 0 : me0) + k) % n, m = N[i]; x += cx; y += cy; const lx = Math.max(m.w / 2 + 3, Math.min(W - m.w / 2 - 3, x)), ly = y + sz / 2 + 4; O[i] = { x, y, dx: lx - x, m, b: { x0: lx - m.w / 2, x1: lx + m.w / 2, y0: ly, y1: ly + m.h }, bx: x + sz * .36, by: y - sz * .36 }; }
      for (let i = 0; i < n; i++) { const a = O[i]; if (!any && (mpHit(a.b, z, 4) || mpCr(z, a.x, a.y) < R + 3)) return null; for (let j = i + 1; j < n; j++) { const b = O[j], e = j - i <= n / 2 ? j - i : n - j + i; if (Math.hypot(a.x - b.x, a.y - b.y) < 2 * R + 2 || mpHit(a.b, b.b, 3) || mpCr(a.b, b.x, b.y) < R || mpCr(b.b, a.x, a.y) < R || mpCr(a.b, b.bx, b.by) < 13 || mpCr(b.b, a.bx, a.by) < 13) { if (e > 3) return null; bad = 1; const k0 = ((j - i <= n / 2 ? i : j) - Math.max(0, me0) + n) % n; for (let g = 0; g < e; g++) gap[(k0 + g) % n] *= 1 + .09 / e; } } }
      const lg = bad ? 0 : [132, 116, 100, 84].find((w) => { const f = zone(w); return O.every((a) => !mpHit(a.b, f, 4) && mpCr(f, a.x, a.y) >= R + 3) && w * .82 + 62 < 2 * (ry - (zig ? sz : sz * .3)); }) || 0;
      if (!bad) return { O, lg, sz, W, H, cy, zig, fw: 2 * (rx - (zig ? sz * .12 : sz * .5)), fh: 2 * (ry - (zig ? sz * .1 : sz * .3)) }; }
      return null;
    };
    // сначала имена не мельче 11, и только если никак, мельче
    for (const low of min > 36 ? [11, 10.2, 9.5] : [11, 10.2, 9.5, 9]) {
      for (let sz = Math.min(84, W * .22); sz >= Math.max(n > 9 ? 48 : 40, min); sz -= 2) for (const mw of [150, 104, 84]) { const o = make(sz, false, mw, low); if (o) return o; }
      if (n > 9) for (let sz = 62; sz >= Math.max(low > 10 ? 40 : 34, min); sz -= 2) for (const mw of [150, 112, 92, 78]) { const o = make(sz, true, mw, low) || (sz < 50 && make(sz, false, mw, low)); if (o) return o; }
    }
    return null;
  };
  const mpTabRoot = () => {
    let el = $("mpTab"); if (el) return el;
    el = document.createElement("div"); el.id = "mpTab"; el.className = "mp-r mp-tb"; el.innerHTML = `<header class="mp-h"><button class="mp-bk" type="button" data-mp="back" aria-label="Назад">${mpI("back")}</button><h1>Стол</h1><button class="mp-mc" type="button" data-mp="card">${mpB()}<span>Моя карта</span></button></header><div class="mp-tv"><div class="mp-felt"></div><svg class="mp-ln" aria-hidden="true"></svg><div class="mp-ss"></div></div><footer class="mp-lg"></footer>`;
    const sh = document.createElement("div"); sh.id = "mpSh"; sh.className = "mp-sh"; sh.hidden = true; sh.setAttribute("role", "dialog"); $("vNotes").append(el, sh);
    el.addEventListener("click", (e) => { const k = e.target.closest("[data-mp]")?.dataset.mp; if (k === "back") return goBack(); if (k === "card") { haptic("tap"); return go("card"); } if (e.detail === 0) { const s0 = e.target.closest(".mp-s"); if (s0) return mpPick(s0.dataset.pid); } if (MP.pid && !e.target.closest(".mp-s, button, a") && e.target.closest(".mp-tv, .mp-lg")) mpShut(); });
    mpDrag(el.querySelector(".mp-tv")); mpShOn(sh); let t; addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => { if (S.view === "notes" && socOn() && !document.activeElement?.matches?.("textarea")) mpNotes(); }, 120); }); document.fonts?.ready.then(() => { mpTw.clear(); if (S.view === "notes" && socOn()) mpNotes(); }); return el;
  };
  const mpP = (p) => ({ id: p.uid, nick: p.name, tg_photo: p.photo });
  function mpTabDraw() {
    mpNav("notes"); if (Date.now() - MP.seen > 20000 && S.notes.gameId) { MP.seen = Date.now(); Promise.resolve(refreshDeaths()).catch(() => {}); }
    const el = mpTabRoot(), q = (s) => el.querySelector(s), ps = S.notes.players || [], n = ps.length, wide = innerWidth >= 900; if (MP.pid && !pById(MP.pid)) { MP.pid = MP.pick = null; }
    const mc = q(".mp-mc"); mc.hidden = !my.seat && n > 0; mc.classList.toggle("new", !!my.seat && !my.seat.seen_at);
    el.classList.toggle("sel", !!MP.pid); $("mpSh").hidden = !MP.pid; if (MP.pid) mpSheet();
    const ad = MP.adT ??= noAds() ? "" : adHTML(""), live0 = !!notesGameId() && notesGameId() === S.notes.gameId, g = live0 ? mpPhase() : null, al = ps.filter((p) => !p.out);
    const cnt = (c) => al.filter((p) => !p.self && (p.c || "gray") === c).length;
    mpSet(q(".mp-lg"), n ? `<div class="lg"><span class="r"><i></i>Верю<b>${cnt("red")}</b></span><span class="g"><i></i>Не знаю<b>${cnt("gray")}</b></span><span class="k"><i></i>Мафия<b>${cnt("black")}</b></span></div><p>Записи видишь только ты</p>${ad}` : `<p class="b">${!sb ? "Нет связи, проверь интернет" : notesGameId() ? "Игроки садятся за стол" : "После раздачи здесь сядут все игроки"}</p>${ad}`);
    // место для стола: всё, что осталось между шапкой и низом экрана или открытой карточкой
    const tv = q(".mp-tv"), W = Math.min(wide ? (MP.pid ? innerWidth - 420 : innerWidth) - 40 : innerWidth, 720), top = q(".mp-h").offsetHeight || 78, sh = MP.pid && !wide ? $("mpSh").offsetHeight : 0, lgH = MP.pid && !wide ? MP.lgH || 140 : (MP.lgH = q(".mp-lg").offsetHeight), full = Math.max(330, Math.min(innerHeight - top - lgH + (n > 16 ? 40 : 0), W * (n < 7 ? 1.16 : n < 10 ? 1.36 : n < 14 ? 1.42 : 1.7), 720));
    let L = null; if (n) { if (sh) L = mpLay(ps, W, Math.min(full, innerHeight - top - sh - 4), 40); for (let h = full, i = 0; !L && i < 14; i++, h += 40) L = mpLay(ps, W, h, 34); if (L && !sh && n < 10) for (let i = 1; i < 3 && L.sz < 60 && L.H < W * 1.16; i++) { const o = mpLay(ps, W, L.H + 26, 34); if (!o || o.sz <= L.sz) break; L = o; } } MP.tall = !!sh && !!L && L.H > innerHeight - top - sh;
    if (!L) { const w = Math.min(W, 430), h = Math.min(full, w * 1.12), rx = w / 2 - 46, ry = (h - 30) / 2 - 42; L = { O: [], sz: 64, W: w, H: h, cy: 42 + ry, rx, ry, fw: 2 * rx - 24, fh: 2 * ry - 16 }; } MP.lay = L;
    tv.style.cssText = `width:${L.W}px;height:${L.H}px`; el.style.setProperty("--sh", sh + "px");
    const fe = q(".mp-felt"); fe.style.cssText = `width:${L.fw}px;height:${L.fh}px;top:${L.cy}px;--fr:${Math.min(L.fw, L.fh) / 2}px`;
    const t = g?.p === "night" ? `Ночь ${g.r}` : g?.p === "day" ? `День ${g.r}` : g ? "Скоро ночь" : n ? "Прошлая игра" : "";
    mpSet(fe, `${L.lg || !n ? `<img src="logo-dacha-hub.webp" alt="" style="width:${n ? L.lg : 132}px">` : ""}${t ? `<b>${t}</b>` : ""}${n ? `<small>${g && (g.p === "night" || g.p === "day") ? `Живы ${al.length} из ${n}` : `${n} ${plural(n, "игрок", "игрока", "игроков")}`}</small>` : ""}`);
    const ss = q(".mp-ss"), old = new Map([...ss.children].map((x) => [x.dataset.pid, x]));
    if (!n) { if (ss.mpE !== L.W + L.H) { ss.innerHTML = Array.from({ length: 8 }, (_, i) => { const a = Math.PI / 2 + i * Math.PI / 4, x = L.W / 2 + Math.cos(a) * L.rx, y = L.cy + Math.sin(a) * L.ry; return `<div class="mp-s e" style="--pt:64px;--lw:110px;transform:translate(${x}px,${y}px)">${i ? '<span class="mp-e"></span>' : pTile(me, { tag: "span", c: "me" })}</div>`; }).join(""); ss.mpE = L.W + L.H; } mpSet(q(".mp-ln"), ""); return; }
    if (ss.mpE) { ss.innerHTML = ""; ss.mpE = 0; old.clear(); }
    ps.forEach((p, i) => { const o = L.O[i]; let x = old.get(p.id); old.delete(p.id); if (!x) { x = document.createElement("div"); x.className = "mp-s"; x.dataset.pid = p.id; ss.append(x); }
      const lw = Math.max(L.sz, o.m.w); if (MP.drag?.id !== p.id) x.style.transform = `translate(${o.x.toFixed(1)}px,${o.y.toFixed(1)}px)`; x.style.setProperty("--pt", L.sz + "px"); x.style.setProperty("--lw", lw + "px"); x.style.setProperty("--dx", o.dx.toFixed(1) + "px"); x.style.setProperty("--fs", o.m.f + "px"); x.classList.toggle("on", MP.pid === p.id); x.classList.toggle("sm", L.sz < 54);
      mpSet(x, mpT(mpP(p), { n: p.seat, c: p.self ? "me" : p.c || "gray", out: p.out, attr: `aria-label="${esc(p.name)}, место ${esc(p.seat)}${p.out ? ", вне игры" : p.self ? ", это ты" : `, ${{ red: "верю", black: "мафия" }[p.c] || "не знаю"}`}"` }) + (p.note ? '<em class="mp-nd" aria-hidden="true"></em>' : "")); });
    old.forEach((x) => x.remove()); mpLines();
    if (MP.pid && MP.tall && MP.top !== MP.pid) { const i = ps.findIndex((p) => p.id === MP.pid), y = top + L.O[i].y - (innerHeight - sh + top) / 2; el.scrollTo({ top: Math.max(0, y), behavior: mpCalm() ? "auto" : "smooth" }); } MP.top = MP.pid;
  }
  // связи: красная линия — играют вместе, чёрный пунктир — не вместе. У выбранного человека видны его связи, остальные бледнее
  const mpLines = () => { const L = MP.lay, ps = S.notes.players, svg = $("mpTab").querySelector(".mp-ln"); svg.setAttribute("viewBox", `0 0 ${L.W} ${L.H}`); const cx = L.W / 2, seen = new Set();
    mpSet(svg, arrows().map((r) => { const i = ps.findIndex((p) => p.id === r.a), j = ps.findIndex((p) => p.id === r.b), k = [i, j].sort().join(); if (i < 0 || j < 0 || i === j || seen.has(k)) return ""; seen.add(k); const a = L.O[i], b = L.O[j], mx = (a.x + b.x) / 2, my0 = (a.y + b.y) / 2, mid = Math.abs(mx - cx) < 80 && Math.abs(my0 - L.cy) < 105, c = !mid ? { x: mx + (cx - mx) * .3, y: my0 + (L.cy - my0) * .3 } : Math.abs(a.x - b.x) > Math.abs(a.y - b.y) ? { x: mx, y: 2 * (L.cy + (my0 > L.cy ? 1 : -1) * Math.max(80, L.fh * .35)) - my0 } : { x: 2 * (cx + (mx > cx ? 1 : -1) * Math.max(70, L.fw / 2 - 20)) - mx, y: my0 };   // через середину не идёт: там ночь и счёт
      const cut = (p) => { const d = Math.hypot(c.x - p.x, c.y - p.y) || 1, q = (L.sz / 2 + 5) / d; return `${(p.x + (c.x - p.x) * q).toFixed(1)} ${(p.y + (c.y - p.y) * q).toFixed(1)}`; }, d = `M${cut(a)}Q${c.x.toFixed(1)} ${c.y.toFixed(1)} ${cut(b)}`, red = relC(r) === "red";
      return `<g class="${red ? "r" : "k"}${MP.pid && r.a !== MP.pid && r.b !== MP.pid ? " dim" : ""}"><path class="h" d="${d}"/><path d="${d}"/></g>`; }).join("")); };
  const mpPick = (id) => { haptic("tap"); mpFlush(); if (MP.pid === id) return mpShut(); MP.pid = id; MP.pick = null; mpNotes(); };
  const mpShut = () => { mpFlush(); document.activeElement?.closest?.("#mpSh") && document.activeElement.blur(); MP.pid = MP.pick = null; mpNotes(); $("mpTab").scrollTo({ top: 0, behavior: mpCalm() ? "auto" : "smooth" }); };
  // нажал — карточка, зажал и потащил — пересадил
  const mpDrag = (tv) => {
    let pend = null; const stop = () => { if (pend) { clearTimeout(pend.t); pend = null; } };
    tv.addEventListener("pointerdown", (e) => { const el = e.target.closest(".mp-s:not(.e)"); if (!el || (e.button != null && e.button > 0)) return; stop(); pend = { el, x: e.clientX, y: e.clientY, t: setTimeout(() => { if (!pend) return; MP.drag = { el, id: el.dataset.pid }; el.classList.add("drag"); tv.classList.add("sort"); try { navigator.vibrate?.(15); } catch {} haptic("tap"); }, 380) }; try { el.setPointerCapture(e.pointerId); } catch {} });
    tv.addEventListener("pointermove", (e) => { if (pend && !MP.drag && Math.hypot(e.clientX - pend.x, e.clientY - pend.y) > 10) stop(); if (!MP.drag) return; e.preventDefault(); const r = tv.getBoundingClientRect(); MP.drag.el.style.transform = `translate(${e.clientX - r.left}px,${e.clientY - r.top}px)`; });
    const end = (e) => { const d = MP.drag; if (d) { const r = tv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, ps = S.notes.players, from = ps.findIndex((p) => p.id === d.id); let to = from, best = 1e9; MP.lay.O.forEach((o, i) => { const q = Math.hypot(o.x - x, o.y - y); if (q < best) { best = q; to = i; } });
        if (e.type === "pointerup" && from >= 0 && to !== from) { const [m] = ps.splice(from, 1); ps.splice(to, 0, m); save(); haptic("tap"); } d.el.classList.remove("drag"); tv.classList.remove("sort"); MP.drag = null; stop(); return mpNotes(); }
      if (pend) { const id = pend.el.dataset.pid; stop(); if (e.type === "pointerup") mpPick(id); } };
    tv.addEventListener("dragstart", (e) => e.preventDefault()); tv.addEventListener("pointerup", end); tv.addEventListener("pointercancel", end); tv.addEventListener("contextmenu", (e) => e.preventDefault()); tv.addEventListener("touchmove", (e) => { if (MP.drag && e.cancelable) e.preventDefault(); }, { passive: false });
  };

  /* ---------- карточка человека за столом ---------- */
  const MP_T = [["red", "Верю"], ["gray", "Не знаю"], ["black", "Мафия"]], MP_Q = ["Голосует за меня", "Молчит", "Под подозрением", "Путается в словах", "Защищает других", "Давит на всех"];
  const mpHas = (p, q) => (p.note || "").toLowerCase().includes(q.toLowerCase()), mpFlush = () => { if (MP.inp) { MP.inp = null; save(); } };
  // пометка одним касанием дописывает заметку, второе касание убирает
  const mpQuick = (p, q) => { let t = (p.note || "").trim(); if (mpHas(p, q)) { t = t.replace(new RegExp(`\\s*,?\\s*${q}\\.?`, "i"), "").replace(/^[\s,.]+/, "").trim(); t = t && t[0].toUpperCase() + t.slice(1); } else t = !t ? q : /[.!?]$/.test(t) ? `${t} ${q}` : `${t.replace(/[,;\s]+$/, "")}, ${q[0].toLowerCase()}${q.slice(1)}`; p.note = t; };
  const mpO = (p) => (p.self ? "" : '<button class="mp-o" type="button" data-ms="out">Вне игры</button>');
  function mpSheet(dir) {
    const sh = $("mpSh"), p = pById(MP.pid); if (!p) return; const key = `${p.id}|${MP.pick || ""}|${p.name}|${p.uid || ""}`; sh.setAttribute("aria-label", p.name);
    if (sh.mpK !== key) { sh.mpK = key; const x = `<button class="mp-x" type="button" data-ms="x" aria-label="Закрыть">${mpI("x")}</button>`;
      sh.innerHTML = MP.pick ? `<div class="mp-in"><header><span class="mp-w"><b>${REL.find((r) => r[0] === MP.pick)[1]}</b><small>${esc(p.name)}, место ${esc(p.seat)}</small></span><button class="mp-ok" type="button" data-ms="done">Готово</button></header><div class="pt-g mp-g${S.notes.players.some((o) => mpW(o.name) > 13) ? " w3" : ""}"></div></div>`
        : `<div class="mp-in"><header>${pTile(mpP(p), { tag: "span", cls: "mp-f0" })}<span class="mp-w"><b style="--w:${mpW(p.name)}">${mpSp(p.name).map(esc).join("<wbr>")}</b><span class="mp-y"><small></small>${mpW(p.name) > 11 ? mpO(p) : ""}</span></span>${mpW(p.name) > 11 ? "" : mpO(p)}${x}</header>${p.self ? "" : `<div class="mp-t">${MP_T.map(([c, l]) => `<button class="t-${c}" type="button" data-mt="${c}">${l}</button>`).join("")}</div>`}
          <textarea rows="1" maxlength="600" enterkeyhint="done" placeholder="${p.self ? "Мысли по игре" : "Что заметно по игре"}" aria-label="Заметка: ${esc(p.name)}"></textarea>${p.self ? "" : `<div class="mp-q">${MP_Q.map((q, i) => `<button type="button" data-mq="${i}">${q}</button>`).join("")}</div><div class="mp-l"></div>`}</div>`;
      const ta = sh.querySelector("textarea"); if (ta) { ta.value = p.note || ""; } sh.scrollTop = 0; if (dir && !mpCalm()) sh.firstChild.animate([{ transform: `translateX(${dir * 70}px)`, opacity: 0 }, { transform: "none", opacity: 1 }], { duration: 220, easing: "ease-out" }); }
    if (MP.pick) { mpSet(sh.querySelector(".mp-g"), S.notes.players.filter((o) => o.id !== p.id).map((o) => { const c = relC(relOf(p.id, o.id)); return mpT(mpP(o), { n: o.seat, on: c === MP.pick, out: o.out, attr: `data-mk="${esc(o.id)}" aria-pressed="${c === MP.pick}"`, sub: c && c !== MP.pick ? (c === "red" ? "Играет с" : "Не играет с") : "" }); }).join("")); return; }
    sh.querySelector(".mp-w small").textContent = `Место ${p.seat}${p.self ? ", это ты" : ""}`; const o = sh.querySelector(".mp-o"); if (o) { o.textContent = p.out ? "Вернуть" : "Вне игры"; } sh.classList.toggle("off", !!p.out);
    sh.querySelectorAll("[data-mt]").forEach((b) => b.setAttribute("aria-pressed", (p.c || "gray") === b.dataset.mt)); sh.querySelectorAll("[data-mq]").forEach((b) => b.setAttribute("aria-pressed", mpHas(p, MP_Q[+b.dataset.mq])));
    const ta = sh.querySelector("textarea"); if (ta !== document.activeElement && ta.value !== (p.note || "")) ta.value = p.note || ""; mpGrow(ta);
    const l = sh.querySelector(".mp-l"); if (l) mpSet(l, REL.map(([c, t]) => { const L = relWith(p.id, c); return `<div class="${c}"><button type="button" data-mr="${c}" aria-label="${t}: ${L.map((x) => esc(x.name)).join(", ") || "выбрать"}"><b>${t}</b><em>${mpI("plus")}</em>${L.length ? `<i class="fs">${L.map((x) => pTile(mpP(x), { tag: "span", n: x.seat, out: x.out })).join("")}</i>` : ""}</button></div>`; }).join(""));
  }
  const mpGrow = (ta) => { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight + 2, 104) + "px"; };
  const mpNext = (d) => { const ps = S.notes.players, i = ps.findIndex((p) => p.id === MP.pid); if (i < 0 || ps.length < 2) return; mpFlush(); document.activeElement?.closest?.("#mpSh") && document.activeElement.blur(); haptic("tap"); MP.pid = ps[(i + d + ps.length) % ps.length].id; MP.pick = null; mpSheet(d); mpNotes(); };
  const mpShOn = (sh) => {
    sh.addEventListener("click", (e) => { const b = e.target.closest("button"), p = pById(MP.pid); if (!b || !p) return; const d = b.dataset; if (d.ms === "x") { haptic("tap"); return mpShut(); } haptic("tap");
      if (d.mt) { p.c = d.mt; save(); } else if (d.mq) { mpQuick(p, MP_Q[+d.mq]); const ta = sh.querySelector("textarea"); ta.value = p.note; save(); } else if (d.mr) MP.pick = d.mr; else if (d.ms === "done") MP.pick = null; else if (d.mk) relSet(p.id, d.mk, relC(relOf(p.id, d.mk)) === MP.pick ? null : MP.pick); else if (d.ms === "out") { p.out = !p.out; p.outAt = p.out ? Date.now() : 0; save(); }
      mpNotes(); });
    sh.addEventListener("input", (e) => { const p = pById(MP.pid); if (e.target.tagName !== "TEXTAREA" || !p) return; p.note = e.target.value; MP.inp = p.id; save(true); mpGrow(e.target); sh.querySelectorAll("[data-mq]").forEach((b) => b.setAttribute("aria-pressed", mpHas(p, MP_Q[+b.dataset.mq]))); });
    sh.addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey && e.target.tagName === "TEXTAREA") { e.preventDefault(); e.target.blur(); } if (e.key === "Escape") mpBack(); });
    sh.addEventListener("focusout", (e) => { if (e.target.tagName === "TEXTAREA") { mpFlush(); setTimeout(() => { if (S.view === "notes" && socOn()) mpNotes(); }, 60); } });
    // свайп вбок — следующий человек, вниз — закрыть
    let x0 = null, y0 = 0, pid0; sh.addEventListener("pointerdown", (e) => { x0 = e.target.closest("textarea, .mp-q, .mp-g") ? null : e.clientX; y0 = e.clientY; pid0 = e.pointerId; });
    sh.addEventListener("pointermove", (e) => { if (x0 == null || e.pointerId !== pid0 || MP.pick) return; const dx = e.clientX - x0, dy = e.clientY - y0; if (Math.abs(dx) > 54 && Math.abs(dx) > Math.abs(dy) * 1.6) { x0 = null; MP.sw = Date.now(); mpNext(dx < 0 ? 1 : -1); } else if (dy > 70 && dy > Math.abs(dx) * 1.6 && sh.scrollTop < 2) { x0 = null; MP.sw = Date.now(); mpShut(); } });
    ["pointerup", "pointercancel"].forEach((k) => sh.addEventListener(k, () => { x0 = null; })); sh.addEventListener("click", (e) => { if (Date.now() - (MP.sw || 0) < 350) { e.stopPropagation(); e.preventDefault(); } }, true);
    // клавиатура: карточка поднимается над ней, поле видно
    const vv = window.visualViewport, kb = () => { const ta = document.activeElement?.closest?.("#mpSh") ? document.activeElement : null, k = vv && ta ? Math.max(0, innerHeight - vv.height - vv.offsetTop) : 0; sh.style.setProperty("--kb", k + "px"); sh.style.setProperty("--vh", (vv && ta ? vv.height : innerHeight) + "px"); if (ta) ta.scrollIntoView({ block: "nearest" }); }; vv?.addEventListener("resize", kb); vv?.addEventListener("scroll", kb); sh.addEventListener("focusin", () => setTimeout(kb, 60)); sh.addEventListener("focusout", () => setTimeout(kb, 60)); kb();
  };

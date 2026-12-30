  /* ========== 30.12 «Ты онлайн»: полоска над вкладками. Включил — пока открыто приложение, дачники видят тебя на планете ========== */
  // ONL.me = {on, mode: city|spot, n, cc, la, ln}; ONL.list = [{u, n, cc, la, ln, x: точное место}] — кто сейчас в приложении и показывает себя
  const ONL = { me: null, list: [], ok: false, at: 0, spotAt: 0, busy: false, t: 0 };
  const onlOf = (u) => ONL.list.find((x) => x.u === u) || null;
  const onlApply = (d) => { if (!d) return; ONL.me = d.me || null; ONL.list = Array.isArray(d.list) ? d.list : []; ONL.ok = true; ONL.at = Date.now(); onlDraw(); try { if (S.view === "map") { socMapDraw(); if (ONL.was !== !!ONL.me?.on) { ONL.was = !!ONL.me?.on; gbFit(); } } } catch {} };
  const onlCall = async (p_do, o = {}) => { const d = await sqRpc("so_here", { p_do, ...o }); onlApply(d); return d; };
  const onlTown = async (la, ln) => { try { await gbCities(); const c = gbNearCity(la, ln); return c && c.km < 70 ? { p_n: c.c.n, p_cc: c.c.cc } : {}; } catch { return {}; } };
  // «Только город» — это город выбранной дачи. Другой — только если человек сам его назвал; сменил дачу, и город снова её
  const onlCity = () => { const m = EVW.city.find((c) => c.u === me?.id); return m ? { n: m.n, cc: m.cc, la: +m.la, ln: +m.ln } : dchCt(dchCur()); };
  const onlP = (q = onlCity()) => ({ p_mode: "city", p_n: q.n, p_cc: q.cc, p_la: q.la, p_ln: q.ln });
  // сменил дачу, пока онлайн: метка сразу переезжает вместе с тобой
  const onlMove = () => { const m = ONL.me; if (!m?.on || m.mode !== "city") return; const q = onlCity(), x = onlOf(me.id); Object.assign(m, q); if (x) Object.assign(x, q); onlCall("on", onlP(q)).catch(() => {}); };
  // точное место: телефон спрашивает разрешение сам; не дал — честно говорим и показываем город
  const onlSpot = async () => { const h = await getHere(); if (h?.lat == null) return null; ONL.spotAt = Date.now(); return { p_mode: "spot", p_la: h.lat, p_ln: h.lng, ...(await onlTown(h.lat, h.lng)) }; };
  const onlOn = async (mode, c) => { if (ONL.busy) return false; ONL.busy = true; onlDraw(); try { let o = null;
      if (mode === "spot") { o = await onlSpot(); if (!o) toast("Телефон не дал точное место, показываю только город"); }
      if (!o) o = onlP(c || onlCity());
      await onlCall("on", o); haptic("card"); return true; } catch (e) { sqErr(e); return false; } finally { ONL.busy = false; onlDraw(); } };
  const onlOff = async () => { if (ONL.busy) return; ONL.busy = true; const was = ONL.me; ONL.me = { ...ONL.me, on: false }; onlDraw(); try { await onlCall("off"); } catch (e) { ONL.me = was; sqErr(e); } finally { ONL.busy = false; onlDraw(); } };
  // раз в 45 секунд «я здесь»; выключен — раз в полторы минуты смотрим, кто онлайн. Свернул приложение — сразу пропал
  const onlBeat = async () => { if (!socOn() || !sb || document.hidden || ONL.busy) return; const on = ONL.me?.on; if (Date.now() - ONL.at < (on ? 40000 : 85000)) return; ONL.at = Date.now();
    try { if (!on) { await onlCall("look"); if (ONL.me?.on) await onlWake(); return; }
      if (ONL.me.mode === "spot" && (ONL.me.la == null || Date.now() - ONL.spotAt > 180000)) return await onlWake(); await onlCall("on", ONL.me.mode === "spot" ? {} : onlP()); } catch {} };
  const onlWake = async () => { const m = ONL.me; if (!m?.on) return; if (m.mode === "spot") { const o = await onlSpot(); if (o) return onlCall("on", o); } return onlCall("on", onlP()); };
  const onlBye = () => { if (socOn() && ONL.me?.on && !ONL.gone) { ONL.gone = true; sqRpc("so_here", { p_do: "bye" }).catch(() => {}); } };
  document.addEventListener("visibilitychange", () => { if (document.hidden) return onlBye(); if (ONL.gone) { ONL.gone = false; ONL.at = 0; onlWake().catch(() => {}); } else onlBeat(); }); window.addEventListener("pagehide", onlBye);
  setInterval(onlBeat, 15000);
  function onlDraw() { const bar = document.getElementById("ui2Tab"), R = document.documentElement, on = !!ONL.me?.on; let el = document.getElementById("onlBar"); const show = socOn() && bar && ONL.ok; R.classList.toggle("onbar", !!show); if (!show) return el?.remove();
    if (!el || el.parentNode !== bar) { el?.remove(); el = document.createElement("div"); el.id = "onlBar"; bar.prepend(el); el.onclick = (e) => { e.stopPropagation(); const b = e.target.closest("[data-onl]"); if (!b) return; haptic("tap"); const k = b.dataset.onl; if (k === "who") return socMapGo({ people: 1 }); if (k === "set") return onlSheet(); if (ONL.busy) return; if (ONL.me?.on) return onlOff(); if (!ONL.me?.mode) return onlSheet(); onlOn(ONL.me.mode); }; }
    const L = ONL.list.filter((x) => x.u !== me.id), n = L.length, k = on ? (innerWidth > 374 ? 3 : 2) : innerWidth > 402 ? 2 : 1, F = L.slice(0, k).map((x) => avaP(personOf(x.u))).join(""), rest = L.length - Math.min(k, L.length);
    const h = `<div class="ob${on ? " on" : ""}${ONL.busy ? " wait" : ""}"><button type="button" data-onl="${on ? "set" : "sw"}" class="ot"><i></i><b>${on ? "Ты онлайн" : "Показать себя"}</b></button>${n ? `<button type="button" data-onl="who" class="of" aria-label="Кто онлайн, показать на планете">${F}${on ? (rest ? `<u>ещё ${rest}</u>` : "") : `<u>${n} онлайн</u>`}</button>` : `<span class="of"></span>`}<button type="button" data-onl="sw" class="os" role="switch" aria-checked="${on}" aria-label="Показывать меня на планете"><i></i></button></div>`;
    if (el.sqh !== h) { el.innerHTML = h; el.sqh = h; } }
  // где показать: первый раз и потом по нажатию на «Ты онлайн»
  function onlSheet() { let c = onlCity(), mode = ONL.me?.on ? ONL.me.mode : ONL.me?.mode || "city"; const v = sqSheet("Где тебя показать", `<div class="on-sh"></div>`), box = v.querySelector(".on-sh");
    const op = (k, i, t, s, x = "") => `<div class="op"><button type="button" role="radio" data-m="${k}" aria-checked="${mode === k}">${stk(i)}<span><b>${t}</b><small>${s}</small></span></button>${x}</div>`;
    const draw = () => { box.innerHTML = `<h2>Где тебя показать?</h2><p>Пока ты в приложении, дачники видят тебя на планете. Закроешь приложение, и ты пропадёшь с неё</p><div role="radiogroup" aria-label="Где тебя показать">${op("city", "planet", "Только город", `Видно: ${esc(c.n)}, без улицы`, `<button type="button" class="oc" data-city>Сменить город</button>`)}${op("spot", "map", "Точное место", "Видно дом, где ты сейчас")}</div><button class="u3-all blue" type="button" data-go>${ONL.me?.on ? "Готово" : "Показать себя"}</button>${ONL.me?.on ? `<button class="u3-all" type="button" data-off>Не показывать</button>` : ""}`; };
    draw(); v.addEventListener("click", async (e) => { const m = e.target.closest("[data-m]"); if (m) { haptic("tap"); mode = m.dataset.m; return draw(); } if (e.target.closest("[data-off]")) { v.remove(); return onlOff(); }
      if (e.target.closest("[data-city]")) { haptic("tap"); return cityPick((q) => { c = { n: q.n, cc: q.cc, la: q.la, ln: q.ln }; c.own = true; mode = "city"; draw(); }); }
      const b = e.target.closest("[data-go]"); if (!b || b.disabled) return; b.disabled = true; if (c.own) { EVW.city = [...EVW.city.filter((x) => x.u !== me.id), { u: me.id, n: c.n, cc: c.cc, la: c.la, ln: c.ln }]; sqRpc("so_city_set", { p_city: c.n, p_cc: c.cc, p_la: c.la, p_ln: c.ln }).then(() => evwLoad(true)).catch(() => {}); } if (await onlOn(mode, c)) v.remove(); else b.disabled = false; }); return v; }

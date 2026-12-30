  /* ========== 30.12 Новый год: ивент «Новый год на Даче» и прежняя афиша виллы это один список людей. «Я буду» сразу ведёт к программе и билетам ========== */
  function nyeIs(e) { return !!e && e.id === "2043683c-798f-4d92-9bed-b27331079c76" && Date.now() < NY_END; }
  function nyeBtn() { return `<button class="nye-b" type="button" data-nyeopen>${stk("ticket")}<span><b>Программа и билеты</b><small>От 6\u00a0000\u00a0฿</small></span>${u3Svg(U3_GO)}</button>`; }
  // на прежней главной ивент стоит вверху самой афишей, второй раз ниже она не повторяется
  function nyeTop() { try { return !socOn() && hubTop().list.some((x) => nyeIs(x.e)); } catch { return false; } }
  function nyeSlot() { const b = $("weekList").querySelector("[data-nyslot]"); if (!b) return; if (!b.firstChild) b.innerHTML = nyHTML(); nyGoLoad().catch(() => {}); }
  function nyeSheet(fresh) {
    if (document.querySelector(".nye-v")) return;
    const was = nyOpen.all; nyOpen.all = true;
    const h = nyHTML().replace(/ id="ny(Go|All|Det-std|Det-vip)"/g, (m, k) => (k === "Go" ? " data-nygo" : "")).replace(/ aria-controls="[^"]*"/g, ""); nyOpen.all = was;
    const v = document.createElement("div"); v.className = "veil bank-veil nye-v";
    v.innerHTML = `<div class="nye" role="dialog" aria-modal="true" aria-label="Новый год: программа и билеты">${h}<button class="nye-x" type="button" data-close aria-label="Закрыть">${u3Svg('<path d="m6 6 12 12M18 6 6 18"/>')}</button></div>`;
    const card = v.querySelector(".ny"); card.querySelector(".ny-more")?.remove();
    if (fresh) card.querySelector(".ny-ts").insertAdjacentHTML("afterbegin", '<p class="nye-ok"><b>Ты в списке!</b>Место закрепит билет, выбери свой</p>');
    v.addEventListener("click", (e) => { if (e.target === v || e.target.closest("[data-close]")) { haptic("tap"); return v.remove(); } nyClick(e, card); });
    document.body.append(v); nyGoLoad(true).catch(() => {});
  }
  document.addEventListener("click", (e) => { if (!e.target.closest?.("[data-nyeopen]")) return; e.stopPropagation(); e.preventDefault(); haptic("tap"); nyeSheet(); }, true);

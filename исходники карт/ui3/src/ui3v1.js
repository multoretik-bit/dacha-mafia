
  /* ========== 22.12 UI3 — пересборка: Дом · Ивенты · Игры · Дачники · Я. Видит только владелец (can_grant_premium), выключается в «Настройках» ========== */
  function u3On() { return document.documentElement.classList.contains("ui3"); }
  const u3Svg = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const U3_CAL = '<rect x="3.5" y="5" width="17" height="15.5" rx="3.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/><path d="m9 15 2.200 2.200L15.200 13"/>', U3_GO = '<path d="m9 5 7 7-7 7"/>', U3_PLUS = '<path d="M12 5v14M5 12h14"/>';
  const U3_TABS = [U2_TABS[0], ["plans", "Ивенты", U3_CAL], ["online", "Игры", U2_TABS[2][2]], U2_TABS[1], U2_TABS[4]];
  function u2Tabs() { return u3On() ? U3_TABS : U2_TABS; }
  const U3_ROOT = ["hub", "plans", "online", "crew", "ratings"];
  const u3Tab = (v) => (["hub", "inbox"].includes(v) ? 0 : ["plans", "home", "player", "sport", "sportorg", "sportlist", "sportrate", "cevent", "events", "deck"].includes(v) ? 1 : v === "online" ? 2
    : ["crew", "ratings", "people", "month"].includes(v) || (v === "profile" && profileId !== me?.id) ? 3 : 4);
  const u3IsRoot = (v) => U3_ROOT.includes(v) || (v === "profile" && profileId === me?.id);
  const u3Move = (view) => { const U = ui2St(), R = document.documentElement, i = u3Tab(view), root = u3IsRoot(view), was = U.u3;
    R.classList.toggle("u3-root", root); U.u3 = { i, root };
    R.dataset.mv = !was || U.u3seg ? "" : navBack ? "back" : was.root && root ? (i > was.i ? "r" : i < was.i ? "l" : "") : root ? "back" : "fwd"; };
  const u3Words = (on) => [["goPlayer", "Моя роль", "Карта придёт сюда, когда ведущий раздаст. Здесь же заметки"], ["goHost", "Раздать карты", "Собрать стол, раздать роли и вести игру"],
    ["spOrgBtn", "Для ведущего", ""], ["spPlrBtn", "Сесть за стол", "Войти по коду и получить свои карты"]].forEach(([id, t, d]) => {
    const a = $(id)?.querySelector(".mode-title"), b = $(id)?.querySelector(".mode-text"); if (!a || !b) return;
    if (!a.dataset.o) { a.dataset.o = a.textContent; b.dataset.o = b.textContent; }
    a.textContent = on ? t : a.dataset.o; if (d) b.textContent = on ? d : b.dataset.o; });
  function ui3Set(g) {
    const R = document.documentElement; let v = null; try { v = localStorage.getItem("dachaUi3"); if (!g) localStorage.removeItem("dachaUi3"); else if (v == null) localStorage.setItem("dachaUi3", "1"); } catch {}
    const on = !!g && v !== "0", had = R.classList.contains("ui3"); u3Words(on); { const s = $("goList")?.querySelector("span"); if (s) s.textContent = on ? "Все даты" : "Запись"; }
    if (on === had && !!document.getElementById("ui2Tab")?.dataset.u3 === on) return;
    R.classList.toggle("ui3", on); document.getElementById("ui2Tab")?.remove(); try { dxGamesTab(); } catch {}
    if (!on) { ["u3Seg", "u3Me", "u3Turn"].forEach((x) => $(x)?.remove()); delete R.dataset.mv; R.classList.remove("u3-root"); if (S.view === "plans") return go("online"); }
    if (S.view) ui2Nav(S.view);
  }
  const u3Toggle = () => { const on = u3On(); try { localStorage.setItem("dachaUi3", on ? "0" : "1"); } catch {} ui3Set(true); go("hub"); toast(on ? "Вернул прежний вид" : "Включил новый вид"); };
  // «Дачники»: люди, рейтинг и карта — одна вкладка
  const u3Seg = () => {
    const v = S.view; let el = $("u3Seg"); if (!u3On() || !me || !["crew", "ratings"].includes(v)) { el?.remove(); return; }
    if (!el) { el = document.createElement("div"); el.id = "u3Seg"; el.setAttribute("role", "tablist");
      el.onclick = (e) => { const b = e.target.closest("[data-s]"); if (!b || b.getAttribute("aria-selected") === "true") return; haptic("tap"); const k = b.dataset.s, U = ui2St();
        if (k !== "rat") { crewTab = k; if (S.view === "crew") return renderCrew(); }
        else U.rk = null;
        U.u3seg = true; navBack = true; try { go(k === "rat" ? "ratings" : "crew"); } finally { navBack = false; U.u3seg = false; } }; }
    const cur = v === "ratings" ? "rat" : crewTab, h = [["list", "Люди"], ["rat", "Рейтинг"], ["map", "Карта"]].map(([k, l]) => `<button type="button" role="tab" data-s="${k}" aria-selected="${k === cur}">${l}</button>`).join("");
    if (el.innerHTML !== h) el.innerHTML = h; const host = $(v === "crew" ? "vCrew" : "vRat"); if (host.firstElementChild !== el) host.prepend(el);
  };
  // значки на вкладках: где ждут моего хода; у владельца — новые запросы
  const u3Wait = () => (me ? W.games.filter((g) => gInv(g) || (g.status === "active" && (g.turn === me.id || seaMustPlace(g)))) : []);
  const u3Badges = () => { if (!u3On()) return; const bar = document.getElementById("ui2Tab"); if (!bar) return;
    [["2", u3Wait().length], ["4", canGrant ? REQN : 0]].forEach(([t, n]) => { const b = bar.querySelector(`[data-t="${t}"]`); let em = b.querySelector("em"); if (!em) { em = document.createElement("em"); b.append(em); } em.hidden = !n; em.textContent = n > 9 ? "9+" : n; });
    u3Turn(); };
  const u3Turn = () => { let el = $("u3Turn"); if (!u3On()) { el?.remove(); return; }
    if (!el) { el = document.createElement("div"); el.id = "u3Turn"; $("hubActs").after(el); el.onclick = (e) => { const b = e.target.closest("[data-g]"); if (b) { haptic("tap"); go("game", b.dataset.g); } else if (e.target.closest("button")) { haptic("tap"); go("online"); } }; }
    const L = u3Wait(); el.hidden = !L.length; if (!L.length) { el.innerHTML = ""; return; }
    const g = L[0], inv = gInv(g), one = L.length === 1;
    el.innerHTML = `<button class="u3-turn" type="button"${one ? ` data-g="${g.id}"` : ""}>${u2Emb(g.kind === "sea2" ? "sea" : g.kind)}<span><b>${one ? (inv ? "Тебя зовут сыграть" : "Твой ход") : `Тебя ждут в ${L.length} играх`}</b><small>${one ? `${esc(GAMES_W[g.kind]?.name || "Игра")}, ${esc(personOf(gOpp(g)).nick)}` : "Открой и сделай ход"}</small></span>${u3Svg(U3_GO)}</button>`; };
  // «Ивенты»: наверху игры, под ними всё расписание одним списком
  const u3Sched = (list) => `<div class="sr-l">${list.map(soonRow).join("")}</div>`;
  let u3More = false;
  const u3Plans = () => {
    const box = $("vPlans"); if (!box || S.view !== "plans") return;
    const kinds = [["mafia", "Мафия", "#D8232F"], ["volley", "Волейбол", "#F27A1A"], ["foot", "Футбол", "#14903F"], ["pool", "Бильярд", "#1C6FA6"], ["bunker", "Бункерные", "#5F6472"]];
    const head = `<div class="u3-kinds" role="group" aria-label="Игры вживую">${kinds.map(([k, l, c]) => `<button type="button" data-u3k="${k}" style="--gc:${c}"><i>${prIc(k)}</i>${l}</button>`).join("")}</div>`;
    let body;
    if (!me) body = loginPrompt();
    else if (!ev.loaded || !sp.loaded) body = hubFail ? `<div class="u3-none"><b>Расписание не загрузилось</b><p>Проверь интернет и попробуй ещё раз</p><button class="u3-all" type="button" data-u3again>Обновить</button></div>` : `<div class="wk-load" aria-label="Загружаю"></div>`;
    else {
      const today = weekAll(0, 0), week = weekAll(1, 6), far = weekAll(7, 30), cut = u3More ? far : far.slice(0, 5);
      const sec = (h, l) => (l.length ? `<section><h2 class="hs-h">${h}</h2>${u3Sched(l)}</section>` : "");
      body = today.length + week.length + far.length ? sec("Сегодня", today) + sec("На этой неделе", week) + (far.length ? `<section><h2 class="hs-h">Дальше</h2>${u3Sched(cut)}${far.length > cut.length ? `<button class="u3-all" type="button" data-u3more>Показать ещё ${far.length - cut.length}</button>` : ""}</section>` : "")
        : `<div class="u3-none"><b>Новых дат пока нет</b><p>Ведущие скоро добавят. А можно собрать людей на свою встречу</p><button class="u3-all blue" type="button" data-u3make>Создать ивент</button></div>`;
    }
    const h = head + body; if (box.dataset.h !== h) { box.innerHTML = h; box.dataset.h = h; }
  };
  const u3Load = () => Promise.all([ev.loaded ? null : loadEvents(), sp.loaded ? null : loadSports(), people.length ? null : loadPeople()]).then(() => { hubFail = false; }, () => { hubFail = true; }).then(u3Refresh);
  const renderPlans = () => { if (!u3On()) return go("online"); u3Plans(); if (!me || !sb) return; u3Load(); loadCevents().then(u3Refresh).catch(() => {}); subscribeCevents(); };
  function u3Refresh() { if (!u3On()) return; if (S.view === "plans") u3Plans(); if (S.view === "profile" && profileId === me?.id && $("u3Me")) u3Me(me.id); }
  $("vPlans").onclick = (e) => {
    const k = e.target.closest("[data-u3k]")?.dataset.u3k; if (k) { haptic("tap"); return k === "mafia" ? go("home") : go("sport", k); }
    if (e.target.closest("[data-u3more]")) { haptic("tap"); u3More = true; return u3Plans(); }
    if (e.target.closest("[data-u3make]")) { haptic("tap"); return openMake(); }
    if (e.target.closest("[data-u3again]")) { haptic("tap"); return u3Load(); }
    evCardClick(e);
  };
  // «Игры»: плитки, по нажатию — что за игра и с кем играть
  const U3_G = { nardy: "Вдвоём или с ботом", sea: "Вдвоём или 2 на 2", chess: "Вдвоём или с ботом", checkers: "Вдвоём или с ботом", durak: "От 2 до 8 игроков", poker: "От 2 до 8 игроков", magnat: "От 2 до 6 игроков" };
  const U3_GT = { nardy: "Длинные нарды. Кидай кубики и первым заведи все шашки в дом.", sea: "Расставь флот и потопи чужой. Попал, значит стреляешь ещё раз.", chess: "Обычные шахматы: поставь мат королю.", checkers: "Русские шашки: сруби все шашки соперника.", durak: "Подкидной дурак. Избавься от карт раньше остальных.", poker: "Покер на фишки: собери лучшую комбинацию или заставь всех сбросить.", magnat: "Покупай участки Пхукета, строй домики и заключай сделки." };
  const u3Games = () => { const box = $("hubOnline"); if (!u3On() || !box) return;
    box.insertAdjacentHTML("beforeend", `<div class="u3-games">${Object.keys(U3_G).map((k) => `<button class="u3-g" type="button" data-u3g="${k}" style="background-image:url(tiles/${k}.svg?v=${k === "nardy" ? 1 : 3})"><b>${GAMES_W[k].name}</b><small>${U3_G[k]}</small></button>`).join("")}</div><button class="u3-all" type="button" data-u3rate style="margin-top:20px">Кто лучше всех играет</button>`); };
  $("hubOnline").addEventListener("click", (e) => { const b = e.target.closest("[data-u3g]"); if (b) { haptic("tap"); return me ? u3GameOpen(b.dataset.u3g) : go("auth"); } if (e.target.closest("[data-u3rate]")) { haptic("tap"); ui2St().rk = "online"; go("ratings"); } });
  const u3GameOpen = (k) => { const src = document.querySelector(`#hubOnline .w-gtile.g-${k} .w-gacts`); if (!src) return;
    const v = document.createElement("div"); v.className = "veil u2-lv-veil"; const B = [...src.querySelectorAll("button")];
    v.innerHTML = `<div class="u2-lv u3-gs" role="dialog" aria-modal="true" aria-label="${GAMES_W[k].name}"><div class="u3-gs-art" style="background-image:url(tiles/${k}.svg?v=${k === "nardy" ? 1 : 3})"></div><h2>${GAMES_W[k].name}</h2><p>${U3_GT[k]}</p>
      <div>${B.map((b, i) => `<button class="u3-all${i ? "" : " blue"}" type="button" data-i="${i}">${esc(b.textContent.trim())}</button>`).join("")}<button class="u2-btn ghost" type="button" data-close style="margin-top:10px">Закрыть</button></div></div>`;
    v.addEventListener("click", (e) => { if (e.target === v || e.target.closest("[data-close]")) return v.remove(); const b = e.target.closest("[data-i]"); if (b) { v.remove(); B[+b.dataset.i].click(); } });
    document.body.append(v); };
  // «Я»: мои планы, инструменты ведущего и остальное — подписанными строками
  const u3Me = (id) => {
    let el = $("u3Me"); if (!u3On() || !me || id !== me.id) { el?.remove(); return; }
    if (!el) { el = document.createElement("div"); el.id = "u3Me"; el.onclick = (e) => { const b = e.target.closest("[data-u3]"); if (!b) return evCardClick(e); haptic("tap"); const [a, x] = b.dataset.u3.split(":");
        if (a === "go") return go(x); if (a === "org") return x === "bunker" ? go("shron", "host") : go("sportorg", x); if (a === "pass") return dxPassOpen(me.id); if (a === "make") return openMake(); if (a === "lab") return openLab(); if (a === "lvl") return ui2LvlInfo(); }; }
    const card = document.querySelector("#vProfile .prof-card"); if (card.nextElementSibling !== el) card.after(el);
    const plans = ev.loaded && sp.loaded ? weekAll(0, 30).filter((x) => (x.kind === "community" ? ceMine(x.e, x.day) : isMine(x.e))) : null;
    const row = (a, ic, t, s, n = 0, cls = "") => `<button class="u2-set-row ${cls}" type="button" data-u3="${a}"><span class="ic">${u3Svg(ic)}</span><span class="t"><b>${t}</b><small>${s}</small></span>${n ? `<i class="mk-n">${n > 9 ? "9+" : n}</i>` : `<i aria-hidden="true">›</i>`}</button>`;
    const sport = Object.keys(SPORTS).filter((k) => isSportHost(k)), maf = canHost();
    const host = !isAnyHost() ? "" : `<section><h2 class="hs-h">Ведущему</h2><div class="u2-set-list">
      ${maf ? row("go:host", U2_CARDS, "Раздать карты", "собрать стол и вести мафию", 0, "main") + row("go:events", '<rect x="5" y="4" width="14" height="17" rx="2.500"/><path d="M9 4.500V3.500h6v1M9 10h6M9 14h6M9 18h3"/>', "Запись и оплата", "кто идёт на мафию и кто заплатил") : ""}
      ${row("make", U3_PLUS, "Создать игру", "дата в календаре и анонс в боте")}
      ${canGrant ? row("go:requests", '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.450 5.110 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.450-6.890A2 2 0 0 0 16.760 4H7.240a2 2 0 0 0-1.790 1.110z"/>', "Запросы", REQN ? `ждут ответа: ${REQN}` : "пополнения, премиум, ивенты на проверке", REQN) + row("lab", '<path d="M9 3h6M10 3v6L4.500 18.500A1.700 1.700 0 0 0 6 21h12a1.700 1.700 0 0 0 1.500-2.500L14 9V3"/><path d="M7.500 15h9"/>', "Тест игр", "игры с ботами и первый вход новичка") : ""}
      ${sport.length ? `<div class="u3-sp"><small>Итоги дня и расписание</small><div>${sport.map((k) => `<button type="button" data-u3="org:${k}">${prIc(k)}${meta(k).name}</button>`).join("")}</div></div>` : ""}</div></section>`;
    const more = `<section><h2 class="hs-h">Ещё</h2><div class="u2-set-list">${row("lvl", U2_SIC.star, "Мой уровень", "из чего складывается и как растёт")}${row("pass", U2_SIC.face, "Паспорт дачника", "твои игры, победы и дачи")}${row("go:fm", '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>', "DACHA FM", "музыка и подкасты дачников")}</div></section>`;
    const h = `<section><h2 class="hs-h">Мои планы</h2>${plans == null ? `<div class="wk-load" aria-label="Загружаю"></div>` : plans.length ? u3Sched(plans.slice(0, 4)) : `<div class="u3-none"><b>Планов пока нет</b><p>Выбери игру или встречу и нажми «Я буду»</p><button class="u3-all blue" type="button" data-u3="go:plans">Выбрать ивент</button></div>`}</section>${host}${more}`;
    if (el.dataset.h !== h) { el.innerHTML = h; el.dataset.h = h; }
    if (plans == null && !el.dataset.l) { el.dataset.l = "1"; u3Load(); }
  };
  const U2_CARDS = '<rect x="4" y="4.500" width="11" height="15" rx="2.200" transform="rotate(-8 9.500 12)"/><path d="m13.500 5.200 4.300.700a2 2 0 0 1 1.650 2.300l-1.700 10a2 2 0 0 1-2.300 1.650l-1-.200"/>';

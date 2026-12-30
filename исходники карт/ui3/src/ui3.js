
  /* ========== 22.12 UI3 — пересборка: Дом · Ивенты · Игры · Дачники · Я. Видит только владелец (can_grant_premium), выключается в «Настройках» ========== */
  function u3On() { return document.documentElement.classList.contains("ui3"); }
  const u3Svg = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const U3_GO = '<path d="m9 5 7 7-7 7"/>';
  const stk = (k) => `<img class="u3s" src="ui3/${k}.webp?v=1" alt="" draggable="false" decoding="sync">`;
  let u3Pre = null;   // наклейки грузятся заранее, чтобы вкладки открывались сразу с ними
  const u3Warm = () => { u3Pre = u3Pre || "home ticket pad faces mafia volley foot pool bunker meet trip party bday pack five nardy sea chess checkers durak poker magnat cup map pass horn vinyl cards list mail flask star".split(" ").map((k) => { const i = new Image(); i.src = `ui3/${k}.webp?v=1`; i.decode?.().catch(() => {}); return i; }); };
  const U3_TABS = [["hub", "Дом", "home"], ["plans", "Ивенты", "ticket"], ["online", "Игры", "pad"], ["crew", "Дачники", "faces"], ["profile", "Я", ""]];
  // наклейка ивента: у игр своя, у встреч дачников — по смыслу названия
  const u3St = (x) => { if (x.kind !== "community") return SPORTS[x.kind] ? x.kind : "mafia"; const t = `${x.e.title || ""} ${x.e.emoji || ""}`.toLowerCase();
    return x.e.kind === "trip" || /поезд|остров|экскурс|водопад|прогул|поход|🚗|🏝|🛵/.test(t) ? "trip" : /день рожд|днюх|🎂|🍰/.test(t) ? "bday" : /вечерин|тусов|новый год|бар|коктейл|пляж|bbq|барбекю|шашлык|🎉|🍹|🍻/.test(t) ? "party" : /шахмат|чай|кофе|завтрак|настол|♟|☕|🍵/.test(t) ? "meet"
      : /волейбол/.test(t) ? "volley" : /футбол/.test(t) ? "foot" : /бильярд/.test(t) ? "pool" : "pack"; };
  function u2Tabs() { return socOn() ? SOC_TABS : u3On() ? U3_TABS : U2_TABS; }
  const U3_ROOT = ["hub", "plans", "online", "crew", "ratings", "map", "wld", "rank", "shop"];
  const u3Tab = (v) => (socOn() && v === "profile" ? -1 : socOn() && ["rank", "ratings", "people", "month", "sportrate"].includes(v) ? 3 : v === "shop" ? 4 : v === "map" ? 1 : v === "wld" ? 2 : socOn() && ["requests", "plans", "home", "player", "sport", "sportorg", "sportlist", "cevent", "events", "deck", "tree", "fm", "crew"].includes(v) ? 0 : ["hub", "inbox"].includes(v) ? 0 : ["plans", "home", "player", "sport", "sportorg", "sportlist", "sportrate", "cevent", "events", "deck"].includes(v) ? 1 : v === "online" ? 2
    : ["crew", "ratings", "people", "month"].includes(v) || (v === "profile" && profileId !== me?.id) ? 3 : 4);
  const u3IsRoot = (v) => U3_ROOT.includes(v) || (v === "profile" && profileId === me?.id);
  const u3Move = (view) => { const U = ui2St(), R = document.documentElement, i = u3Tab(view), root = u3IsRoot(view), was = U.u3;
    R.classList.toggle("u3-root", root); U.u3 = { i, root };
    if (!U.u3seg) { clearTimeout(U.u3p); R.classList.add("u3-pop"); U.u3p = setTimeout(() => R.classList.remove("u3-pop"), 1100); }
    R.dataset.mv = !was || U.u3seg ? "" : navBack ? "back" : was.root && root ? (i > was.i ? "r" : i < was.i ? "l" : "") : root ? "back" : "fwd"; };
  const u3Words = (on) => [["goPlayer", "Моя роль", "Карта придёт сюда, когда ведущий раздаст. Здесь же заметки"], ["goHost", "Раздать карты", "Собрать стол, раздать роли и вести игру"],
    ["spOrgBtn", "Для ведущего", ""], ["spPlrBtn", "Сесть за стол", "Войти по коду и получить свои карты"]].forEach(([id, t, d]) => {
    const a = $(id)?.querySelector(".mode-title"), b = $(id)?.querySelector(".mode-text"); if (!a || !b) return;
    if (!a.dataset.o) { a.dataset.o = a.textContent; b.dataset.o = b.textContent; }
    a.textContent = on ? t : a.dataset.o; if (d) b.textContent = on ? d : b.dataset.o; });
  function ui3Set(g) {
    const R = document.documentElement; let v = null; try { v = localStorage.getItem("dachaUi3"); if (!g) localStorage.removeItem("dachaUi3"); else if (v == null) localStorage.setItem("dachaUi3", "1"); } catch {}
    const on = !!g && v !== "0", had = R.classList.contains("ui3"); if (on) u3Warm(); u3Words(on); { const s = $("goList")?.querySelector("span"); if (s) s.textContent = on ? "Все даты" : "Запись"; }
    if (on === had && !!document.getElementById("ui2Tab")?.dataset.u3 === on) return;
    R.classList.toggle("ui3", on); document.getElementById("ui2Tab")?.remove(); try { dxGamesTab(); } catch {}
    if (!on) { ["u3Seg", "u3Me", "u3Turn", "u3Folks", "u3Wins", "u3Cup"].forEach((x) => $(x)?.remove()); delete R.dataset.mv; R.classList.remove("u3-root"); if (S.view === "plans") return go("online"); }
    if (S.view) ui2Nav(S.view); if (S.view === "hub") drawWeek();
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
    const cur = v === "ratings" ? "rat" : crewTab, h = [["list", "Люди", "faces"], ["rat", "Рейтинг", "cup"], ["map", "Карта", "map"]].map(([k, l, i]) => `<button type="button" role="tab" data-s="${k}" aria-selected="${k === cur}">${stk(i)}${l}</button>`).join("");
    if (el.innerHTML !== h) el.innerHTML = h; const host = $(v === "crew" ? "vCrew" : "vRat"); if (host.firstElementChild !== el) host.prepend(el);
  };
  // значки на вкладках: где ждут моего хода; у владельца — новые запросы
  const u3Wait = () => (me ? W.games.filter((g) => gInv(g) || (g.status === "active" && (g.turn === me.id || seaMustPlace(g)))) : []);
  const u3Badges = () => { if (!u3On()) return; const bar = document.getElementById("ui2Tab"); if (!bar) return;
    [["2", u3Wait().length], ["4", canGrant && !socOn() ? REQN : 0]].forEach(([t, n]) => { const b = bar.querySelector(`[data-t="${t}"]`); let em = b.querySelector("em"); if (!em) { em = document.createElement("em"); b.append(em); } em.hidden = !n; em.textContent = n > 9 ? "9+" : n; });
    u3Turn(); };
  const u3Turn = () => { let el = $("u3Turn"); if (!u3On()) { el?.remove(); return; }
    if (!el) { el = document.createElement("div"); el.id = "u3Turn"; $("hubActs").after(el); el.onclick = (e) => { const b = e.target.closest("[data-g]"); if (b) { haptic("tap"); go("game", b.dataset.g); } else if (e.target.closest("button")) { haptic("tap"); go("online"); } }; }
    const L = u3Wait(); el.hidden = !L.length; if (!L.length) { el.innerHTML = ""; return; }
    const g = L[0], inv = gInv(g), one = L.length === 1;
    el.innerHTML = `<button class="u3-turn" type="button"${one ? ` data-g="${g.id}"` : ""}>${stk(U3_GC[g.kind === "sea2" ? "sea" : g.kind] ? (g.kind === "sea2" ? "sea" : g.kind) : "pad")}<span><b>${one ? (inv ? "Тебя зовут сыграть" : "Твой ход") : `Тебя ждут в ${L.length} играх`}</b><small>${one ? `${esc(GAMES_W[g.kind]?.name || "Игра")}, ${esc(personOf(gOpp(g)).nick)}` : "Открой и сделай ход"}</small></span>${u3Svg(U3_GO)}</button>`; };
  // кто идёт, словами: «Катя, Рома и ещё 9 идут»
  const u3Who = (list, n, trip) => { if (!n) return trip ? "Пока никто не едет" : "Пока никто не записался"; const v = trip ? ["едет", "едут"] : ["идёт", "идут"], mine = list.some((x) => x.user_id === me.id), nm = list.filter((x) => x.user_id !== me.id).map((x) => esc((x.profiles || personOf(x.user_id)).nick || "Дачник"));
    const w = (mine ? ["Ты"] : []).concat(nm).slice(0, n === 3 ? 3 : 2).map((x) => `<b>${x}</b>`), rest = n - w.length;
    return mine && n === 1 ? `<b>Ты ${trip ? "едешь" : "идёшь"}</b>, зови остальных` : rest > 0 ? `${w.join(", ")} и ещё ${rest} ${v[1]}` : `${w.length > 2 ? `${w[0]}, ${w[1]} и ${w[2]}` : w.join(" и ")} ${v[w.length > 1 ? 1 : 0]}`; };
  // одна и та же понятная кнопка везде: «Я буду», а после записи — «Ты идёшь», оплата и две мелочи под ними
  const u3Acts = (kind, e, o) => { const com = kind === "community", mine = o.mine ?? isMine(e), host = !com && mine && myRoleOn(e) === "host", call = o.off ? "" : callBtn(kind, e.id, o.day || e.day, ""), n = com ? 0 : myPlus(e);
    if (mine) return `<div class="u3-act"><div class="u3-in"><b>${u3Svg('<path d="m4.500 12.500 5 5 10-11"/>')}${host ? "Ты ведёшь" : o.trip ? "Ты едешь" : "Ты идёшь"}</b><button type="button" ${o.leave}>Не смогу</button></div>${!com && !host && payBtn(kind, e) ? `<div class="wk-pay">${payBtn(kind, e)}</div>` : ""}<div class="u3-a2">${com || host ? "" : `<button type="button" class="${n ? "on" : ""}" data-plus="${kind}:${e.id}">${n ? `+${n} с тобой` : "Приду не один"}</button>`}${call}</div></div>`;
    return `<div class="u3-act"><button class="u3-yes" type="button" ${o.join} data-role="player"${o.off ? " disabled" : ""}>${o.trip ? "Я еду" : "Я буду"}</button><div class="u3-a2">${o.lead && !o.off ? `<button type="button" ${o.join} data-role="host">Я веду</button>` : ""}${call}</div></div>`; };
  const u3Cap = (s) => s[0].toUpperCase() + s.slice(1);
  const u3Banner = (kind, e, t, sub, time, small) => `<div class="u3-pb"><span class="u3-pt"><b class="${t.length > 26 ? "xl" : t.length > 13 ? "l" : ""}">${t}</b>${sub ? `<small>${sub}</small>` : ""}</span><span class="u3-pw"><b>${time}</b>${small ? `<small>${small}</small>` : ""}</span>${stk(u3St({ kind, e }))}</div>`;
  const u3Hosts = (e) => (e.hosts || []).map((h) => esc((h.profiles || personOf(h.user_id)).nick || "")).filter(Boolean).join(" и ");
  // карточка даты на страницах игр и в записи
  const u3Card = (kind, e, o) => { const l = e.signups || [], h = u3Hosts(e);
    return `<article class="u3-post u3-pg${o.off ? " off" : ""}" ${kind === "mafia" ? "data-ev" : "data-spev"}="${e.id}" style="--gc:${U3_KC[kind]}">${u3Banner(kind, e, o.off ? "Игра отменена" : u3Cap(dayLabel(e.day)), h ? `Ведёт ${h}` : "", hm(e.start_time), kind === "mafia" && e.gather_time ? `сбор в ${hm(e.gather_time)}` : "")}
      <div class="u3-pc"><div class="u3-pi">${placeChip(e)}<span>${+e.price ? `${e.price} ฿` : "бесплатно"}</span></div>${e.note ? `<p class="u3-note">${esc(e.note)}</p>` : ""}${o.who ? `<button class="u3-po" type="button" data-evgo="${kind}|${e.id}">${l.length ? `<span class="wk-faces">${faceList(l, 4)}</span>` : ""}<span>${u3Who(l, heads(l))}</span>${u3Svg(U3_GO)}</button>` : ""}${o.closed ? "" : u3Acts(kind, e, o)}</div>${o.inner || ""}</article>`; };
  // список записавшихся: дачнику — лица, ведущему — строки с одной кнопкой «Получил», остальное под «⋯»
  const u3Face = (p, sub = "", x = "") => `<div class="u3-fc"><button type="button" data-u3p="${p.id}">${avaP(p)}<b>${esc(p.nick)}</b>${sub ? `<small>${sub}</small>` : ""}</button>${x}</div>`;
  const u3Row1 = (pp, isMeRow, o) => { if (!o.host) return u3Face(pp, o.plus ? `+${o.plus}` : "");
    const s = o.debt ? ["debt", `в долг ${o.price} ฿`] : !o.price ? ["", ""] : o.st === "paid" ? ["ok", "Оплачено"] : o.st === "claim" ? ["wait", o.m === "qr" ? "Перевод, проверь" : "Отдаст наличными"] : ["", "Не оплачено"];
    return `<div class="u3-pr"><button class="u3-prn" type="button" data-u3p="${pp.id}">${avaP(pp)}<span><b>${esc(pp.nick)}${isMeRow ? " (ты)" : ""}${plusTag(o)}</b>${s[1] ? `<small class="${s[0]}">${s[1]}</small>` : ""}</span></button>${o.price && o.st !== "paid" ? `<button class="u3-got" type="button" ${o.got}>Получил</button>` : ""}<button class="u3-dots" type="button" data-u3dots aria-label="Ещё: ${esc(pp.nick)}" aria-expanded="false"><i></i><i></i><i></i></button>
      <div class="u3-prm">${o.price && o.st !== "paid" && canGrant ? `<button type="button" ${o.debt ? o.undebt : o.debtA}>${o.debt ? "Снять долг" : "Записать в долг"}</button>` : ""}<button class="red" type="button" ${o.rm}>Убрать из записи</button></div></div>`; };
  document.addEventListener("click", (e) => { const d = e.target.closest?.("[data-u3dots]"); if (d) { haptic("tap"); const r = d.closest(".u3-pr"), on = r.classList.toggle("open"); return d.setAttribute("aria-expanded", on); } const p = e.target.closest?.("[data-u3p]"); if (p) { haptic("tap"); go("profile", p.dataset.u3p); } });
  const u3List = (e, host, rows, paidN, add) => { const n = (e.signups || []).length, h = heads(e.signups || []), all = n * (+e.price || 0);
    return `<section class="u3-who"><h2 class="hs-h">${h ? `Кто идёт<em>${h}</em>` : "Пока никто не записался"}</h2>${host && all ? `<div class="u3-sum"><span>Оплатили <b>${paidN} из ${n}</b></span><span>Ждём <b>${money((n - paidN) * e.price)}</b></span><i><em style="width:${Math.round(paidN / n * 100)}%"></em></i></div>` : ""}<div class="${host ? "u3-pl" : "u3-fg"}">${rows}</div>${add || ""}</section>`; };
  const u3Org = (who) => `<div class="u3-org"><button type="button" data-orged>Изменить ивент</button><button class="red" type="button" data-orgdel>Удалить</button></div>`;
  const u3Post = (x) => { const com = x.kind === "community", e = x.e, M = com ? null : meta(x.kind), g = com ? ceGoing(e, x.day) : e.signups || [], n = com ? g.length : heads(g), trip = com && isTrip(e), t = com ? esc(e.title) : M.name;
    const mine = com ? ceMine(e, x.day) : isMine(e), done = !com && x.kind !== "mafia" && e.status === "done", by = com ? personOf(e.created_by).nick : (e.hosts || []).map((h) => h.profiles?.nick).filter(Boolean).slice(0, 2).join(" и ");
    const act = done ? `<span class="tag dn">Сыграно</span>` : u3Acts(x.kind, e, { join: "data-wjoin", leave: "data-wleave", lead: com ? false : x.kind === "mafia" ? canHost() : isSportHost(x.kind), day: x.day, mine, trip });
    const pr = +e.price ? `${e.price} ฿` : "бесплатно";
    return `<article class="u3-post" data-kind="${x.kind}" data-id="${e.id}"${com ? ` data-day="${x.day}"` : ""} style="--gc:${com ? CE_COLOR : U3_KC[x.kind] || M.color}">
      <button class="u3-pb" type="button" data-wopen><span class="u3-pt"><b class="${t.length > 26 ? "xl" : t.length > 13 ? "l" : ""}">${t}</b>${by ? `<small>${com ? "Собирает" : "Ведёт"} ${esc(by)}</small>` : ""}</span><span class="u3-pw"><b>${x.time}</b><small data-wkat>${wkAt(x)}</small></span>${stk(u3St(x))}</button>
      <div class="u3-pc"><button class="u3-po" type="button" data-wopen>${n ? `<span class="wk-faces">${faceList(g, 4)}</span>` : ""}<span>${u3Who(g, n, trip)}</span></button>
        <div class="u3-pi">${placeChip(e)}<span>${pr}</span></div>${act}</div></article>`; };
  const U3_KC = { mafia: "#E3263A", volley: "#FF7A1A", foot: "#12A150", pool: "#1477D4", bunker: "#0B1B4D" };
  const u3Row = (x) => { const com = x.kind === "community", e = x.e, { d, w, m } = dayParts(x.day), t = bkkToday(), g = com ? ceGoing(e, x.day) : e.signups || [], n = com ? g.length : heads(g), mine = com ? ceMine(e, x.day) : isMine(e), lead = !com && mine && myRoleOn(e) === "host", pl = placeName(e);
    const when = x.day === t ? "Сегодня" : x.day === addDays(t, 1) ? "Завтра" : `${DOW[w][0].toUpperCase()}${DOW[w].slice(1)}, ${d} ${MON[m - 1]}`;
    return `<div class="u3-ev" data-kind="${x.kind}" data-id="${e.id}" data-day="${x.day}" style="--gc:${com ? CE_COLOR : U3_KC[x.kind]}"><button class="sr-m" type="button" data-wopen><span class="u3-ei"${socOn() ? ` style="${ehBg(evLook(x))}"` : ""}>${stk(socOn() ? ehS(evLook(x)) : u3St(x))}</span><span class="u3-et"><em>${when}, ${x.time}</em><b>${com ? esc(e.title) : meta(x.kind).name}</b>${pl ? `<small>${esc(pl)}</small>` : ""}${n ? `<span class="sr-w"><span class="wk-faces">${faceList(g, 3)}</span>${n} ${plural(n, "идёт", "идут", "идут")}</span>` : ""}</span></button>
      ${mine ? `<button class="sr-in" type="button" data-wleave aria-label="${lead ? "Ты ведёшь" : "Ты идёшь"}. Нажми, если не сможешь">${lead ? "Ведёшь" : "Идёшь"}</button>` : `<button class="sr-go" type="button" data-wjoin data-role="player">Я буду</button>`}</div>`; };
  // лента главной: лица дачников и чем кончились последние игры
  function u3Put(el, h) { const k = h.replace(/(data-wkat>)[^<]*/g, "$1"); if (el.u3h === k && el.childElementCount) return; el.innerHTML = h; el.u3h = k; }
  const u3Box = (id, after) => { let el = $(id); if (!el) { el = document.createElement("section"); el.id = id; $(after).after(el); } return el; };
  const u3Cup = () => { let b = $("u3Cup"); if (!u3On() || !me) return b?.remove(); if (b) return; b = document.createElement("button"); b.id = "u3Cup"; b.type = "button"; b.setAttribute("aria-label", "Рейтинг"); b.innerHTML = stk("cup"); b.onclick = () => { haptic("tap"); go("ratings"); }; $("goInbox").before(b); };
  const u3Hub = () => { u3Cup(); if (!u3On()) return; const t = bkkToday(), play = new Map();
    { const el = u3Box("u3Folks", $("u3Turn") ? "u3Turn" : "hubActs"); el.hidden = !me || people.length < 2; if (!el.hidden) {
      weekItems(t).forEach((x) => (x.kind === "community" ? ceGoing(x.e, x.day) : (x.e.signups || []).concat(x.e.hosts || [])).forEach((g) => { if (!play.has(g.user_id)) play.set(g.user_id, u3St(x)); }));
      const bd = (q) => { const b = bdays.get(q.id); return b ? bdayIn(b) : 99; }, rk = (q) => (bd(q) === 0 ? 0 : play.has(q.id) ? 1 : bd(q) <= 3 ? 2 : 3);
      const L = people.filter((q) => q.id !== me.id && !lockedIds.has(q.id)).sort((a, b) => rk(a) - rk(b) || !!b.tg_photo - !!a.tg_photo || (+b.games || 0) - (+a.games || 0)), S0 = L.slice(0, 14);
      const h = `<h2 class="hs-h">Дачники</h2><div class="u3-fl">${S0.map((q) => { const s = bd(q) <= 3 ? "bday" : play.get(q.id); return `<button class="u3-f${s ? " on" : ""}" type="button" data-p="${q.id}"${s ? ` aria-label="${esc(q.nick)}${s === "bday" ? ", скоро день рождения" : ", играет сегодня"}"` : ""}><span>${avaP(q)}</span>${s ? stk(s) : ""}<small>${esc(q.nick)}</small></button>`; }).join("")}${L.length > S0.length ? `<button class="u3-f all" type="button" data-p=""><span>+${L.length - S0.length}</span><small>Все</small></button>` : ""}</div>`;
      if (el.dataset.h !== h) { const sc = el.querySelector(".u3-fl")?.scrollLeft || 0; el.innerHTML = h; el.dataset.h = h; el.querySelector(".u3-fl").scrollLeft = sc; }
      el.onclick = (e) => { const b = e.target.closest("[data-p]"); if (!b) return; haptic("tap"); if (b.dataset.p) go("profile", b.dataset.p); else { crewTab = "list"; go("crew"); } }; } }
    { const el = u3Box("u3Wins", "hubSoon"), from = addDays(t, -10), L = me ? sp.events.filter((e) => e.day >= from && e.day <= t).map((e) => ({ e, w: e.results.filter((r) => (+r.wins || 0) > (+r.losses || 0) || r.result === "win").sort((a, b) => (b.wins - b.losses) - (a.wins - a.losses)) })).filter((x) => x.w.length).sort((a, b) => b.e.day.localeCompare(a.e.day)).slice(0, 2) : [];
      el.hidden = !L.length; const h = L.length ? `<h2 class="hs-h">Как сыграли</h2>${L.map(({ e, w }) => `<button class="u3-w" type="button" data-k="${e.sport}">${stk("cup")}<span><small>${meta(e.sport).name}, ${dayLabel(e.day)}</small><b>В плюсе: ${w.slice(0, 4).map((r) => esc(personOf(r.user_id).nick)).join(", ")}${w.length > 4 ? ` и ещё ${w.length - 4}` : ""}</b></span></button>`).join("")}` : "";
      if (el.dataset.h !== h) { el.innerHTML = h; el.dataset.h = h; } el.onclick = (e) => { const b = e.target.closest("[data-k]"); if (b) { haptic("tap"); go("sport", b.dataset.k); } }; } };
  // записался: из кнопки вылетают ромбы
  let u3At = null; document.addEventListener("pointerdown", (e) => { const b = e.target.closest?.("[data-wjoin]"); if (b) { const q = b.getBoundingClientRect(); u3At = [q.left + q.width / 2, q.top + q.height / 2]; } }, { passive: true });
  const u3Burst = () => { if (!u3On() || !u3At || matchMedia("(prefers-reduced-motion: reduce)").matches) return; const [x, y] = u3At; u3At = null;
    for (let i = 0; i < 18; i++) { const s = document.createElement("i"), a = Math.random() * 6.283, r = 60 + Math.random() * 90; s.className = "u3-bit"; s.style.cssText = `left:${x}px;top:${y}px;background:${["#FFC533", "#0A3BFF", "#7FA4FF"][i % 3]}`; document.body.append(s);
      s.animate([{ transform: "rotate(45deg) scale(.3)", opacity: 1 }, { transform: `translate(${Math.cos(a) * r}px,${Math.sin(a) * r - 40}px) rotate(${135 + Math.random() * 180}deg) scale(1.1)`, opacity: 1, offset: .55 }, { transform: `translate(${Math.cos(a) * r * 1.15}px,${Math.sin(a) * r + 50}px) rotate(${300 + Math.random() * 90}deg) scale(.5)`, opacity: 0 }], { duration: 850 + Math.random() * 250, easing: "cubic-bezier(.15,.7,.4,1)" }).onfinish = () => s.remove(); } };
  // «Ивенты»: наверху игры, под ними всё расписание одним списком
  const u3Sched = (list) => `<div class="sr-l">${list.map(u3Row).join("")}</div>`;
  let u3More = false, u3Day = null;
  const u3Plans = () => {
    const box = $("vPlans"); if (!box || S.view !== "plans") return;
    const kinds = [["mafia", "Мафия"], ["volley", "Волейбол"], ["foot", "Футбол"], ["pool", "Бильярд"], ["bunker", "Бункерные"]];
    const head = `<section class="u3-kp"><h2>Выбери игру</h2><div class="u3-kinds">${kinds.map(([k, l]) => `<button type="button" data-u3k="${k}" style="--gc:${U3_KC[k]}"><i>${stk(k)}</i>${l}</button>`).join("")}</div></section>`;
    let body;
    if (!me) body = loginPrompt();
    else if (!ev.loaded || !sp.loaded) body = hubFail ? `<div class="u3-none"><b>Расписание не загрузилось</b><p>Проверь интернет и попробуй ещё раз</p><button class="u3-all" type="button" data-u3again>Обновить</button></div>` : `<div class="wk-load" aria-label="Загружаю"></div>`;
    else {
      const today = weekAll(0, 0), week = weekAll(1, 6), far = weekAll(7, 30), cut = u3More ? far : far.slice(0, 5);
      const sec = (h, l) => (l.length ? `<section><h2 class="hs-h">${h}</h2>${u3Sched(l)}</section>` : "");
      const t0 = bkkToday(), days = Array.from({ length: 14 }, (_, i) => addDays(t0, i)).map((d) => ({ d, l: weekItems(d) })); if (u3Day && !days.some((x) => x.d === u3Day && x.l.length)) u3Day = null;
      const strip = `<div class="u3-days" role="group" aria-label="Дни">${days.map(({ d, l }) => { const q = dayParts(d); return `<button type="button" data-u3d="${d}" aria-pressed="${d === u3Day}"${l.length ? "" : " disabled"} aria-label="${dayLabel(d)}"><small>${d === t0 ? "сег." : DOW[q.w]}</small><b>${q.d}</b>${l.length ? stk(u3St(l[0])) : ""}</button>`; }).join("")}</div>`;
      if (u3Day) body = strip + `<section><h2 class="hs-h">${(() => { const s = dayLabel(u3Day); return s[0].toUpperCase() + s.slice(1); })()}</h2><div class="sr-l" style="gap:20px">${weekItems(u3Day).map((x) => u3Post({ ...x, day: u3Day })).join("")}</div><button class="u3-all" type="button" data-u3d="${u3Day}">Показать все дни</button></section>`;
      else body = (today.length + week.length + far.length ? strip : "") + (today.length + week.length + far.length ? sec("Сегодня", today) + sec("На этой неделе", week) + (far.length ? `<section><h2 class="hs-h">Дальше</h2>${u3Sched(cut)}${far.length > cut.length ? `<button class="u3-all" type="button" data-u3more>Показать ещё ${far.length - cut.length}</button>` : ""}</section>` : "")
        : `<div class="u3-none">${stk("pack")}<b>Новых дат пока нет</b><p>Ведущие скоро добавят. А можно собрать людей на свою встречу</p><button class="u3-all blue" type="button" data-u3make>Создать ивент</button></div>`);
    }
    const h = head + body; if (box.dataset.h !== h) { const sc = box.querySelector(".u3-days")?.scrollLeft || 0; box.innerHTML = h; box.dataset.h = h; const el = box.querySelector(".u3-days"); if (el) el.scrollLeft = sc; box.querySelectorAll(".u3s").forEach((q, i) => q.style.setProperty("--n", i)); }
  };
  const u3Load = () => Promise.all([ev.loaded ? null : loadEvents(), sp.loaded ? null : loadSports(), people.length ? null : loadPeople()]).then(() => { hubFail = false; }, () => { hubFail = true; }).then(u3Refresh);
  const renderPlans = () => { if (!u3On()) return go("online"); u3Plans(); if (!me || !sb) return; u3Load(); loadCevents().then(u3Refresh).catch(() => {}); subscribeCevents(); };
  function u3Refresh() { if (!u3On()) return; if (S.view === "hub") try { u3Hub(); } catch {} if (socOn()) try { sqHome(); if (S.view === "map") { socMapDraw(); socMapUi(); } } catch {} if (S.view === "plans") socOn() ? evWallDraw() : u3Plans(); if (S.view === "profile" && profileId === me?.id && $("u3Me")) u3Me(me.id); }
  $("vPlans").onclick = (e) => {
    const k = e.target.closest("[data-u3k]")?.dataset.u3k; if (k) { haptic("tap"); return k === "mafia" ? go("home") : go("sport", k); }
    const dd = e.target.closest("[data-u3d]"); if (dd) { haptic("tap"); u3Day = u3Day === dd.dataset.u3d ? null : dd.dataset.u3d; return u3Plans(); }
    if (e.target.closest("[data-u3more]")) { haptic("tap"); u3More = true; return u3Plans(); }
    if (e.target.closest("[data-u3make]")) { haptic("tap"); return openMake(); }
    if (e.target.closest("[data-u3again]")) { haptic("tap"); return u3Load(); }
    evCardClick(e);
  };
  // «Игры»: плитки, по нажатию — что за игра и с кем играть
  const U3_G = { nardy: "Вдвоём или с ботом", sea: "Вдвоём или 2 на 2", chess: "Вдвоём или с ботом", checkers: "Вдвоём или с ботом", durak: "От 2 до 8 игроков", poker: "От 2 до 8 игроков", magnat: "От 2 до 6 игроков" };
  const U3_GC = { nardy: "#7A3FF2", sea: "#1590F5", chess: "#0A3BFF", checkers: "#FF4152", durak: "#FFC533", poker: "#0FA958", magnat: "#FF7A1A" };
  const U3_GT = { nardy: "Длинные нарды. Кидай кубики и первым заведи все шашки в дом.", sea: "Расставь флот и потопи чужой. Попал, значит стреляешь ещё раз.", chess: "Обычные шахматы: поставь мат королю.", checkers: "Русские шашки: сруби все шашки соперника.", durak: "Подкидной дурак. Избавься от карт раньше остальных.", poker: "Покер на фишки: собери лучшую комбинацию или заставь всех сбросить.", magnat: "Покупай участки Пхукета, строй домики и заключай сделки." };
  const u3Games = () => { const box = $("hubOnline"); if (!u3On() || !box) return;
    box.insertAdjacentHTML("beforeend", `<div class="u3-games">${Object.keys(U3_G).map((k) => `<button class="u3-g${k === "durak" ? " dk" : ""}" type="button" data-u3g="${k}" style="--gc:${U3_GC[k]}">${stk(k)}<b>${GAMES_W[k].name}</b><small>${U3_G[k]}</small></button>`).join("")}</div><button class="u3-all" type="button" data-u3rate style="margin-top:20px">Кто лучше всех играет</button>`); };
  $("hubOnline").addEventListener("click", (e) => { const b = e.target.closest("[data-u3g]"); if (b) { haptic("tap"); return me ? u3GameOpen(b.dataset.u3g) : go("auth"); } if (e.target.closest("[data-u3rate]")) { haptic("tap"); ui2St().rk = "online"; go("ratings"); } });
  const u3GameOpen = (k) => { const src = document.querySelector(`#hubOnline .w-gtile.g-${k} .w-gacts`); if (!src) return;
    const v = document.createElement("div"); v.className = "veil u2-lv-veil"; const B = [...src.querySelectorAll("button")];
    v.innerHTML = `<div class="u2-lv u3-gs" role="dialog" aria-modal="true" aria-label="${GAMES_W[k].name}">${stk(k)}<h2>${GAMES_W[k].name}</h2><p>${U3_GT[k]}</p>
      <div>${B.map((b, i) => `<button class="u3-all${i ? "" : " blue"}" type="button" data-i="${i}">${esc(b.textContent.trim())}</button>`).join("")}<button class="u2-btn ghost" type="button" data-close style="margin-top:10px">Закрыть</button></div></div>`;
    v.addEventListener("click", (e) => { if (e.target === v || e.target.closest("[data-close]")) return v.remove(); const b = e.target.closest("[data-i]"); if (b) { v.remove(); B[+b.dataset.i].click(); } });
    document.body.append(v); };
  // «Я»: мои планы, инструменты ведущего и остальное — подписанными строками
  const u3T = (a, s, t, d, n = 0, cls = "") => `<button class="u3-t ${cls}" type="button" data-u3="${a}">${stk(s)}<b>${t}</b><small>${d}</small>${n ? `<i class="mk-n">${n > 9 ? "9+" : n}</i>` : ""}</button>`;
  const u3Me = (id) => { try { sqPage(id); } catch {}
    let el = $("u3Me"); if (!u3On() || socOn() || !me || id !== me.id) { el?.remove(); return; }
    if (!el) { el = document.createElement("div"); el.id = "u3Me"; el.onclick = (e) => { const b = e.target.closest("[data-u3]"); if (!b) return evCardClick(e); haptic("tap"); const [a, x] = b.dataset.u3.split(":");
        if (a === "go") return go(x); if (a === "org") return x === "bunker" ? go("shron", "host") : go("sportorg", x); if (a === "pass") return dxPassOpen(me.id); if (a === "soc") return socToggle(); if (a === "make") return openMake(); if (a === "lab") return openLab(); if (a === "lvl") return ui2LvlInfo(); }; }
    const card = document.querySelector("#vProfile .prof-card"); { const an = (socOn() && $("sqPage")) || card; if (an.nextElementSibling !== el) an.after(el); }
    const plans = ev.loaded && sp.loaded ? weekAll(0, 30).filter((x) => (x.kind === "community" ? ceMine(x.e, x.day) : isMine(x.e))) : null;
    const sport = Object.keys(SPORTS).filter((k) => isSportHost(k)), maf = canHost();
    const host = !isAnyHost() ? "" : `<section><h2 class="hs-h">Ведущему</h2><div class="u3-ts${maf ? "" : " one"}">
      ${maf ? u3T("go:host", "cards", "Раздать карты", "Собрать стол и вести мафию", 0, "main") + u3T("go:events", "list", "Запись и оплата", "Кто идёт и кто заплатил") : ""}${u3T("make", "horn", "Создать игру", "Дата и анонс в боте")}
      ${canGrant ? u3T("go:requests", "mail", "Запросы", REQN ? `Ждут ответа: ${REQN}` : "Новых нет", REQN) + u3T("lab", "flask", "Тест игр", "Боты и вход новичка") + u3T("soc", "home", socOn() ? "Прежняя Дача" : "Новая Дача", socOn() ? "Посмотреть, как у всех" : "Лента и режимы, видишь только ты") : ""}</div>
      ${sport.length ? `<div class="u3-sp"><small>Итоги дня и расписание</small><div>${sport.map((k) => `<button type="button" data-u3="org:${k}">${stk(k)}${meta(k).name}</button>`).join("")}</div></div>` : ""}</section>`;
    const more = `<section><h2 class="hs-h">Ещё</h2><div class="u3-ts one">${socOn() ? "" : u3T("lvl", "star", "Мой уровень", "Как он растёт")}${u3T("pass", "pass", "Паспорт дачника", "Игры, победы, дачи")}${u3T("go:fm", "vinyl", "DACHA FM", "Музыка и подкасты дачников")}</div></section>`;
    const h = `<section><h2 class="hs-h">Мои планы</h2>${plans == null ? `<div class="wk-load" aria-label="Загружаю"></div>` : plans.length ? u3Sched(plans.slice(0, 4)) : `<div class="u3-none">${stk("ticket")}<b>Планов пока нет</b><p>Выбери игру или встречу и нажми «Я буду»</p><button class="u3-all blue" type="button" data-u3="go:plans">Выбрать ивент</button></div>`}</section>${host}${more}`;
    if (el.dataset.h !== h) { el.innerHTML = h; el.dataset.h = h; }
    if (plans == null && !el.dataset.l) { el.dataset.l = "1"; u3Load(); }
  };

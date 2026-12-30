import io
s=io.open("ui3v1.js",encoding="utf-8").read()
def r(a,b,n=1):
    global s; c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
def cut(a,b,new):
    global s; i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
cut("  const U3_CAL =","  function u2Tabs()",'''  const U3_GO = '<path d="m9 5 7 7-7 7"/>';
  const stk = (k) => `<img class="u3s" src="ui3/${k}.webp?v=1" alt="" draggable="false" decoding="sync">`;
  let u3Pre = null;   // наклейки грузятся заранее, чтобы вкладки открывались сразу с ними
  const u3Warm = () => { u3Pre = u3Pre || "home ticket pad faces mafia volley foot pool bunker meet trip party bday pack five nardy sea chess checkers durak poker magnat cup map pass horn vinyl cards list mail flask star".split(" ").map((k) => { const i = new Image(); i.src = `ui3/${k}.webp?v=1`; i.decode?.().catch(() => {}); return i; }); };
  const U3_TABS = [["hub", "Дом", "home"], ["plans", "Ивенты", "ticket"], ["online", "Игры", "pad"], ["crew", "Дачники", "faces"], ["profile", "Я", ""]];
  // наклейка ивента: у игр своя, у встреч дачников — по смыслу названия
  const u3St = (x) => { if (x.kind !== "community") return SPORTS[x.kind] ? x.kind : "mafia"; const t = `${x.e.title || ""} ${x.e.emoji || ""}`.toLowerCase();
    return x.e.kind === "trip" || /поезд|остров|экскурс|водопад|прогул|поход|🚗|🏝|🛵/.test(t) ? "trip" : /день рожд|днюх|🎂|🍰/.test(t) ? "bday" : /вечерин|тусов|новый год|бар|коктейл|пляж|bbq|барбекю|шашлык|🎉|🍹|🍻/.test(t) ? "party" : /шахмат|чай|кофе|завтрак|настол|♟|☕|🍵/.test(t) ? "meet"
      : /волейбол/.test(t) ? "volley" : /футбол/.test(t) ? "foot" : /бильярд/.test(t) ? "pool" : "pack"; };
''')
r('["u3Seg", "u3Me", "u3Turn"]','["u3Seg", "u3Me", "u3Turn", "u3Folks", "u3Wins", "u3Cup"]')
r('''    if (S.view) ui2Nav(S.view);
  }''','''    if (S.view) ui2Nav(S.view); if (S.view === "hub") drawWeek();
  }''')
r('''    R.classList.toggle("u3-root", root); U.u3 = { i, root };''','''    R.classList.toggle("u3-root", root); U.u3 = { i, root };
    if (!U.u3seg) { clearTimeout(U.u3p); R.classList.add("u3-pop"); U.u3p = setTimeout(() => R.classList.remove("u3-pop"), 1100); }''')
r('[["list", "Люди"], ["rat", "Рейтинг"], ["map", "Карта"]].map(([k, l]) =>','[["list", "Люди", "faces"], ["rat", "Рейтинг", "cup"], ["map", "Карта", "map"]].map(([k, l, i]) =>'); r('aria-selected="${k === cur}">${l}</button>','aria-selected="${k === cur}">${stk(i)}${l}</button>')
r('${u2Emb(g.kind === "sea2" ? "sea" : g.kind)}<span>','${stk(U3_GC[g.kind === "sea2" ? "sea" : g.kind] ? (g.kind === "sea2" ? "sea" : g.kind) : "pad")}<span>')
# посты и строки
r('''  // «Ивенты»: наверху игры''','''  // кто идёт, словами: «Катя, Рома и ещё 9 идут»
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
  // «Ивенты»: наверху игры''')
r('<div class="sr-l">${list.map(soonRow).join("")}</div>`;\n  let u3More = false;','<div class="sr-l">${list.map(u3Row).join("")}</div>`;\n  let u3More = false, u3Day = null;')
r('const kinds = [["mafia", "Мафия", "#D8232F"], ["volley", "Волейбол", "#F27A1A"], ["foot", "Футбол", "#14903F"], ["pool", "Бильярд", "#1C6FA6"], ["bunker", "Бункерные", "#5F6472"]];','const kinds = [["mafia", "Мафия"], ["volley", "Волейбол"], ["foot", "Футбол"], ["pool", "Бильярд"], ["bunker", "Бункерные"]];')
r('kinds.map(([k, l, c]) => `<button type="button" data-u3k="${k}" style="--gc:${c}"><i>${prIc(k)}</i>${l}</button>`)','kinds.map(([k, l]) => `<button type="button" data-u3k="${k}">${stk(k)}${l}</button>`)')
r('''      body = today.length + week.length''','''      const t0 = bkkToday(), days = Array.from({ length: 14 }, (_, i) => addDays(t0, i)).map((d) => ({ d, l: weekItems(d) })); if (u3Day && !days.some((x) => x.d === u3Day && x.l.length)) u3Day = null;
      const strip = `<div class="u3-days" role="group" aria-label="Дни">${days.map(({ d, l }) => { const q = dayParts(d); return `<button type="button" data-u3d="${d}" aria-pressed="${d === u3Day}"${l.length ? "" : " disabled"} aria-label="${dayLabel(d)}"><small>${d === t0 ? "сег." : DOW[q.w]}</small><b>${q.d}</b>${l.length ? stk(u3St(l[0])) : ""}</button>`; }).join("")}</div>`;
      if (u3Day) body = strip + `<section><h2 class="hs-h">${(() => { const s = dayLabel(u3Day); return s[0].toUpperCase() + s.slice(1); })()}</h2><div class="sr-l" style="gap:20px">${weekItems(u3Day).map((x) => u3Post({ ...x, day: u3Day })).join("")}</div><button class="u3-all" type="button" data-u3d="${u3Day}">Показать все дни</button></section>`;
      else body = (today.length + week.length + far.length ? strip : "") + (today.length + week.length''')
r('''data-u3more>Показать ещё ${far.length - cut.length}</button>` : ""}</section>` : "")
        : `<div class="u3-none"><b>Новых дат''','''data-u3more>Показать ещё ${far.length - cut.length}</button>` : ""}</section>` : "")
        : `<div class="u3-none">${stk("pack")}<b>Новых дат'''); r('data-u3make>Создать ивент</button></div>`;','data-u3make>Создать ивент</button></div>`);')
r('if (box.dataset.h !== h) { box.innerHTML = h; box.dataset.h = h; }\n  };\n  const u3Load','if (box.dataset.h !== h) { const sc = box.querySelector(".u3-days")?.scrollLeft || 0; box.innerHTML = h; box.dataset.h = h; const el = box.querySelector(".u3-days"); if (el) el.scrollLeft = sc; box.querySelectorAll(".u3s").forEach((q, i) => q.style.setProperty("--n", i)); }\n  };\n  const u3Load')
r('    if (e.target.closest("[data-u3more]"))','    const dd = e.target.closest("[data-u3d]"); if (dd) { haptic("tap"); u3Day = u3Day === dd.dataset.u3d ? null : dd.dataset.u3d; return u3Plans(); }\n    if (e.target.closest("[data-u3more]"))')
r('function u3Refresh() { if (!u3On()) return;','function u3Refresh() { if (!u3On()) return; if (S.view === "hub") try { u3Hub(); } catch {}')
# игры
r('  const U3_GT = {','  const U3_GC = { nardy: "#7A3FF2", sea: "#1590F5", chess: "#0A3BFF", checkers: "#FF4152", durak: "#FFC533", poker: "#0FA958", magnat: "#FF7A1A" };\n  const U3_GT = {')
r('<button class="u3-g" type="button" data-u3g="${k}" style="background-image:url(tiles/${k}.svg?v=${k === "nardy" ? 1 : 3})">','<button class="u3-g${k === "durak" ? " dk" : ""}" type="button" data-u3g="${k}" style="--gc:${U3_GC[k]}">${stk(k)}')
r('<div class="u3-gs-art" style="background-image:url(tiles/${k}.svg?v=${k === "nardy" ? 1 : 3})"></div>','${stk(k)}')
# я
r('''  const u3Me = (id) => {''','''  const u3T = (a, s, t, d, n = 0, cls = "") => `<button class="u3-t ${cls}" type="button" data-u3="${a}">${stk(s)}<b>${t}</b><small>${d}</small>${n ? `<i class="mk-n">${n > 9 ? "9+" : n}</i>` : ""}</button>`;
  const u3Me = (id) => {''')
cut('    const row = (a, ic, t, s, n = 0','    const sport = Object','')
cut('<section><h2 class="hs-h">Ведущему</h2>','    const more =','''<section><h2 class="hs-h">Ведущему</h2><div class="u3-ts${maf ? "" : " one"}">
      ${maf ? u3T("go:host", "cards", "Раздать карты", "Собрать стол и вести мафию", 0, "main") + u3T("go:events", "list", "Запись и оплата", "Кто идёт и кто заплатил") : ""}${u3T("make", "horn", "Создать игру", "Дата и анонс в боте")}
      ${canGrant ? u3T("go:requests", "mail", "Запросы", REQN ? `Ждут ответа: ${REQN}` : "Новых нет", REQN) + u3T("lab", "flask", "Тест игр", "Боты и вход новичка") : ""}</div>
      ${sport.length ? `<div class="u3-sp"><small>Итоги дня и расписание</small><div>${sport.map((k) => `<button type="button" data-u3="org:${k}">${stk(k)}${meta(k).name}</button>`).join("")}</div></div>` : ""}</section>`;
''')
cut('    const more =','    const h = `<section><h2 class="hs-h">Мои планы','''    const more = `<section><h2 class="hs-h">Ещё</h2><div class="u3-ts one">${u3T("lvl", "star", "Мой уровень", "Как он растёт")}${u3T("pass", "pass", "Паспорт дачника", "Игры, победы, дачи")}${u3T("go:fm", "vinyl", "DACHA FM", "Музыка и подкасты дачников")}</div></section>`;
''')
r('<div class="u3-none"><b>Планов пока нет</b>','<div class="u3-none">${stk("ticket")}<b>Планов пока нет</b>')
i=s.index("  const U2_CARDS ="); s=s[:i]
s=s.replace("sort((a, b) => (b.wins - b.losses) - (a.wins - a.losses)) })).filter((x)","sort((a, b) => (b.wins - b.losses) - (a.wins - a.losses)) })).filter((x)")
r("had = R.classList.contains(\"ui3\");","had = R.classList.contains(\"ui3\"); if (on) u3Warm();")
cut('    const head = `<div class="u3-kinds"','    let body;','    const head = `<section class="u3-kp"><h2>Выбери игру</h2><div class="u3-kinds">${kinds.map(([k, l]) => `<button type="button" data-u3k="${k}" style="--gc:${U3_KC[k]}"><i>${stk(k)}</i>${l}</button>`).join("")}</div></section>`;\n')
# 30.12 Дача-соцсеть
for a,b in [
 ('function u2Tabs() { return u3On() ?','function u2Tabs() { return socOn() ? SOC_TABS : u3On() ?'),
 ('const U3_ROOT = ["hub", "plans", "online", "crew", "ratings"];','const U3_ROOT = ["hub", "plans", "online", "crew", "ratings", "map", "wld", "rank", "shop"];'),
 ('const u3Tab = (v) => (["hub", "inbox"].includes(v) ? 0 :','const u3Tab = (v) => (socOn() && v === "profile" ? -1 : socOn() && ["rank", "ratings", "people", "month", "sportrate"].includes(v) ? 3 : v === "shop" ? 4 : v === "map" ? 1 : v === "wld" ? 2 : socOn() && ["plans", "home", "player", "sport", "sportorg", "sportlist", "cevent", "events", "deck", "tree", "fm", "crew"].includes(v) ? 0 : ["hub", "inbox"].includes(v) ? 0 :'),
 ('if (S.view === "plans") u3Plans(); if (S.view === "profile" && profileId === me?.id && $("u3Me")) u3Me(me.id); }','if (socOn()) try { sqHome(); if (S.view === "map") { socMapDraw(); socMapUi(); } } catch {} if (S.view === "plans") socOn() ? evWallDraw() : u3Plans(); if (S.view === "profile" && profileId === me?.id && $("u3Me")) u3Me(me.id); }'),
 ('const u3Me = (id) => {','const u3Me = (id) => { try { sqPage(id); } catch {}'),
 ('return dxPassOpen(me.id); if','return dxPassOpen(me.id); if (a === "soc") return socToggle(); if'),
 ('u3T("lab", "flask", "Тест игр", "Боты и вход новичка") : ""}','u3T("lab", "flask", "Тест игр", "Боты и вход новичка") + u3T("soc", "home", socOn() ? "Прежняя Дача" : "Новая Дача", socOn() ? "Посмотреть, как у всех" : "Лента и режимы, видишь только ты") : ""}'),
 ('if (card.nextElementSibling !== el) card.after(el);\n    const plans','{ const an = (socOn() && $("sqPage")) || card; if (an.nextElementSibling !== el) an.after(el); }\n    const plans'),
 ('${u3T("lvl", "star", "Мой уровень", "Как он растёт")}${u3T("pass"','${socOn() ? "" : u3T("lvl", "star", "Мой уровень", "Как он растёт")}${u3T("pass"'),
 # 30.12 под ачивками ничего нет и на своей страничке: планы на главной, ведущему блок «Ведущим», запросы в уведомлениях
 ('if (!u3On() || !me || id !== me.id) { el?.remove(); return; }','if (!u3On() || socOn() || !me || id !== me.id) { el?.remove(); return; }'),
 # 30.12 «Запросы» живут в уведомлениях, а не в магазине
 ('["4", canGrant ? REQN : 0]','["4", canGrant && !socOn() ? REQN : 0]'),
 ('socOn() && ["plans", "home", "player",','socOn() && ["requests", "plans", "home", "player",'),
]: r(a,b)
io.open("ui3.js","w",encoding="utf-8",newline="\n").write(s); print(len(s))

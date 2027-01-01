import io, subprocess
R="C:/Users/ТИВИЩКА/Documents/DACHA MAFIA"; S="C:/Users/ТИВИЩКА/AppData/Local/Temp/claude/facca66202fec819/b836e148-f081-4d9c-abbd-5d050e98396e/scratchpad"
BASE="755ae6f"
s=subprocess.run(["git","show",BASE+":index.html"],cwd=R,capture_output=True,check=True).stdout.decode("utf-8")
css=io.open(S+"/ui3.css",encoding="utf-8").read(); js=io.open(S+"/ui3.js",encoding="utf-8").read()
css+=io.open(S+"/giv.css",encoding="utf-8").read(); js+=io.open(S+"/giv.js",encoding="utf-8").read()
css+=io.open(S+"/hb.css",encoding="utf-8").read(); js+=io.open(S+"/hb.js",encoding="utf-8").read()
import os; css+="\n".join(io.open(S+"/"+f,encoding="utf-8").read().rstrip("\n") for f in ("soc.css","css_a.css","css_b.css","css_c.css","evc.css","dlogo.css","rkc.css","lvl.css","onl.css","css_h.css","css_m.css","css_g.css","css_d.css","css_j.css","css_p.css","css_o.css","css_pf.css","pfe.css","hst.css","nfq.css","nye.css") if os.path.exists(S+"/"+f))+"\n"; js+="".join(io.open(S+"/"+f,encoding="utf-8").read() for f in ("soc.js","soc3.js","veh_names.js","soc4.js","soc2.js","evc.js","dch.js","dlogo.js","rkc.js","lvl.js","onl.js","evh.js","evm.js","globe.js","games.js","rank.js","mafp.js","mafo.js","ppl.js","prf.js","pfe.js","hst.js","nfq.js","nye.js") if os.path.exists(S+"/"+f))
def r(a,b,n=1):
    global s; c=s.count(a); assert c==n,(c,a[:90]); s=s.replace(a,b)
r("\n</style>","\n"+css+"</style>")
# 23.12 за столом на острове бот ждёт, пока долетит моя шашка, и думает короче: иначе мир замирает
r("      } catch (e) { L.thinking = false; }\n    }, 420);","      } catch (e) { L.thinking = false; }\n    }, DWG.board?.classList.contains(\"hid\") ? 1100 : 420);")
r("  start();\n})();",js+"  start();\n})();")
r('<section id="vTree" hidden></section>','<section id="vTree" hidden></section>\n  <section id="vPlans" class="col" hidden></section>\n  <section id="vMap" hidden></section>\n  <section id="vWld" class="col" hidden></section>\n  <section id="vRank" class="col" hidden></section>\n  <section id="vShop" class="col" hidden></section>')
r('const VIEWS = ["vFmP", "vTree",','const VIEWS = ["vFmP", "vTree", "vPlans", "vMap", "vWld", "vRank", "vShop",')
r('const id = { tree: "vTree",','const id = { tree: "vTree", plans: "vPlans", map: "vMap", wld: "vWld", rank: "vRank", shop: "vShop",')
r("vTree: renderTree, vFmP: renderFmP,","vTree: renderTree, vPlans: () => renderPlans(), vMap: () => renderSocMap(), vWld: () => renderSocWorld(), vRank: () => renderRank(), vShop: () => renderShop(), vFmP: renderFmP,")
r('const FP_BAR = ["hub",','const FP_BAR = ["hub", "plans", "wld",')
r('const U2_SHOW = ["hub",','const U2_SHOW = ["hub", "plans", "map", "wld", "rank", "shop",')
r('document.documentElement.classList.add("ui2"); try { localStorage.removeItem("dachaUi2"); } catch {}','document.documentElement.classList.add("ui2", "ui3"); try { localStorage.removeItem("dachaUi2"); localStorage.removeItem("dachaUi3"); } catch {}')

# нижняя панель
r('bar.className = "u2-tab"; bar.setAttribute','bar.className = "u2-tab"; if (u3On()) bar.dataset.u3 = "1"; bar.setAttribute')
r("`<span class=\"u2-ind\" aria-hidden=\"true\"></span>` + U2_TABS.map(","`<span class=\"u2-ind\" aria-hidden=\"true\"></span>` + u2Tabs().map(")
r("const v = U2_TABS[+b.dataset.t][0]; haptic(\"tap\");\n","const v = u2Tabs()[+b.dataset.t][0]; haptic(\"tap\");\n        if (u3On()) { window.scrollTo(0, 0); if (v === \"crew\") crewTab = \"list\"; if (v === \"profile\") { const sh = document.getElementById(\"ui2Set\"); if (sh && !sh.hidden) sh.querySelector('[data-us=\"close\"]')?.click(); } go(v, v === \"profile\" ? me?.id : undefined); navStack.length = 0; return; }\n")
r("    const tab = view === \"hub\" ? 0 :","    const tab = u3On() ? u3Tab(view) : view === \"hub\" ? 0 :")
r('const T = { crew: "дачники", online: dxOn() &&','const T = { crew: "дачники", ...(u3On() ? { plans: "ивенты" } : {}), online: !u3On() && dxOn() &&')
r('ratings: "рейтинг" }; if (T[view]','ratings: u3On() ? "дачники" : "рейтинг" }; if (T[view]')
r("    const key = view + \":\" + (view === \"profile\" ? profileId : \"\");\n    if (U.v !== key) {","    if (u3On()) try { u3Seg(); u3Badges(); } catch {}\n    const key = view + \":\" + (view === \"profile\" ? profileId : \"\");\n    if (U.v !== key && u3On()) try { u3Move(view); } catch {}\n    if (U.v !== key) {")
r('function ui2Me() { const el = document.getElementById("ui2MeAva"); if (el) el.innerHTML = me ? avaP(me) : ""; }','function ui2Me() { const el = document.getElementById("ui2MeAva"); if (el) el.innerHTML = me ? avaP(me) : icon("user"); }')
# «Игры» и «Ивенты» раздельно
r('on = dxOn() && dxCity() === "phuket";\n    $("dxAll")','on = dxOn() && dxCity() === "phuket" && !u3On();\n    $("dxAll")')
r('const view = U2_TABS[+b.dataset.t]?.[0];','const view = u2Tabs()[+b.dataset.t]?.[0];')
r("    try { ui2Games(); } catch {}\n    drawGamesRating();","    try { ui2Games(); u3Games(); } catch {}\n    drawGamesRating();")
r('const b = $("onlineN"); if (!b) return; b.hidden = !n;','try { u3Badges(); } catch {} const b = $("onlineN"); if (!b) return; b.hidden = !n;')
r("REQN = count; try { drawMakeBtn(); } catch {}","REQN = count; try { drawMakeBtn(); u3Badges(); u3Refresh(); } catch {}")
r('$("crewListBox").hidden = crewTab === "map" && !!me;','$("crewListBox").hidden = crewTab === "map" && !!me; try { u3Seg(); } catch {}')
# главная: коротко, остальное во вкладке «Ивенты»
r('<small>${x.day === addDays(t, 1) ? "завтра" : DOW[w]}</small>','<small>${x.day === t ? "сегодня" : x.day === addDays(t, 1) ? "завтра" : DOW[w]}</small>')
r('      soon.innerHTML = [["На этой неделе", week]','      if (u3On()) soon.innerHTML = `<h2 class="hs-h">Скоро</h2><div class="sr-l">${week.concat(far).slice(0, 4).map(u3Row).join("")}</div><button class="u3-all" type="button" data-u3all>Все ивенты</button>`;\n      else soon.innerHTML = [["На этой неделе", week]')
r("    try { dxEvDraw(); } catch {}\n  };\n  const evCardClick = async (e) => {","    try { dxEvDraw(); } catch {}\n    try { u3Refresh(); } catch {}\n  };\n  const evCardClick = async (e) => {\n    if (e.target.closest(\"[data-u3all]\")) { haptic(\"tap\"); return go(\"plans\"); }")
r('() => { if (S.view === "hub") { drawWeek(); drawHubGames(); } if (isSportView()) drawSportNext(); });','() => { if (S.view === "hub") { drawWeek(); drawHubGames(); } u3Refresh(); if (isSportView()) drawSportNext(); });')
r('      if (S.view === "hub") { drawWeek(); drawHubGames(); }\n      if (isSportView()) drawSportNext();\n      return;','      if (S.view === "hub") { drawWeek(); drawHubGames(); }\n      u3Refresh();\n      if (isSportView()) drawSportNext();\n      return;')
r('if (S.view === "online") { drawHubCev(); drawHubGames(); } if (S.view === "cevent")','u3Refresh(); if (S.view === "online") { drawHubCev(); drawHubGames(); } if (S.view === "cevent")')
# профиль
r("      pfDraw(id, isMe, row); return;\n","      pfDraw(id, isMe, row); try { u3Me(id); if (u3On()) { const c = $(\"pfCor\"); if (c) { if (isMe) c.remove(); else { c.classList.add(\"u3\"); c.append(\"Паспорт\"); } } } } catch {} return;\n")


# уведомления: пустой экран подсказывает, что делать
r('`<div class="nf-empty">Новых уведомлений нет</div>`}\n`;','`<div class="nf-empty">Новых уведомлений нет</div>${u3On() ? `<div class="u3-none u3-nf">${stk("mail")}<b>Новых уведомлений нет</b><p>Здесь появятся приглашения, ответы дачников и ходы в играх</p><button class="u3-all" type="button" data-u3ev>Посмотреть ивенты</button></div>` : ""}`}\n`;\n    { const b0 = box.querySelector("[data-u3ev]"); if (b0) b0.onclick = () => { haptic("tap"); go("plans"); }; }')
# PREMIUM: сначала монеты, деньги по нажатию; без значков-эмодзи (всем)
r("+50 🍅 помидоров каждый месяц</b>","+50 помидоров каждый месяц</b>"); r("сразу придут 50 🍅.</p>","сразу придут 50 помидоров.</p>")
r("<span>📱</span><b>QR-перевод","<span>${u2Ic(U2_SIC.qr)}</span><b>QR-перевод",2); r("<span>💵</span><b>Наличными",'<span>${u2Ic(\'<rect x="2.500" y="6" width="19" height="12" rx="2.500"/><circle cx="12" cy="12" r="2.700"/><path d="M6 12h.010M18 12h.010"/>\')}</span><b>Наличными',2)
r(">⏳ Ждёт подтверждения",">Ждёт подтверждения")
# «Моя роль» сразу открывает карту с вкладками «Карта / Заметки», без лишнего экрана
r('    if (view === "world") { view = "crew"; crewTab = "map"; }','    if (view === "world") { view = "crew"; crewTab = "map"; }\n    if (view === "player" && u3On()) view = "card";')
r('coin.loaded ? coinN(coin.d?.balance) : "Монеты"','coin.loaded ? coinN(coin.d?.balance) + (u3On() ? " " + coinWord(coin.d?.balance ?? 0) : "") : "Монеты"')
r('if (q) q.textContent = coinN(d.balance); return; }','if (q) q.textContent = coinN(d.balance) + (u3On() ? " " + coinWord(d.balance) : ""); return; }')
r('  let pmCur = "THB", pmMethod = "qr";','  let pmCur = "THB", pmMethod = "qr", pmMoney = false;')
r('` : ""}. ` : ""}Или деньгами:</p>\n        <div class="pm-cur"','` : ""}. ` : ""}${pmHide() ? "" : "Или деньгами:"}</p>\n        ${pmHide() ? `<button class="u3-all" type="button" data-pmmoney style="margin-top:0">Оплатить деньгами</button>` : ""}\n        <div class="pm-money"${pmHide() ? " hidden" : ""}><div class="pm-cur"')
r('и сразу придут 50 помидоров.</p>\n      </div></div></div>`;','и сразу придут 50 помидоров.</p></div>\n      </div></div></div>`;')
r('  const drawPremium = async () => {','  const pmHide = () => u3On() && !pmMoney && coin.loaded && +coin.d.balance >= COIN_PRICE.premium;   // монет хватает: деньги — по нажатию\n  const drawPremium = async () => {')
r('    if (b.dataset.pmcur) { pmCur','    if (b.hasAttribute("data-pmmoney")) { pmMoney = true; haptic("tap"); return drawPremium(); }\n    if (b.dataset.pmcur) { pmCur')
r('${row("hub", \'<rect','${row(u3On() ? "plans" : "hub", \'<rect')
r('"На главной видно, что сегодня и на неделе. Нажми «Я буду», и ты в списке"','u3On() ? "Все даты во вкладке «Ивенты». Нажми «Я буду», и ты в списке" : "На главной видно, что сегодня и на неделе. Нажми «Я буду», и ты в списке"')
assert s.count("50 🍅")>=4; s=s.replace("50 🍅","50 помидоров")
r('  const weekCard = (x) => {\n','  const weekCard = (x) => {\n    if (u3On()) return u3Post(x);\n')
r('  const soonRow = (x) => {\n','  const soonRow = (x) => {\n    if (u3On()) return u3Row(x);\n')
r('aria-label="${l}">${d ? `<svg','aria-label="${l}">${d && u3On() ? stk(d) : d ? `<svg')
r('document.querySelectorAll("#weekList .wk")','document.querySelectorAll("#weekList .wk, #weekList .u3-post")')
r('if (await ceJoin(cev, day, true)) { drawWeek();','if (await ceJoin(cev, day, true)) { u3Burst(); drawWeek();')
r('      if (kind === "mafia") { await loadEvents(); toast("Записал тебя на мафию"','      u3Burst();\n      if (kind === "mafia") { await loadEvents(); toast("Записал тебя на мафию"')
r("  const drawCrewBtn = () => {\n","  const drawCrewBtn = () => {\n    try { u3Refresh(); } catch {}\n")
r('return `<button class="game-tile ${cls} u2r-tile" type="button" data-rk="${k}">${art}${mi','const gc = u3On() && (U3_KC[k] && !["mafia", "bunker"].includes(k) ? U3_KC[k] : k === "online" ? "#7A3FF2" : "");\n        return `<button class="game-tile ${cls} u2r-tile${gc ? " u3g" : ""}" type="button" data-rk="${k}"${gc ? ` style="--gc:${gc}"` : ""}>${gc ? stk(k === "online" ? "chess" : k) : art}${mi')

# не перерисовывать то, что не изменилось (мерцала наклейка)
r('      $("weekList").innerHTML = top.list.length ? top.list.map(weekCard).join("") : `','      const wkH = top.list.length ? top.list.map(weekCard).join("") : `')
r('Можно собрать свой ивент"}</div>`;\n','Можно собрать свой ивент"}</div>`;\n      u3Put($("weekList"), wkH);\n')
r('      $("weekList").innerHTML = me && sb ? `','      $("weekList").u3h = ""; $("weekList").innerHTML = me && sb ? `')
r('if (u3On()) soon.innerHTML = `<h2 class="hs-h">Скоро</h2>','if (u3On()) u3Put(soon, `<h2 class="hs-h">Скоро</h2>')
r('data-u3all>Все ивенты</button>`;','data-u3all>Все ивенты</button>`);')
r('      else soon.innerHTML = [["На этой неделе"','      else soon.u3h = "", soon.innerHTML = [["На этой неделе"')
# страницы записи
r('  const payRowHTML = (pp, isMeRow, o) => {\n','  const payRowHTML = (pp, isMeRow, o) => {\n    if (u3On()) return u3Row1(pp, isMeRow, o);\n')
r('      <article class="ticket" data-spev="${e.id}"><div class="ticket-in">${host','${!u3On() ? "" : (() => { const live = e.status === "open" && stillOn(e), L = rows.map((x) => { const u = x.user_id, p = pays[u]; return payRowHTML(personOf(u), u === me.id, { plus: x.plus, host, price: e.price, st: p?.st, m: p?.m, debt: p?.debt, got: `data-slgot="${u}"`, debtA: `data-sldebt="${u}"`, undebt: `data-slundebt="${u}"`, rm: `data-slrm="${u}"` }); }).join("");\n        return u3Card(X.id, e, { join: "data-spjoin", leave: "data-spleave", lead: host, closed: !live, inner: u3List(e, host, L, paidN, host ? addCameHTML(e, "data-sladd") : "") + (host && e.status === "open" ? u3Org() : "") }); })()}\n      <article class="ticket"${u3On() ? " hidden" : ` data-spev="${e.id}"`}><div class="ticket-in">${host')
r('      <article class="ticket ${off ? "is-cancelled" : ""}" data-ev="${e.id}"><div class="ticket-in">${host','${!u3On() ? "" : (() => { const L = rows.map((x) => { const u = x.user_id, pp = x.profiles ? { ...personOf(u), ...x.profiles, id: u } : personOf(u); return payRowHTML(pp, u === me.id, { plus: x.plus, host, price: e.price, st: st(u), m: payOf(e.id, u)?.method, debt: ev.debts?.has(e.id + ":" + u), got: `data-st="paid" data-u="${u}" aria-pressed="false"`, debtA: `data-debt="${u}"`, undebt: `data-undebt="${u}"`, rm: `data-unsign="${u}" data-nick="${esc(pp.nick)}"` }); }).join("");\n        return u3Card("mafia", e, { join: "data-join", leave: "data-leave", lead: host, off, inner: u3List(e, host, L, paidN, host ? addCameHTML(e, "data-addsign") : "") + (!host ? "" : off ? `<div class="u3-org"><button type="button" data-evstatus>Вернуть игру</button></div>` : u3Org()) }); })()}\n      <article class="ticket ${off ? "is-cancelled" : ""}"${u3On() ? " hidden" : ` data-ev="${e.id}"`}><div class="ticket-in">${host')
r('      <article class="ticket ev" data-ev="${e.id}"><div class="ticket-in">\n        <div class="ev-head">','${u3On() ? u3Card("mafia", e, { join: "data-join", leave: "data-wleave", lead: canHost(), who: true }) : ""}\n      <article class="ticket ev"${u3On() ? " hidden" : ` data-ev="${e.id}"`}><div class="ticket-in">\n        <div class="ev-head">')
r('      const { d, m, w } = dayParts(e.day);\n      return `<article class="ticket ev sp-card" data-spev','      const { d, m, w } = dayParts(e.day);\n      if (u3On() && !host) return u3Card(X.id, e, { join: "data-spjoin", leave: "data-spleave", lead: canOrg, who: true });\n      return `<article class="ticket ev sp-card" data-spev')
# ивент дачников
r('    box.innerHTML = `<div class="ce-hero">','    if (u3On()) { const trip = isTrip(e), H = `${dates.length > 1 ? `<div class="ev-days so-days" role="group" aria-label="Дата">${dates.map((d) => `<button class="chip" type="button" data-ceday="${d}" aria-pressed="${d === ceDay}">${esc(dayLabel(d))}</button>`).join("")}</div>` : ""}\n      <article class="u3-post u3-pg" style="--gc:${CE_COLOR}">${u3Banner("community", e, esc(e.title), "", hm(e.start_time), u3Cap(dayLabel(ceDay)) + (e.weekly ? ", каждую неделю" : ""))}\n      <div class="u3-pc">${ok ? "" : `<p class="u3-note">${e.status === "pending" ? "На проверке. Дачники увидят ивент, когда его одобрят" : "Не прошёл проверку" + (e.reject_reason ? ": " + esc(e.reject_reason) : "")}</p>`}<button class="u3-po" type="button" data-orgp="${e.created_by}"><span class="wk-faces">${avaP(org)}</span><span>Собирает <b>${esc(org.nick)}</b></span></button><div class="u3-pi">${placeChip(e)}<span>${+e.price ? `${e.price} ฿` : "бесплатно"}</span></div>${e.description ? `<p class="ce-desc">${ceRich(e.description)}</p>` : ""}${ceLinks(e)}\n        ${!ok ? "" : trip ? tripCtl(e, ceDay) + `<div class="u3-a2">${callBtn("community", e.id, ceDay, "")}</div>` : u3Acts("community", e, { join: "data-cejoin", leave: "data-leave", mine: going, day: ceDay })}</div>\n      <section class="u3-who"><h2 class="hs-h">${g.length ? `${trip ? "Кто едет" : "Кто идёт"}<em>${g.length}</em>` : trip ? "Пока никто не едет" : "Пока никто не записался"}</h2><div class="u3-fg">${g.map((x) => u3Face(personOf(x.user_id), trip ? tripHowTag(e, ceDay, x.user_id) : "", mineOrg && x.user_id !== me.id ? `<button class="x" type="button" data-cerm="${x.user_id}" aria-label="Убрать">×</button>` : "")).join("")}</div></section>${mineOrg || canGrant ? u3Org() : ""}</article>`; box.innerHTML = H; return; }\n    box.innerHTML = `<div class="ce-hero">')
r('box.innerHTML = canHost() ? `<button class="add-came-btn" type="button" data-newann','box.innerHTML = canHost() && !u3On() ? `<button class="add-came-btn" type="button" data-newann')
r('b.scrollWidth > b.clientWidth + 1 && fs > 19','b.scrollWidth > b.clientWidth + 1 && fs > (u3On() ? 14 : 19)')
S3=r"C:/Users/ТИВИЩКА/AppData/Local/Temp/claude/facca66202fec819/b836e148-f081-4d9c-abbd-5d050e98396e/scratchpad"
# ---------- Ёлка желаний, третий вид: наклейки, как во всём приложении ----------
import json as _j
_a=s.index("/* ========== 21.12 Ёлка желаний ========== */"); _b=s.index("\n",s.index("@media (prefers-reduced-motion: reduce) { .tr-snow",_a)); s=s[:_a]+io.open(S3+"/tree3.css",encoding="utf-8").read().rstrip("\n")+s[_b:]
_a=s.index("  const TR_G = {"); _b=s.index("\n",_a); s=s[:_a]+"  const TR_G = "+_j.dumps(_j.load(io.open(S3+"/geo3.json",encoding="utf-8")),separators=(",",":"))+";"+s[_b:]
r('const TR_R = { 1: 8, 2: 11, 3: 14 };','const TR_R = { 1: 10, 2: 13, 3: 16 };')
r('{ src: "tree/toys.webp?v=2", cw: 144, ch: 176, cols: 6 }','{ src: "tree/toys.webp?v=3", cw: 180, ch: 220, cols: 6 }')
r('href="tree/scene.webp?v=2"','href="tree/scene.webp?v=3"'); r('src="tree/banner.webp?v=2"','src="tree/banner.webp?v=3"')
r("  // белое тело красится в первый цвет (тени и блики остаются), красный декор — во второй\n","  // серое тело красится в первый цвет, красный декор — во второй; тени и блики остаются, золотой колпачок и синий контур не трогаем\n")
_a=s.index("        const mx = Math.max(a[p], a[p + 1], a[p + 2]), mn ="); _e="a[p + k] = Math.round(body * (1 - w) + B[k] * dv * w); }\n"; _b=s.index(_e,_a)+len(_e)
s=s[:_a]+"""        const R = a[p], G = a[p + 1], L = a[p + 2], mx = Math.max(R, G, L), mn = Math.min(R, G, L), sat = mx ? (mx - mn) / mx : 0;
        if (R > 90 && G > L + 34 && G > R * .5) continue;                                   // золото
        const red = R > G + 24 && R > L + 24 ? Math.min(1, (R - Math.max(G, L)) / (R * .62)) : 0;
        const navy = !red && L > R + 14 ? 1 - Math.min(1, Math.max(0, (R - 4) / 180)) : red ? Math.max(0, 1 - R / 130) : mx < 60 ? 1 : 0;
        const f = red ? Math.min(1, R / 226) : Math.min(1, mn / 192), hl = red ? 0 : Math.max(0, (mn - 200) / 48), sh = .22 + .78 * f;
        for (let k = 0; k < 3; k++) { const body = A[k] * sh, col = (red ? B[k] * sh * red + body * (1 - red) : navy ? A[k] : body); a[p + k] = Math.round((col + (255 - col) * Math.min(1, hl)) * (1 - navy) + [6, 20, 58][k] * navy); }
"""+s[_b:]
_a=s.index('    const o = document.createElement("canvas"); o.width = cw; o.height = ch; const ox'); _b=s.index('    const u = o.toDataURL("image/png");',_a)
s=s[:_a]+'    const u = cv.toDataURL("image/png");'+s[_b+len('    const u = o.toDataURL("image/png");'):]
r('return `<g class="tr-gift${g.me','return `<g class="tr-gift${g.me')
r('const H = 44 + h % 12 + s.row * 4,','const H = 56 + h % 12 + s.row * 5,')
r('<div class="tr-who">${avaP({ ...p, id: t.user_id })}<span>','<div class="tr-who"><span class="tr-wp">${trMini(t)}${avaP({ ...p, id: t.user_id })}</span><span>')
r('${esc(kind)} · на ёлке с ${day}','${esc(kind)}, на ёлке с ${day}')
r('${trCount(TRE.toys.length)} · ${TRE.st?.open ? "подарки открылись" : "подарки откроются 31 декабря"}','${trCount(TRE.toys.length)}, ${TRE.st?.open ? "подарки открылись" : "подарки 31 декабря"}')
r('trPaint([data]); toast(p.id ? "Игрушка перевешена" : "Игрушка на ёлке");','trPaint([data]); if (!p.id && u3On()) u3Burst(); toast(p.id ? "Игрушка перевешена" : "Игрушка на ёлке");')
r('trGiftImg({ w: "#FFFFFF", r: "#C9D1DE" }, "empty")','["#FFC533", "#0A3BFF", "#E5243B"].map((w, i) => trGiftImg({ w, r: "#FFFFFF" }, "e" + i)).join("")')
r('<b>Ёлка желаний</b><small>${open ?','<b>Ёлка желаний</b><small>${open ?')

# ---------- 22.12 пульт ведущего ----------
r("\n</style>","\n"+io.open(S3+"/ui3host.css",encoding="utf-8").read().rstrip("\n")+"\n</style>")
r("  start();\n})();",io.open(S3+"/u3host.js",encoding="utf-8").read().rstrip("\n")+"\n  start();\n})();")
r('const t = todayEvent(), signed = new Set((t?.signups || []).map((x) => x.user_id));\n    // the grid','const t = todayEvent(), signed = new Set((t?.signups || []).map((x) => x.user_id));\n    if (u3On()) return u3Pick(t, signed);\n    // the grid')
r('      if (n) toast(`Выбрал ${n}','      if (n && !u3On()) toast(`Выбрал ${n}')
r('    const when = (t) => new Date(t).toLocaleString("ru-RU"','    if (u3On()) { box.innerHTML = u3LiveGames(list); return; }\n    const when = (t) => new Date(t).toLocaleString("ru-RU"')
r('host: "раздача", events:','host: S.on.gameId ? "игра" : "раздача", events:')
r('S.on.test ? "закончить тест" : "завершить игру"','S.on.test ? "Закончить тест" : "Завершить игру"')
r('live.showRoles ? "скрыть роли" : "показать роли"','live.showRoles ? "Скрыть роли" : "Показать роли"')
r('live.hideRoles ? "показать роли" : "скрыть роли"','live.hideRoles ? "Показать роли" : "Скрыть роли"')
r('$("toDeal").textContent = online() ? "начать игру" : "раздать карты"','$("toDeal").textContent = online() ? "Раздать карты" : "Раздать карты"')
r('<span id="liveStub"></span><b>NIGHT 1</b>','<span id="liveStub"></span>'); r('<span id="doneStub"></span><b>NIGHT 1</b>','<span id="doneStub"></span>')
r('нажми на игрока — фол, выбыл, замена','Нажми на игрока: фол, выбыл, замена')
r('<span class="hc-role t-${s.team}">${esc(s.role_name)}</span>`','<span class="hc-role t-${s.team}">${esc(s.role_name === "Мирный житель" ? "Мирный" : s.role_name)}</span>`')
# шапка: в новом виде одна, с отметкой, кто посмотрел карту; главная кнопка прилипла снизу
r("""<span class="hc-ph-ic">${ph === "night" ? IC_MOON : ph === "day" ? IC_SUN : IC_CARD}</span>
        <span class="hc-ph-t"><small>${ph === "night" ? "город спит" : ph === "day" ? "город проснулся" : "карты розданы"}</small>""","""<span class="hc-ph-ic">${ph === "night" ? IC_MOON : ph === "day" ? IC_SUN : u3On() ? stk("cards") : IC_CARD}</span>
        <span class="hc-ph-t"><small>${ph === "night" ? "Город спит" : ph === "day" ? "Город проснулся" : u3On() ? (S.on.test ? "Тест на себе. " : "") + (sn === live.seats.length ? "Все посмотрели карты" : `Карты посмотрели ${sn} из ${live.seats.length}`) : "Карты розданы"}</small>""")
r('    const head = `<div class="hc-ph ${ph}">','    const sn = live.seats.filter((x) => x.seen_at).length;\n    const head = `<div class="hc-ph ${ph}">')
r('</b></span>\n        <span class="hc-ph-b">${ph === "night" ? `<button','</b></span>${u3On() && ph === "setup" ? `<span class="u3-seen"><i style="width:${live.seats.length ? sn / live.seats.length * 100 : 0}%"></i></span>` : ""}\n        <span class="hc-ph-b">${u3On() ? (ph === "setup" ? `<button class="linkish" type="button" data-flow="day">Начать сразу с дня</button>` : "") : ph === "night" ? `<button')
r('${ph !== "setup" ? `<button class="linkish" type="button" data-hnotes>','${ph !== "setup" || u3On() ? `<button class="linkish" type="button" data-hnotes>')
r('box.innerHTML = `<div class="hc">${head}${ph === "day" ? dayTimer.html() : ""}${win}${body}${players}${log}</div>`;','box.innerHTML = `<div class="hc">${head}${ph === "day" ? dayTimer.html() : ""}${win}${body}${players}${log}${u3On() ? `<div class="u3-hd"><button class="${ph === "night" ? "" : "n"}" type="button" data-flow="${ph === "night" ? "day" : "night"}">${ph === "night" ? "Наступает день" : ph === "setup" ? "Начать первую ночь" : "Наступает ночь"}</button></div>` : ""}</div>`;')
r('ph === "day" ? `День ${r}` : "Перед первой ночью"','ph === "day" ? `День ${r}` : u3On() ? "Карты розданы" : "Перед первой ночью"')
r('<button class="linkish" id="backStep">← Назад</button>','<button class="linkish" id="backStep">Назад</button>')
# ночь: роль за ролью
r('      const rows = NIGHT.map((act) => {','      const op = u3On() ? u3NightOpen(a) : "";\n      const rows = NIGHT.map((act) => {')
r('<div class="hn-act k-${act.k}"><div class="hn-h">','<div class="hn-act k-${act.k}"><div class="hn-h"${u3On() ? ` data-hnopen="${act.k}"` : ""}>')
r('`<span class="hn-none">выбери</span>`}</div>\n          <div class="hn-row">','`<span class="hn-none">${u3On() ? (op === act.k ? "Выбери" : "Никого") : "выбери"}</span>`}</div>\n          ${op && op !== act.k ? "" : `<div class="hn-row">')
r('<small>${esc(hcShort(x))}</small></button>`).join("")}</div>${nxRow(act.k, actors)}</div>`;','<small>${esc(hcShort(x))}</small></button>`).join("")}</div>`}${nxRow(act.k, actors)}</div>`;')
r('f.night[k] = f.night[k] === n ? undefined : n; haptic("tap");','f.night[k] = f.night[k] === n ? undefined : n; if (u3On()) { const ks = u3Acts4(alive()); live.u3o = f.night[k] ? ks.slice(ks.indexOf(k) + 1).find((x) => !f.night[x]) || "none" : k; } haptic("tap");')
r('    if (b.dataset.flow === "night") {\n','    if (b.dataset.flow === "night") {\n      if (u3On() && g.phase === "day" && !b.dataset.yes) return sheet({ eyebrow: `День ${g.round}`, title: `Начать ночь ${(g.round || 0) + 1}?`, text: "День закончится у всех игроков, выставление и голоса обнулятся.", ok: "Начать ночь", onOk: () => consoleAct({ dataset: { flow: "night", yes: "1" }, hasAttribute: () => false }) });\n')

# ---------- ёлка: места хватает всем, подарки в новогоднюю ночь ----------
r("const TR_R = { 1: 10, 2: 13, 3: 16 };","const TR_R = { 1: 10, 2: 13, 3: 16 };\n  // чем больше игрушек, тем ближе их можно вешать, дальше и внахлёст: места хватает всем (то же число в tree_scale на сервере)\n  const trK = (n) => Math.max(.2, Math.min(1, 45 / Math.max(1, n)));")
r(">= 0.8 * (TR_R[size] + (TR_R[t.size] || 11)));",">= 0.8 * trK(TRE.toys.length + (skip ? 0 : 1)) * (TR_R[size] + (TR_R[t.size] || 13)));")
r("H = (TR_R[t.size] || 11) * 3.3,","H = (TR_R[t.size] || 13) * 3.3,")
r('TRE.st?.open_at || "2026-12-31T00:00:00+07:00"','TRE.st?.open_at || "2027-01-01T00:00:00+07:00"')
r('"подарки открылись" : "подарки 31 декабря"','"подарки открылись" : "подарки в Новый год"')
r('const d = trDaysLeft(), xs','const left = Date.parse(st.open_at) - trNow(), hh = left < 86400000, d = hh ? Math.max(1, Math.ceil(left / 3600000)) : trDaysLeft(), xs')
r('${plural(d, "день", "дня", "дней")} до 31 декабря','${hh ? plural(d, "час", "часа", "часов") : plural(d, "день", "дня", "дней")} до Нового года')
r('Пожелания откроются 31 декабря. До этого их не видит','Пожелания откроются в новогоднюю ночь, ровно в полночь по Пхукету. До этого их не видит')
r('"ждёт 31-го"','"ждёт полуночи"'); r('"Откроет 31 декабря"','"Откроет в новогоднюю ночь"'); r('"откроет 31 декабря"','"откроет в новогоднюю ночь"')
# ровно в полночь открытое приложение само показывает подарки
r('    if (st?.now) TRE.skew = Date.parse(st.now) - Date.now();\n','    if (st?.now) TRE.skew = Date.parse(st.now) - Date.now();\n    clearTimeout(TRE.mid); const wait = Date.parse(st?.open_at) - trNow();\n    if (!st?.open && wait > 0 && wait < 20 * 3600e3) TRE.mid = setTimeout(async () => { TRE.tile = 0; if (S.view === "tree") { try { await trLoad(); trPaint(); if ((TRE.st.mine || []).length && !document.querySelector(".tr-veil")) trGiftSheet("mine"); } catch {} } else if (S.view === "hub") drawTreeTile(); }, wait + 1500);\n')
# ---------- 22.12: просто анонс, первой кнопкой в «Создать»; строка «Анонсы в боте» убрана ----------
nj=io.open(S+"/news.js",encoding="utf-8").read(); nc=io.open(S+"/news.css",encoding="utf-8").read()
i=s.index("  // все разосланные анонсы за 30 дней: поправить текст у всех или убрать\n"); j=s.index("  /* ---------- polls through the bot",i); assert 2000<j-i<7000,(j-i)
s=s[:i]+nj+"\n"+s[j:]
r("\n</style>","\n"+nc+"</style>")
r("""${host || owner ? `<div class="mk2-more">${host ? `<button class="mk-row mk-ann" type="button" data-mk2="list"><span class="mk-ri">${MK_IC.list}</span><span class="mk-rt"><b>Анонсы в боте</b><small>разосланные за 30 дней: поправить текст или убрать у всех</small></span><em aria-hidden="true">›</em></button>` : ""}
          ${owner ? `<button class="mk-row mk-req""","""${owner && !u3On() ? `<div class="mk2-more"><button class="mk-row mk-req" type""")
r("""<b>Тест игр</b><small>игры с ботами, демо-столы, первый вход новичка</small></span><em aria-hidden="true">›</em></button>` : ""}</div>` : ""}""","""<b>Тест игр</b><small>игры с ботами, демо-столы, первый вход новичка</small></span><em aria-hidden="true">›</em></button></div>` : ""}""")
r('      if (k === "list") return openAnnList();\n','')
r('      if (k.startsWith("g:")) return openAnnounce(k.slice(2));','      if (k === "news") return openNews();\n      if (k.startsWith("g:")) return openAnnounce(k.slice(2));')
r('        <div class="mk2-grid${kinds.length','        ${owner ? `<button class="mk2-news" type="button" data-mk2="news"><b>Анонс</b><small>Текст и картинка, сразу всем дачникам</small>${stk("horn")}</button>` : ""}\n        <div class="mk2-grid${kinds.length')
r("Если анонс уже разослан — убери его в «Анонсах в боте».","Если анонс уже разослан, его можно убрать в окне анонса.")
r('g === "community" ? { emoji: "✨", name: "Ивент" }','g === "news" ? { emoji: "", name: "Анонс" } : g === "fm" ? { emoji: "", name: "Музыка" } : g === "community" ? { emoji: "✨", name: "Ивент" }')
assert "openAnnList" not in s
# ---------- 22.12: реклама — только спокойная плашка в конце страницы, поверх экрана ничего не вылетает ----------
import re
i=s.index('  document.body.insertAdjacentHTML("beforeend", adHTML("float"));'); e_='if (document.visibilityState === "visible") showAd(); }, 60000);\n'; j=s.index(e_,i)+len(e_); assert 2500<j-i<5500,(j-i)
s=s[:i]+"""  // плашка в конце страницы: на каждом открытии своя
  const AD_PAGES = ["hub", "home", "events", "sport", "sportlist", "cevent", "ratings", "online", "crew"];
  const adFoot = (view) => { const el = $("adFoot"), on = AD_PAGES.includes(view) && !noAds(); el.hidden = !on; if (on && el.dataset.v !== view) { el.dataset.v = view; el.innerHTML = adHTML(""); } };
"""+s[j:]
r('    setTimeout(() => showAd(), 1600);\n','    adFoot(view);\n')
r('      hideAd();\n','',2)
r(' save(); showAd(true); }',' save(); }')
r('$("cFront").innerHTML = ""; showAd(true); }','$("cFront").innerHTML = ""; }')
r('      setTimeout(() => showAd(true), 900);\n','')
r("${cls === \"float\" ? '<button class=\"ad-x\" type=\"button\" aria-label=\"Скрыть рекламу\">×</button>' : \"\"}\n",'\n')
i=s.index('<section id="vHub"'); j=s.index("    <div data-ad-slot></div>\n",i); assert j-i<9000,(j-i); s=s[:j]+s[j+len("    <div data-ad-slot></div>\n"):]
i=s.index('<section id="vHome"'); j=s.index("    <div data-ad-slot></div>\n",i); assert j-i<9000,(j-i); s=s[:j]+s[j+len("    <div data-ad-slot></div>\n"):]
r("</main>\n<div class=\"fm-mini\"","  <div id=\"adFoot\" data-ad-slot hidden></div>\n</main>\n<div class=\"fm-mini\"")
i=s.index(".ad.float {"); j=s.index("@keyframes adFloat",i); assert j-i<2500,(j-i); print("css:",s[i:j][-700:]); s=s[:i]+s[j:]
s=re.sub(r"(?m)^\.ad\.float[^\n]*\}\n","",s)
r("\n</style>","\n/* реклама: спокойно в конце страницы, ничего не летает */\n#adFoot[hidden], #adFoot:empty { display: none; } #adFoot { padding: 6px 0 2px; } .ad:not(.ad-leto) .ad-bill { display: none; } .ad-art { animation: none; }\n</style>")
assert "showAd" not in s and "hideAd" not in s and "adFloat." not in s and "adFloat)" not in s
# ---------- 22.12 вечер: новый вид у всех (слово владельца), переключателя больше нет ----------
r("Видит только владелец (can_grant_premium), выключается в «Настройках»","С 22.12 у всех")
r("""let v = null; try { v = localStorage.getItem("dachaUi3"); if (!g) localStorage.removeItem("dachaUi3"); else if (v == null) localStorage.setItem("dachaUi3", "1"); } catch {}
    const on = !!g && v !== "0", had""","""const on = !!g, had""")
i=s.index("  const u3Toggle = () =>"); j=s.index("\n",i)+1; s=s[:i]+s[j:]
r("  start();\n})();","  u3Warm(); u3Words(true); { const x = $(\"goList\")?.querySelector(\"span\"); if (x) x.textContent = \"Все даты\"; }\n  start();\n})();")
assert "dachaUi3\"" in s and "u3Toggle" not in s
i=s.index('<div class="mode-title">Запись на мафию</div>'); k=s.rindex('<div class="mode-ic">',0,i); assert i-k<420; s=s[:k]+'<div class="mode-ic">${stk("ticket")}</div>'+s[i:]
r("ни баннеров, ни всплывающих плашек","ни одной рекламной плашки")
r('    if (view === "cevent" && arg) ceId = arg;\n','    if (view === "sportlist" && !me) view = "sport";\n    if (view === "cevent" && arg) ceId = arg;\n')
nc_='.mode-ic > .u3s { width: 100%; height: 100%; object-fit: contain; }'
r("\n</style>","\n"+nc_+"\n</style>")
# ёлка видна целиком на любом экране: картинка вписана по высоте, края продолжены её же отражением
r("""<image href="tree/scene.webp?v=3" width="${TR_G.w}" height="${TR_G.h}" preserveAspectRatio="none"/><g id="trFx">""","""${[-1, 1].map((k) => `<image href="tree/scene.webp?v=3" width="${TR_G.w}" height="${TR_G.h}" preserveAspectRatio="none" transform="translate(${k < 0 ? 0.5 : TR_G.w * 2 - 0.5} 0) scale(-1 1)" aria-hidden="true"/>`).join("")}<image href="tree/scene.webp?v=3" width="${TR_G.w}" height="${TR_G.h}" preserveAspectRatio="none"/><g id="trFx">""")
# Dacha World
import os
r("  start();\n})();","\n".join(io.open(S3+"/"+f,encoding="utf-8").read().rstrip("\n") for f in ["dw.js","tb.js","tb_board.js","tb_cards.js","tb_sea.js","tb_mag.js"] if os.path.exists(S3+"/"+f))+"\n  start();\n})();")
r("\n</style>","\n"+io.open(S3+"/dw.css",encoding="utf-8").read().rstrip("\n")+"\n</style>")
r("try { ui2Games(); u3Games(); } catch {}","try { ui2Games(); u3Games(); dwCard(); } catch {}")
r("const goBack = () => { haptic(\"tap\"); if (window.__pcBack)","const goBack = () => { haptic(\"tap\"); if (window.__dw?.g && (dwBoardOff() || window.__dw.g.back())) return; if (window.__pcBack)")
r("if (updateReady && !busy()) location.reload();","if (updateReady && !window.__dw && !busy()) location.reload();")
r("  const go = (view, arg) => {\n    if (FN.open) fonClose();","  const go = (view, arg) => {\n    if (dwGo(view, arg)) return;\n    if (FN.open) fonClose();")
r("worldT = setTimeout(async () => { if (S.view === \"game\") return refreshGame();","worldT = setTimeout(async () => { if (window.__dw?.g) dwNews(); if (S.view === \"game\") return refreshGame();")
r('["online", "Игры", "pad"], ["crew", "Дачники", "faces"]','["online", "WORLD", "world"], ["crew", "Дачники", "faces"]')
r('"home ticket pad faces','"home ticket world pad faces')
r('nm = on ? "Ивенты" : "Игры"; if (b)','nm = socOn() ? "Игры" : on ? "Ивенты" : u3On() ? "WORLD" : "Игры"; if (b)')
r('${GAMES_W[k].code}${G.local ? " · вдвоём" : ""}<','${GAMES_W[k].code}${G.local ? (G.local.bot ? " · с ботом" : " · вдвоём") : ""}<')
# 22.12 общий чат: текст и голос
r("  start();\n})();",io.open(S3+"/chat.js",encoding="utf-8").read().rstrip("\n")+"\n  start();\n})();")
r("\n</style>","\n"+io.open(S3+"/chat.css",encoding="utf-8").read().rstrip("\n")+"\n</style>")
r("""["map", "Карта", "map"]].map(([k, l, i]) => `<button type="button" role="tab" data-s="${k}" aria-selected="${k === cur}">${stk(i)}${l}</button>`).join("");""","""["map", "Карта", "map"]].map(([k, l, i]) => `<button type="button" role="tab" data-s="${k}" aria-selected="${k === cur}">${stk(i)}${l}</button>`).join("") + `<button type="button" data-s="chat" aria-haspopup="dialog">${stk("chat")}Чат<em data-chn${CH.un ? "" : " hidden"}>${CH.un > 9 ? "9+" : CH.un || ""}</em></button>`; el.className = "s4"; chStart();""")
r("haptic(\"tap\"); const k = b.dataset.s, U = ui2St();","haptic(\"tap\"); if (b.dataset.s === \"chat\") return chOpen(); const k = b.dataset.s, U = ui2St();")
r("const applyUpdate = () => { if (updateReady && !window.__dw && !busy())","const applyUpdate = () => { if (updateReady && !window.__dw && !CH.box && !busy())")
r("  const go = (view, arg) => {\n    if (dwGo(view, arg)) return;","  const go = (view, arg) => {\n    if (CH.box && view !== \"game\") CH.off?.();\n    if (dwGo(view, arg)) return;")
r("if (window.__dw?.g && (dwBoardOff()","if (CH.box && !window.__dw) return CH.off(); if (window.__dw?.g && (dwBoardOff()")
# 22.12 Dacha Coins и Dacha World: заработок, снежки, возможности на неделю (только когда coin_my.dw)
r("  start();\n})();",io.open(S3+"/dwshop.js",encoding="utf-8").read().rstrip("\n")+"\n  start();\n})();")
r("\n</style>","\n"+io.open(S3+"/dwshop.css",encoding="utf-8").read().rstrip("\n")+"\n</style>")
r('tomato30: "30 помидоров",\n','tomato30: "30 помидоров", snow5: "5 снежков", snow15: "15 снежков", snow50: "50 снежков", perk_noads: "Без рекламы на неделю", perk_look: "Тёмный профиль на неделю",\n    veh_bike: "Велосипед", veh_scooter: "Скутер", veh_tuktuk: "Тук-тук", veh_buggy: "Багги", veh_boat: "Длиннохвостая лодка", veh_pickup: "Пикап", veh_sport: "Спорткар", veh_trol: "Тележка с ракетой", veh_tub: "Ванна на колёсах", veh_flam: "Огромный фламинго", veh_tank: "Кокосовый танк", veh_plane: "Кукурузник", veh_ufo: "Летающая тарелка", veh_jeep: "Пляжный джип", veh_van: "Минивэн", veh_bus: "Автобус Дачи", veh_limo: "Лимузин мафии", veh_banana: "Надувной банан", veh_monkey: "Обезьянка", veh_cub: "Дедушкин мопед", veh_click: "Клик", veh_osa: "Оса", veh_pcx: "ПЦХ", veh_cross: "Кроссовый байк", veh_quad: "Квадроцикл", veh_cafe: "Кафе-рейсер", veh_chop: "Чоппер", veh_samurai: "Самурай", veh_cyber: "Кибербайк", veh_jetski: "Гидроцикл", veh_swan: "Лебедь-катамаран", veh_sofa: "Диван на колёсах", veh_wc: "Унитаз с мотором", veh_golf: "Гольф-кар", veh_grab: "Мопед курьера", veh_bigbike: "Мотоцикл", veh_saleng: "Мопед с коляской", veh_songthaew: "Сонгтео", veh_w_slap: "Сланец", veh_w_broom: "Веник", veh_w_shovel: "Дачная лопата", veh_w_pan: "Сковородка", veh_w_volley: "Волейбольный мяч", veh_w_sling: "Рогатка", veh_w_blast: "Водяной бластер", veh_w_swordf: "Рыба-меч", veh_w_club: "Дубинка", veh_w_rake: "Грабли", veh_w_gloves: "Перчатки муай-тай", veh_w_brolly: "Пляжный зонт", veh_w_bat: "Бита с гвоздями", veh_w_mic: "Микрофонная стойка", veh_w_hammer: "Кувалда", veh_w_fan: "Вентилятор", veh_w_trident: "Трезубец", veh_w_katana: "Катана", veh_w_saw: "Бензопила", veh_w_neon: "Неоновая лампа", veh_w_anchor: "Якорь", veh_w_disc: "Фрисби", veh_w_pine: "Ананасовая граната", veh_w_chili: "Соус чили", veh_w_snow: "Снежкомёт", veh_w_ext: "Огнетушитель", veh_w_bow: "Арбалет", veh_w_rocket: "Салютомёт", veh_w_mini: "Кокосовый пулемёт", veh_w_axe: "Топор", veh_w_pick: "Кирка", veh_w_oar: "Весло", veh_w_spear: "Бамбуковое копьё", veh_w_coco: "Кокосомёт", veh_w_durian: "Дуриан", veh_w_guitar: "Электрогитара", veh_w_melon: "Арбузная базука", veh_w_board: "Доска для сёрфа", veh_w_gold: "Золотой сланец",\n')
r("coin.d = d; coin.loaded = true; coin.at = Date.now();","coin.d = d; coin.loaded = true; coin.at = Date.now(); coinDwApply(d);")
r("const noAds = () => isPremium(me);","const noAds = () => isPremium(me) || (!!me && dwPerks.noads.has(me.id));\n  const premLook = (p) => isPremium(p) || (!!p && dwPerks.look.has(p.id));")
r("const [{ data: ids }, { data: g }, { data: ic }, { data: lk }, { data: cf }] = await","const [{ data: ids }, { data: g }, { data: ic }, { data: lk }, { data: cf }, { data: pk }] = await")
r('coin_title.not.is.null,coin_phone.not.is.null")]);','coin_title.not.is.null,coin_phone.not.is.null"), sb.rpc("dw_perk_list")]);\n    if (Array.isArray(pk)) { dwPerks.noads.clear(); dwPerks.look.clear(); pk.forEach((x) => dwPerks[x.kind]?.add(x.id)); }')
r("applyTheme(extra?.theme || null, false, isPremium({ id }));","applyTheme(extra?.theme || null, false, premLook({ id }));")
i=s.index("const openThemeEditor = "); j=s.index("const prem = isPremium(me);",i); assert j-i<300; s=s[:j]+"const prem = premLook(me);"+s[j+len("const prem = isPremium(me);"):]
r("<li><span>Игры, ивенты, онлайн</span><b>1 XP = 1 монета</b></li>","${coinDw() ? `<li><span>Dacha World</span><b>до ${coinN(coin.d.world?.cap || 200)} в день</b></li>` : \"\"}<li><span>Игры, ивенты, онлайн</span><b>1 XP = 1 монета</b></li>")
r("""return `<div class="coin-shop">\n""","""return `<div class="coin-shop">${coinDw() ? cwCard() : ""}\n""")
r("""        <h3>Рамка на аватарку <small>""","""        ${coinDw() ? snowShop() + weekShop() : ""}<h3>Рамка на аватарку <small>""")
r(""": t.kind === "start" ? "Стартовые монеты" : t.kind""",""": t.kind === "world" ? "Dacha World" : t.kind === "start" ? "Стартовые монеты" : t.kind""")
r(""": t.kind === "buy" ? "магазин" : "";""",""": t.kind === "buy" ? (/^veh_/.test(t.item || "") ? "транспорт в Dacha World" : "магазин") : t.kind === "world" ? "заработано в игре" : "";""")
r("if (left < 0) return toast(`Не хватает ${coinN(-left)} ${coinWord(-left)}. Монеты приходят за игры, ивенты и уровни`);\n      const gift","if (left < 0) return coinShort(-left, close);\n      const gift")
r("""/^(frame|title)_/.test(k) ? " Сразу наденется, снять можно в любой момент." : ""}`""","""/^(frame|title)_/.test(k) ? " Сразу наденется, снять можно в любой момент." : k === "perk_look" ? " Включается в «Настройках», «Оформление страницы»." : ""}`""")
r("""/^tomato/.test(k) ? `Теперь у тебя ${data.tomatoes} помидоров` : `Куплено""","""/^tomato/.test(k) ? `Теперь у тебя ${data.tomatoes} помидоров` : /^snow/.test(k) ? `Теперь у тебя ${snowLeft()} ${plural(snowLeft(), "снежок", "снежка", "снежков")}` : /^perk_/.test(k) ? `Включено до ${perkDay(k.slice(5))}` : `Куплено""")
r("""if (k === "premium") { await loadPremium().catch(() => {}); renderMeBtn(); }\n""","""if (k === "premium" || /^perk_/.test(k)) { await loadPremium().catch(() => {}); renderMeBtn(); if (k !== "premium") { fillAdSlots(); $("adFoot").dataset.v = ""; adFoot(S.view); } }\n""")
r("if (b.hasAttribute(\"data-cfon\")) { close(); return fonOpen(null, \"shop\"); }","if (b.hasAttribute(\"data-dw\")) { dwOpen(b); return close(); }\n      if (b.hasAttribute(\"data-cfon\")) { close(); return fonOpen(null, \"shop\"); }")
r("""FN.on ? t("snow", "Снежок") + t(""","""FN.on ? t("snow", "Снежок", snowLeft()) + t(""")
r("""k === "cards" ? ' id="pfPcN"' : ' id="pfFonN"'""","""k === "cards" ? ' id="pfPcN"' : k === "snow" ? ' id="snowN"' : ' id="pfFonN"'""")
r("""const pokeSend = async (to, kind, from) => {\n""","""const pokeSend = async (to, kind, from) => {\n    if (kind === "snow" && !(await snowReady())) return false;\n""")
r("""if (error) { toast(fonErr(error)); return false; }\n    if (!pfFly(kind""","""if (error) { if (/no snowballs/.test(error.message)) { await loadCoins().catch(() => {}); buySnow(); } else toast(fonErr(error)); return false; }\n    if (kind === "snow") snowSpent();\n    if (!pfFly(kind""")
r("if (have < p) return toast(`Не хватает ${coinN(p - have)} ${coinWord(p - have)}. Монеты приходят за игры, ивенты и уровни`);","if (have < p) return coinShort(p - have);")
r("""${pmHide() ? "" : "Или деньгами:"}</p>\n""","""${pmHide() || coinDw() ? "" : "Или деньгами:"}</p>${coinDw() ? cwCard("pm-world") + (pmHide() ? "" : `<p class="bio-meta" style="margin:0;text-align:center">Или деньгами:</p>`) : ""}\n""")
r("""if (b.hasAttribute("data-pmmoney")) {""","""if (b.hasAttribute("data-dw")) return dwOpen(b);\n    if (b.hasAttribute("data-pmmoney")) {""")
r("DWG.g = null; window.__dw = null;","DWG.g = null; window.__dw = null; try { coinsChanged(); } catch {}")
# экран не увеличивается ни от частых нажатий, ни от двух пальцев, ни от полей ввода
r('content="width=device-width, initial-scale=1, viewport-fit=cover">','content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">\n<style>*{touch-action:pan-x pan-y}#dw button,#dw a{touch-action:pan-x pan-y!important}#dw .dw-hud,#dw .dw-hud *,#dw canvas.c3{touch-action:none!important}#dw .dw-wm,#dw .dw-wm *{touch-action:pan-y!important}</style>\n<script>(()=>{const o={passive:false,capture:true},no=(e)=>{if(e.cancelable)e.preventDefault()};for(const t of["gesturestart","gesturechange","gestureend","dblclick"])document.addEventListener(t,no,o);document.addEventListener("touchmove",(e)=>{if(e.touches.length>1||(e.scale!==undefined&&e.scale!==1))no(e)},o);document.addEventListener("wheel",(e)=>{if(e.ctrlKey)no(e)},o);const m=document.querySelector("meta[name=viewport]"),c=m.content;let w=0;window.visualViewport&&visualViewport.addEventListener("resize",()=>{if(visualViewport.scale>1.02&&!w){w=1;m.content=c+", minimum-scale=1";setTimeout(()=>{m.content=c;w=0},350)}})})()</script>')
# 24.12 розыгрыш e-foil вверху главной
r('    <div id="hubHello"></div>\n','    <div id="hubHello"></div>\n    <div id="hubGiv"></div>\n')
r("drawTreeTile().catch(() => {}); startInvites()","drawTreeTile().catch(() => {}); gvDraw().catch(() => {}); startInvites()")
# 26.12 «Дачники»: ведущие и PREMIUM сверху, только владельцу
r("    try { dxCrewBd(); } catch {}\n","    try { dxCrewBd(); } catch {}\n    try { hbDraw(); } catch {}\n")
r("crewTab === \"map\" && !!me; try { u3Seg(); } catch {}","crewTab === \"map\" && !!me; try { u3Seg(); } catch {} try { hbDraw(); } catch {}")
# 30.12 Дача-соцсеть: только владельцу
r('["map", "Карта", "map"]].map(([k, l, i]) =>','["map", "Карта", "map"]].filter(([k]) => k !== "map" || !socOn()).map(([k, l, i]) =>'); r('el.className = "s4"; chStart();','el.className = socOn() ? "s3" : "s4"; chStart();')
r("    canGrant = !!g;\n","    canGrant = !!g; try { socSync(); } catch {}\n")
r('if (view === "world") { view = "crew"; crewTab = "map"; }','if (view === "world" || (view === "crew" && crewTab === "map" && socOn())) { crewTab = socOn() ? "list" : "map"; view = socOn() ? "map" : "crew"; }')
r("  const renderHub = () => {\n","  const renderHub = () => {\n    try { socSync(); if (socOn()) { setTimeout(sqHome, 0); sqLoad(); } } catch (e) { console.warn(e); }\n")
r('view === "hub" || view === "fmplayer" || view === "tree";','view === "hub" || view === "fmplayer" || view === "tree" || view === "map" || (socOn() && ["wld", "rank", "shop"].includes(view));')
r('const T = { crew: "дачники", ...(u3On() ? {','const T = { crew: "дачники", wld: "World", ...(u3On() ? {')
# 30.12 правки после проверки: баланс, «Назад», ивент после полуночи, координаты площадок
r('    drawBalPill(); coin.open?.();\n    if (S.view === "profile" && me','    drawBalPill(); coin.open?.();\n    try { sqCoins(); if (socOn() && S.view === "rank") { (RK.t ||= {})[rkNow()] = 0; rkLoad(rkNow()).then(rkDraw).catch(() => {}); } } catch {}\n    if (S.view === "profile" && me')
r('|| window.__dw.g.back())) return; if (window.__pcBack)','|| window.__dw.g.back())) return; try { if (sqBack()) return; } catch {} if (window.__pcBack)')
r('profileFrom = S.view; profileId = arg || me?.id; }','profileFrom = S.view; profileId = arg || me?.id; SQ.bad.delete(profileId); }')
r('? "" : x.day === t ? (ms > 0 ? dxLeft(ms) : "уже идёт")','? "" : x.day === t || (ms <= 0 && socOn()) ? (ms > 0 ? dxLeft(ms) : "уже идёт")')
r('(e.weekly || e.day >= bkkToday())','(e.weekly || e.day >= addDays(bkkToday(), socOn() ? -1 : 0))')
r('sb.from("places").select("id, name, maps_url").order("name")','sb.from("places").select("id, name, maps_url, lat, lng").order("name")')
r('pl:places(id,name,maps_url)','pl:places(id,name,maps_url,lat,lng)',2)
r('sp.places.push({ id: data.id, name, maps_url: url });','sp.places.push({ id: data.id, name, maps_url: url, lat: m ? +m[1] : null, lng: m ? +m[2] : null });')
# 30.12 ивенты Дачи-соцсети: открываются страницей-афишей, создаются своим конструктором, добавка к ивентам грузится вместе с ними
r('  const evCardClick = async (e) => {\n','  const evCardClick = async (e) => {\n    if (socOn()) { const c0 = e.target.closest("[data-kind]"); if (c0 && e.target.closest("[data-wopen], .wk-faces, .wk-n")) { haptic("tap"); return evOpen({ kind: c0.dataset.kind, id: c0.dataset.id, day: c0.dataset.day }); } }\n')
r('  const renderCev = async () => {\n','  const renderCev = async () => {\n    if (socOn() && me && sb) { const id0 = ceId, d0 = ceDay; go("hub"); return evOpen({ kind: "community", id: id0, day: d0 }); }\n')
r('  const openCevCreate = (edit, kind0) => {\n','  const openCevCreate = (edit, kind0) => {\n    if (socOn()) return evMake({ edit, trip: kind0 === "trip" });\n')
r('  const renderPlans = () => { if (!u3On()) return go("online");','  const renderPlans = () => { if (!u3On()) return go("online"); if (socOn()) return evWall();')
r("  const loadCevents = () => ce.loading || (ce.loading = (async () => {\n    if (!sb || !me) return;\n","  const loadCevents = () => ce.loading || (ce.loading = (async () => {\n    if (!sb || !me) return; const xw = socOn() ? evwLoad(true).catch(() => {}) : 0;\n")
r("    ce.loaded = true;\n  })().finally(() => { ce.loading = null; }));","    await xw; ce.loaded = true;\n  })().finally(() => { ce.loading = null; }));")
# полоска «Ты онлайн» рисуется вместе с вкладками
r('    if (u3On()) try { u3Seg(); u3Badges(); } catch {}\n','    if (u3On()) try { u3Seg(); u3Badges(); } catch {}\n    if (u3On()) try { onlDraw(); onlBeat(); } catch {}\n')
# >>> wr
# 30.12 «Игры» и «Рейтинг» нового вида; прежние экраны рейтингов и «к играм» ведут на новые вкладки
_k=io.open(S+"/css_k.css",encoding="utf-8").read().rstrip("\n")
if _k not in s: r("\n</style>","\n"+_k+"\n</style>")
r('vWld: () => renderSocWorld(),','vWld: () => (socOn() ? renderGames() : renderSocWorld()),')
r('const socWorldDraw = () => { const box = $("vWld"),','const socWorldDraw = () => { if (socOn() && $("igrBar")) return gmDraw(); const box = $("vWld"),')
r('    if (dwGo(view, arg)) return;\n','    if (socOn()) try { [view, arg] = rrWay(view, arg); } catch (e) { console.warn("way", e); }\n    if (dwGo(view, arg)) return;\n')
r('if (S.view === "game") return refreshGame(); if (S.view === "hub"','if (S.view === "game") return refreshGame(); if (S.view === "wld" && socOn()) return gmLoad(); if (S.view === "hub"')
# бильярд и бункер в новом виде не предлагаем: создание, анонсы, уведомления, ведущие, личный рейтинг, проверка игр
r('...Object.keys(SPORTS).filter((k) => isSportHost(k))].filter(Boolean)','...Object.keys(SPORTS).filter((k) => isSportHost(k) && !gmHid(k))].filter(Boolean)',2)
r('${NK.map(([k, l]) => `<button type="button" data-nk=','${NK.filter(([k]) => !gmHid(k) || nKinds.includes(k)).map(([k, l]) => `<button type="button" data-nk=')
r('          ${Object.values(SPORTS).map((x) => { const on = sp.hosts.some((h) => h.sport === x.id && h.user_id === id);','          ${Object.values(SPORTS).filter((x) => !gmHid(x.id)).map((x) => { const on = sp.hosts.some((h) => h.sport === x.id && h.user_id === id);')
r('const tabs = ["mafia", ...Object.values(SPORTS).map((x) => x.id), "online"].filter((k) => k === tab || has(k));','const tabs = ["mafia", ...Object.values(SPORTS).map((x) => x.id), "online"].filter((k) => k === tab || (has(k) && !gmHid(k)));')
r('if (st && +st.games) played.push({ k: x.id,','if (st && +st.games && !gmHid(x.id)) played.push({ k: x.id,')
r('const sport = Object.keys(SPORTS).filter((k) => isSportHost(k)), maf','const sport = Object.keys(SPORTS).filter((k) => isSportHost(k) && !gmHid(k)), maf')
r('<h2>Ведущие и PREMIUM</h2>${HB.map(([k, n])','<h2>Ведущие и PREMIUM</h2>${HB.filter(([k]) => !gmHid(k)).map(([k, n])')
r('${rows.map(([k, t, d]) => `<button class="lab-row"','${rows.filter(([k]) => k !== "shron" || !socOn()).map(([k, t, d]) => `<button class="lab-row"')
r('["Пришёл на волейбол, футбол, бункерные", "+80"]','[socOn() ? "Волейбол или футбол" : "Пришёл на волейбол, футбол, бункерные", "+80"]')
# ник только в именительном: «Отправлено, Паша увидит приглашение»
r('toast(`Позвал ${personOf(opp).nick} на реванш`)','toast(socOn() ? `Отправлено, ${personOf(opp).nick} увидит приглашение на реванш` : `Позвал ${personOf(opp).nick} на реванш`)')
r('toast(`Позвал ${personOf(u).nick}. Как примет — начнёте`)','toast(socOn() ? `Отправлено, ${personOf(u).nick} увидит приглашение` : `Позвал ${personOf(u).nick}. Как примет — начнёте`)')
r('toast(planAt ? `Стол','toast(socOn() && !planAt ? (ids.length > 1 ? `Отправлено, приглашены ${ids.length} ${plural(ids.length, "человек", "человека", "человек")}` : `Отправлено, ${personOf(ids[0]).nick} увидит приглашение`) : planAt ? `Стол')
# сбор стола в новом виде — тот же лист, что и приглашение; у остальных прежний
r('const openTableSetup = async (k, pre) => {\n    if (!me) return go("auth");\n','const openTableSetup = async (k, pre) => {\n    if (!me) return go("auth");\n    if (socOn() && GM_H[k]) return gmAsk(k, pre);\n')
# <<< wr
# >>> wp
# карта и стол мафии в новом виде: рисует mafp.js, при ошибке остаётся прежний экран
r('try { if (sqBack()) return; } catch {}','try { if (sqBack() || mpBack()) return; } catch {}')
r('  const renderCard = () => {\n','  const renderCard = () => {\n    if (mpCard()) return;\n')
r('    const ps = S.notes.players || [], box = $("players");\n','    if (mpNotes()) return;\n    const ps = S.notes.players || [], box = $("players");\n')
# ночной ход: имена целиком, места без нулей, роль не подписана
r('<small>Ночь ${r}, ${esc(s.role_name)}</small>','<small>Ночь ${r}${socOn() ? "" : `, ${esc(s.role_name)}`}</small>')
r('<small>${esc(x.name || "")}</small>${x.seat === s.seat','${socOn() ? mpNm(x.name, "small") : `<small>${esc(x.name || "")}</small>`}${x.seat === s.seat')
r('return t ? `${pad(n)} ${t.name}` : pad(n); };','return t ? `${socOn() ? n : pad(n)} ${t.name}` : pad(n); };')
r('<div class="nx-g">${L.map','<div class="nx-g${socOn() && L.some((x) => mpW(x.name) > 13) ? " w3" : ""}">${L.map')
# всплывающие плашки мафии: короче и без точек
r('title: "Тебе пришла карта", sub: "Мафия · открой и посмотри свою роль"','title: "Тебе пришла карта", sub: socOn() ? "Открой, пока никто не смотрит" : "Мафия · открой и посмотри свою роль"')
r('sub: "Мафия · открой и посмотри"','sub: socOn() ? "Открой и посмотри" : "Мафия · открой и посмотри"')
r('sub: `Мафия · ${NX_T[nxKinds(s)[0]][0].toLowerCase()}`','sub: socOn() ? "Выбери игрока" : `Мафия · ${NX_T[nxKinds(s)[0]][0].toLowerCase()}`')
# <<< wp
# >>> wo
r('  const drawHomeEvent = () => {\n','  const drawHomeEvent = () => {\n    if (socOn() && moTry("vHome", moHome)) return;\n')
r('    if (u3On()) return u3Pick(t, signed);\n','    if (socOn() && moTry("vPick", (s) => moPick(s, t, signed))) return;\n    if (u3On()) return u3Pick(t, signed);\n')
r('  const openSeating = () => {\n','  const openSeating = () => {\n    if (moSeatOn()) return;\n')
r('    $("nVal").textContent = n;\n','    if (socOn() && moTry("vCount", moCount)) return;\n    $("nVal").textContent = n;\n')
r('    if (!c) return setPhase(online() ? "pick" : "count");\n','    if (!c) return setPhase(online() ? "pick" : "count");\n    if (socOn() && moTry("vRoles", moRoles)) { $("toDeal").disabled = used() > n; return renderPromoBox(); }\n')
r('    const gid = S.on.gameId;\n    $("liveSeats").innerHTML =','    const gid = S.on.gameId;\n    if (socOn() && !(live.game?.id === gid && live.seats.length)) moTry("vLive", (s) => moWait(s));\n    $("liveSeats").innerHTML =')
r('      live.retry = (live.retry || 0) + 1;\n','      if (socOn() && !(live.game?.id === gid && live.seats.length)) moTry("vLive", (s) => moWait(s, true));\n      live.retry = (live.retry || 0) + 1;\n')
r('    const box = $("console"); if (!box || !live.game) return;\n','    const box = $("console"); if (!box || !live.game) return;\n    if (socOn() && moTry("vLive", moLive)) return;\n')
r('    const x = seatBy(n); if (!x) return; const out = x.alive === false;\n','    const x = seatBy(n); if (!x) return; if (moPlayer(x)) return; const out = x.alive === false;\n')
r('      return choose({ eyebrow: `Итог ночи ${g.round}`','      return (b.dataset.yes && socOn() ? (q) => q.options[0].run() : choose)({ eyebrow: `Итог ночи ${g.round}`')
r('    const hasSolo = live.seats.some((s) => s.team === "solo");\n','    if (moFinish()) return;\n    const hasSolo = live.seats.some((s) => s.team === "solo");\n')
r('forgetGame(gid); go("host"); toast(msg);\n','forgetGame(gid); go("host"); if (!moEnd(patch, msg)) toast(msg);\n')
r('  const showGuestCard = (s) => {\n','  const showGuestCard = (s) => {\n    if (moGuest(s)) return;\n')
r('L.map((p) => pkTile(p, `data-to="${p.id}"`, signed.has(p.id) ? "записан" : "")).join("")','L.map((p) => (socOn() ? pTile(p, { attr: `data-to="${p.id}"`, sub: signed.has(p.id) ? "Есть запись" : "" }) : pkTile(p, `data-to="${p.id}"`, signed.has(p.id) ? "записан" : ""))).join("")')
r('<div class="eyebrow">Замена · место ${pad(s.seat)}</div>','<div class="eyebrow">${socOn() ? `Место ${s.seat}, сейчас ${esc(seatName(s))}` : `Замена · место ${pad(s.seat)}`}</div>')
r('<h2 class="h1">Кто сядет вместо ${esc(seatName(s))}?</h2>','<h2 class="h1">${socOn() ? "Кто сядет сюда?" : `Кто сядет вместо ${esc(seatName(s))}?`}</h2>')
r('<p class="lead">Карта на месте останется та же. Новому игроку она придёт в «Дачу», у ${esc(seatName(s))} пропадёт.</p>','<p class="lead">${socOn() ? "Карта останется та же и придёт новому игроку" : `Карта на месте останется та же. Новому игроку она придёт в «Дачу», у ${esc(seatName(s))} пропадёт.`}</p>')
r('placeholder="или имя гостя" aria-label','placeholder="${socOn() ? "Имя гостя" : "или имя гостя"}" aria-label')
r('    if (!total) return setPhase("roles");\n','    if (!total) return setPhase("roles");\n    if (socOn() && moTry("vDeal", moDeal)) return;\n')
r('    const d = S.host.deal;\n    $("doneTitle")','    const d = S.host.deal;\n    if (socOn() && moTry("vDone", moDone)) return;\n    $("doneTitle")')
r('`Время вышло · ${label()}` : T.paused ? `Пауза · ${label()}`','`Время вышло${socOn() ? ", " : " · "}${label()}` : T.paused ? `Пауза${socOn() ? ", " : " · "}${label()}`')
# <<< wo
# >>> wq
# 30.12 страничка дачника и список всех дачников нового вида
r('    if (socOn()) try { [view, arg] = rrWay(view, arg); }','    if (socOn()) try { if (pplWay(view)) return; } catch (e) { console.warn("ppl", e); }\n    if (socOn()) try { [view, arg] = rrWay(view, arg); }')
r('    if (!sb || !me) return;\n    const [{ data: stats }, , { data: sstats }','    if (!sb || !me) return; if (socOn()) try { document.querySelector("#vProfile .prof-card").classList.remove("is-locked"); prfDraw(id); if (id !== me.id) $("u3Me")?.remove(); } catch (e) { console.warn("prf", e); }\n    const [{ data: stats }, , { data: sstats }')
r('const ava = document.querySelector("#profHead .ph-top .ava.lg"), host = document.querySelector("#profHead .ph-top");','const ava = socOn() ? document.querySelector("#sqPage .pp-av :is(.prem, .ava)") : document.querySelector("#profHead .ph-top .ava.lg"), host = socOn() ? document.querySelector("#sqPage .pp-av") : document.querySelector("#profHead .ph-top");')
r('b2.onclick = () => openCoinAdmin(id, d, () => drawProfBal(id, isMe));','b2.onclick = () => openCoinAdmin(id, d, () => drawProfBal(id, isMe)); if (socOn()) { PRF.bal = { id, n: d.balance }; prfAgain(id); }')
r('$("vProfile").classList.toggle("th-dark", dark);','$("vProfile").classList.toggle("th-dark", dark && !socOn());')
r('function setPdark(on) { // hoisted: go() may run before this line\n','function setPdark(on) { // hoisted: go() may run before this line\n    if (document.documentElement.classList.contains("soc")) { thProf(on); on = false; }\n')
r('(socOn() && ["wld", "rank", "shop"].includes(view));','(socOn() && ["wld", "rank", "shop", "profile"].includes(view));')
# два вызова подряд больше не открывают один канал дважды
r('    await loadInvites(); drawHubInvites();\n    const upsert','    await loadInvites(); drawHubInvites(); if (INV.chan) return;\n    const upsert')
# тёмная тема
r('\n</style>\n</head>','\n</style>\n'+io.open(S+"/thm_head.html",encoding="utf-8").read()+'</head>')
i0=s.index('<style>\n'); s=s[:i0]+'<style id="mainCss">\n'+s[i0+8:]
r('$("vProfile").classList.toggle("th-dark", dark && !socOn());','$("vProfile").classList.toggle("th-dark", dark && !socOn() && !dachaThm.want());')
r('    setPdark(dark && S.view === "profile");\n','    setPdark(dark && S.view === "profile" && (socOn() || !dachaThm.want()));\n')
r('      <h3>Мой профиль</h3><div class="u2-set-list">${rows.map','      <h3>Тема</h3><div class="thm-s" role="radiogroup" aria-label="Тема приложения">${[["auto", inTG ? "Как в Telegram" : "Как в телефоне"], ["light", "Светлая"], ["dark", "Тёмная"]].map(([k, t]) => `<button type="button" role="radio" data-thm="${k}" aria-checked="${dachaThm.mode() === k}"><i class="${k}"></i>${t}</button>`).join("")}</div>\n      <h3>Мой профиль</h3><div class="u2-set-list">${rows.map')
r('      const b0 = e.target.closest("[data-us]"); if (!b0) return; const k = b0.dataset.us; haptic("tap");\n','      const tb = e.target.closest("[data-thm]"); if (tb) { haptic("tap"); dachaThm.set(tb.dataset.thm); sh.querySelectorAll("[data-thm]").forEach((x) => x.setAttribute("aria-checked", x === tb)); return; }\n      const b0 = e.target.closest("[data-us]"); if (!b0) return; const k = b0.dataset.us; haptic("tap");\n')
# <<< wq
# >>> wt 30.12: уровень дачника вместо прежнего окна, подаренные вещи в истории монет, наклейки-картинки на обложке
r('async function ui2LvlInfo(uid) {','async function ui2LvlInfo(uid) { if (socOn()) return lvSheet(uid);')
r('if (!r || !me || r.user_id !== me.id || !(r.amount > 0) || !COIN_IN.includes(r.kind)) return;','const gift = r?.kind === "gift_in" && !+r.amount && r.item; if (!r || !me || r.user_id !== me.id || !(r.amount > 0 || gift) || !COIN_IN.includes(r.kind)) return;')
r('const title = `+${n} ${w}`;\n','const title = gift ? `Подарок: ${coinThing(r.item)}` : `+${n} ${w}`;\n')
r('`${from.nick} ${live ? "перевёл" : "перевёл тебе, пока тебя не было"}${r.note ? ` · «${r.note}»` : ""}`','`От дачника ${from.nick}${r.note ? `: «${r.note}»` : ""}`')
r('.select("id, user_id, amount, kind, peer_id, note, created_at").eq("user_id", me.id).in("kind", COIN_IN).gt("amount", 0)','.select("id, user_id, amount, kind, peer_id, item, note, created_at").eq("user_id", me.id).in("kind", COIN_IN).or("amount.gt.0,item.not.is.null")')
r('{ kind: "coin", title: `+${coinN(sum)} ${coinWord(sum)}`, life: 7000 }','{ kind: "coin", title: sum ? `+${coinN(sum)} ${coinWord(sum)}` : "Тебе подарки", life: 7000 }')
r('const coinItem = (k) => COIN_NAME[k] || k || "";','const coinItem = (k) => COIN_NAME[k] || k || "", coinThing = (k) => { try { return sqhName(k); } catch { return coinItem(k); } };')
r('const title = t.kind === "gift_in" ? `Подарок · ${who}` : t.kind === "gift_out" ? `Перевод · ${who}`','const thing0 = !+t.amount && t.item && /^gift_/.test(t.kind), title = thing0 ? `${coinThing(t.item)}, ${t.kind === "gift_in" ? "подарок от" : "подарок для"} ${who}` : t.kind === "gift_in" ? `Подарок · ${who}` : t.kind === "gift_out" ? `Перевод · ${who}`')
r('<span class="tx-amt ${t.amount < 0 ? "neg" : "pos"}">${t.amount > 0 ? "+" : "−"}${coinN(Math.abs(t.amount))}</span></div>`;\n    };\n    const histHTML','${thing0 ? "" : `<span class="tx-amt ${t.amount < 0 ? "neg" : "pos"}">${t.amount > 0 ? "+" : "−"}${coinN(Math.abs(t.amount))}</span>`}</div>`;\n    };\n    const histHTML')
r('--s:${+x.s || 1}">${esc(x.e)}${editing','--s:${+x.s || 1}">${prfSt(x)}${editing')
# пропущенные даты еженедельного ивента не показываются нигде: ни в календаре, ни в афише
r('const ceNext = (e, from = bkkToday()) => { if (!e.weekly) return e.day; let d = e.day; while (d < from) d = addDays(d, 7); return d; };','const ceNext = (e, from = bkkToday()) => { if (!e.weekly) return e.day; let d = e.day; while (d < from || e.skip?.includes(d)) d = addDays(d, 7); return d; };')
r('while (d >= from && d <= to) { out.push(d); if (!e.weekly) break; d = addDays(d, 7); } return out; };','while (d >= from && d <= to) { if (!e.weekly || !e.skip?.includes(d)) out.push(d); if (!e.weekly) break; d = addDays(d, 7); } return out; };')
# экран ведущего волейбола и футбола в новом виде (hst.js); не нарисовался — остаётся прежний
r('const org = sp.mode === "org", rate = sp.mode === "rate", lst = sp.mode === "list";','const org = sp.mode === "org", rate = sp.mode === "rate", lst = sp.mode === "list"; { const nw = org && socOn() && !X.auto; $("vSport").classList.toggle("mo", nw); if (nw) $("topbar").hidden = true; }')
r('const box = $("soDay"); if (!box || sp.mode !== "org") return;\n','const box = $("soDay"); if (!box || sp.mode !== "org") return; if (hsOrg()) return;\n')
r('  const drawSportNew = () => {\n','  const drawSportNew = () => {\n    if (sp.mode === "org" && hsSer()) return;\n')
# кнопка из сообщения «Не состоится» открывает афишу
r('if (deep === "fm") startView = "fm";','if (deep === "fm") startView = "fm"; if (deep === "plans") startView = "plans";')
# анонс игры в новом виде: то же окно, что у простого анонса, с афишей и готовым текстом
r('const openAnnounce = (preset, presetDay) => {\n    if (!isAnyHost()) return;','const openAnnounce = (preset, presetDay, presetId) => {\n    if (!isAnyHost()) return; if (preset && socOn() && hsCan(preset)) { const x = hsAnnX(preset, presetDay, presetId); return x ? openNews(x) : evMake({ game: { kind: preset }, day: presetDay }); }')
r('const openNews = () => {\n    if (!canGrant) return;','const openNews = (gx) => {\n    if (gx ? !hsCan(gx.kind) : !canGrant) return; const GK = gx ? gx.kind : "news", DR = gx ? `${NW_DRAFT}.${gx.e.id}` : NW_DRAFT;')
r('<div class="nw-h"><h2 class="h2">Новый анонс</h2><small>Придёт всем дачникам в бот и в группу DACHA</small>${stk("horn")}</div>','${gx ? hsAnnH(gx) : `<div class="nw-h"><h2 class="h2">Новый анонс</h2><small>Придёт всем дачникам в бот и в группу DACHA</small>${stk("horn")}</div>`}')
r('<span>Добавить картинку или видео</span></button></div>\n      <input type="file" id="nwFile"','<span>Добавить картинку или видео</span></button>${gx ? `<p class="nw-nt">Под анонсом будет кнопка «Я буду»</p>` : ""}</div>\n      <input type="file" id="nwFile"')
r('try { ta.value = localStorage.getItem(NW_DRAFT) || ""; } catch {}','try { ta.value = localStorage.getItem(DR) || ""; } catch {} if (gx && !ta.value) ta.value = hsAnnT(gx);')
r('try { localStorage.setItem(NW_DRAFT, ta.value); } catch {}','try { localStorage.setItem(DR, ta.value); } catch {}')
r('try { localStorage.removeItem(NW_DRAFT); } catch {}','try { localStorage.removeItem(DR); } catch {}')
r('body: { action: "broadcast", game: "news", text,','body: { action: "broadcast", game: GK, ...(gx ? { event_id: gx.e.id, button: true } : {}), text,')
r('body: { action: "announce_list", game: "all" } }); list = data?.list || []; } catch { list = []; } drawSent(); };\n    const send','body: { action: "announce_list", game: gx ? GK : "all" } }); list = data?.list || []; } catch { list = []; } drawSent(); };\n    const send')
r('text: "Анонс придёт каждому в бот и появится в группе DACHA.", ok: "Отправить", onOk: () => send(false) });','text: canGrant ? "Анонс придёт каждому в бот и появится в группе DACHA." : "Анонс придёт каждому в бот.", ok: "Отправить", onOk: () => send(false) });')
# «Уведомления», «Запросы» и приглашение в новом виде (nfq.js)
r('const drawInbox = () => {\n','const drawInbox = () => {\n    if (nqInbox()) return;\n')
r('const renderReq = async () => {\n    const box = $("reqBody");\n','const renderReq = async () => {\n    if (socOn() && sb && me && canGrant) return nqReq(); const box = $("reqBody");\n')
r('return inv + games + FN.unread + DM.threads','return inv + games + (socOn() ? nqN() : FN.unread) + DM.threads')
r('const drawBell = () => { const b = $("bellN");','const drawBell = () => { nqBell(); const b = $("bellN");')
r('REQN = count; try { drawMakeBtn(); u3Badges(); u3Refresh(); } catch {}','REQN = count; try { drawMakeBtn(); u3Badges(); u3Refresh(); drawBell(); if (S.view === "inbox") nqInbox(); } catch {}')
r('const invWhat = (w) => ','const invWhat = (w) => socOn() ? nqWhat(w) : ')
r('const x = INV.list.find((y) => y.id === id); if (!x) return;\n    const mine','const x = INV.list.find((y) => y.id === id); if (!x) return; if (socOn()) return nqInvite(x);\n    const mine')
r('    if (cb) {\n      cb.disabled = true;\n','    if (cb) {\n      if (cb.dataset.ok !== "1" && socOn() && !cb._sure) return sheet({ eyebrow: "Запрос", title: "Отклонить ивент?", text: "В афишу он не попадёт.", ok: "Отклонить", okClass: "red", onOk: () => { cb._sure = 1; cb.click(); } });\n      cb.disabled = true;\n')
r('const run = async () => {\n      const { error } = await decideReq(b.dataset.rq, ok);\n      if (error) return toast(','const run = async () => {\n      if (b.disabled) return; b.disabled = true; const { error } = await decideReq(b.dataset.rq, ok);\n      if (error) b.disabled = false; if (error) return toast(')
r('const pickPerson = ({ title, sub = "", exclude = [], onPick }) => {\n','const pickPerson = ({ title, sub = "", exclude = [], onPick }) => { if (socOn()) return ppPick({ title, sub, exclude, onPick });\n')
# «Ты онлайн» — единственный выключатель показа на карте: старый маячок в новом виде сам не шлёт место и не зовёт включить себя
r('const autoHere = async () => {\n    if (!sb || !me || document.hidden) return;','const autoHere = async () => {\n    if (socOn()) return clearInterval(autoHere.t); if (!sb || !me || document.hidden) return;')
r('const geoInvite = async (tries = 0) => {\n    if (!sb || !me || geoInvite.done','const geoInvite = async (tries = 0) => {\n    if (!sb || !me || socOn() || geoInvite.done')
# обёртка PREMIUM была квадратной: рамка вокруг лица рисовалась квадратом. Теперь круг везде, во всех списках лиц
r('.prem { position: relative; display: inline-flex; flex: none; overflow: visible !important; }','.prem { position: relative; display: inline-flex; flex: none; overflow: visible !important; border-radius: 50%; }')
# 30.12 Новый год: ивент и прежняя афиша виллы это один список, «Я буду» сразу открывает программу и билеты (nye.js)
r('haptic("tap"); toast(on ? "Записал тебя ✓" : "Запись отменена");\n    await loadCevents(); return true;','haptic("tap"); const ny = nyeIs(e); if (!ny || !on) toast(on ? "Записал тебя ✓" : "Запись отменена"); if (ny && on) nyeSheet(true);\n    await loadCevents(); if (ny) nyGoLoad(true).catch(() => {}); return true;')
r('const nyGoDraw = () => { const b = $("nyGo"); if (b) b.innerHTML = nyGoHTML(); };','const nyGoDraw = () => document.querySelectorAll("#nyGo, [data-nygo]").forEach((b) => { b.innerHTML = nyGoHTML(); });')
r('if (pr) { v.remove(); haptic("tap"); go("profile", pr.dataset.prof); }\n    });\n    document.body.append(v);\n  };\n  const nyList','if (pr) { v.remove(); document.querySelectorAll(".nye-v, .veil.evo").forEach((q) => q.remove()); haptic("tap"); go("profile", pr.dataset.prof); }\n    });\n    document.body.append(v);\n  };\n  const nyList')
r('      await nyGoLoad(true);\n      if (join)','      await nyGoLoad(true); loadCevents().then(() => { if (S.view === "hub") drawWeek(); u3Refresh(); }).catch(() => {});\n      if (join)')
r('if (Date.now() > NY_END) { box.innerHTML = ""; box.dataset.h = ""; return; }\n    if (box.dataset.h !== "ny")','if (Date.now() > NY_END || nyeTop()) { box.innerHTML = ""; box.dataset.h = ""; return; }\n    if (box.dataset.h !== "ny")')
r('  const weekCard = (x) => {\n    if (u3On()) return u3Post(x);','  const weekCard = (x) => {\n    if (nyeIs(x.e)) return `<div data-nyslot></div>`;\n    if (u3On()) return u3Post(x);')
r('      u3Put($("weekList"), wkH);','      u3Put($("weekList"), wkH); nyeSlot();')
r('const free = (x) => top.today || !x0 || x.e.id !== x0.e.id || x.day !== x0.day;','const free = (x) => !nyeIs(x.e) && (top.today || !x0 || x.e.id !== x0.e.id || x.day !== x0.day);')
r('  const evCardClick = async (e) => {\n','  const evCardClick = async (e) => {\n    { const ny = e.target.closest(".ny"); if (ny) return nyClick(e, ny); }\n')
r('u3Acts("community", e, { join: "data-cejoin", leave: "data-leave", mine: going, day: ceDay })}</div>','u3Acts("community", e, { join: "data-cejoin", leave: "data-leave", mine: going, day: ceDay })}${ok && nyeIs(e) ? nyeBtn() : ""}</div>')
r('<div class="u3-pi">${placeChip(e)}<span>${+e.price ? `${e.price} ฿` : "бесплатно"}</span></div>${e.description ?','<div class="u3-pi">${placeChip(e)}<span>${+e.price ? `${e.price} ฿` : nyeIs(e) ? "билеты от 6 000 ฿" : "бесплатно"}</span></div>${e.description ?')
r('const c = document.querySelector("#hubPoster .ny");','const c = socOn() ? nyeSheet() : document.querySelector("#hubPoster .ny, #weekList .ny");')
r('<span class="ny-k">Дача · 31 декабря · Пхукет</span>\n        <h2 class="ny-h"><span>Новый год</span> <span>на Пхукете</span></h2>','<span class="ny-k">31 декабря, 20:00, вилла на Пхукете</span>\n        <h2 class="ny-h"><span>Новый год</span> <span>на Даче</span></h2>')
r('aria-label="Новый год на Пхукете, ALL STARS"','aria-label="Новый год на Даче"')
# <<< wt
# 30.12 вечер: новая Дача у всех (слово владельца). Флажок в базе главный: so_on() = false возвращает прежний вид
r('{ data: cf }, { data: pk }] = await','{ data: cf }, { data: pk }, { data: so }] = await')
r('sb.rpc("dw_perk_list")]);','sb.rpc("dw_perk_list"), sb.rpc("so_on")]);')
r('canGrant = !!g; try { socSync(); } catch {}','canGrant = !!g; try { socGate(so); socSync(); } catch {}')
r('      if (dxGet("dachaSeen", 0) === DX_SEEN) return;','      if (socOn()) return socFirst();\n      if (dxGet("dachaSeen", 0) === DX_SEEN) return;')
r('    if (me.created_at && Date.now() - Date.parse(me.created_at) < 10 * 864e5) return howItWorks(true);','    const fresh10 = me.created_at && Date.now() - Date.parse(me.created_at) < 10 * 864e5; if (socOn()) return fresh10 ? socHi() : undefined; if (fresh10) return howItWorks(true);')
# 31.12 Дананг: красный виден с первой секунды, полоса Telegram перекрашивается вместе с дачей
r('.classList.add("win");\n  } catch {}','.classList.add("win");\n    if (localStorage.getItem("dachaTint") === "danang") { document.documentElement.classList.add("dn"); document.documentElement.dataset.dc = "danang"; }\n  } catch {}')
r('attributeFilter: ["data-v", "data-g", "data-s"]','attributeFilter: ["data-v", "data-g", "data-s", "data-dc"]')
r("* .11) > 90 ? D : c",'* .11) > 90 ? (R.classList.contains("dn") ? "#3B1218" : D) : c')
io.open(R+"/index.html","w",encoding="utf-8",newline="\n").write(s); print("ok",len(s))
# 01.01.2027 ёлка желаний и Новый год убраны навсегда
import subprocess,sys; subprocess.run([sys.executable,"-X","utf8",R+"/исходники карт/ui3/src/ny_off.py",R+"/index.html"],check=True)

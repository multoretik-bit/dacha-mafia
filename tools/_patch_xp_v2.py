# 21.11: XP пересобран (supabase/xp_v2.sql): окно «из чего уровень» считает по dacha_xp_parts,
# владелец выдаёт XP в настройках дачника, онлайн-игры показывают свои новые (в 5 раз меньшие) XP.
import io, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "index.html"
s = io.open(p, encoding="utf-8").read()
n0 = s.count("\n")

def rep(a, b, n=1):
    global s
    c = s.count(a)
    assert c == n, (c, a[:100])
    s = s.replace(a, b)

# ---------- «из чего мой уровень» ----------
i = s.index('    let xp = 0, ss = []; try { const [a, b] = await Promise.all([sb.rpc("dacha_xp", { u: uid })')
j = s.index('      <button class="u2-btn" type="button" data-close>Понятно</button>`;', i)
NEW = r'''    let P = null; try { const [a] = await Promise.all([sb.rpc("dacha_xp_parts", { u: uid }), people.length ? null : loadPeople()]); P = a.error ? null : a.data; } catch {}
    if (!v.isConnected) return;
    const n = (x) => +x || 0, pl = (k, a, b, c) => `${k} ${plural(k, a, b, c)}`, xp = n(P?.total), L = wLevel(xp);
    const m = P?.mafia || {}, s2 = P?.sport || {}, bk = P?.bunker || {}, ev = P?.events || {}, mult = n(P?.mult) || 1, visits = n(P?.visits);
    const off = (t, d, x, c) => [t, d.filter(Boolean).join(" · "), Math.round(n(x) * mult), c];
    const parts = P ? [
      off("Мафия вживую", [pl(n(m.n), "игра", "игры", "игр"), n(m.w) && pl(n(m.w), "победа", "победы", "побед"), n(m.h) && `${n(m.h)} вёл`], m.xp, "#E3263A"),
      off("Волейбол, футбол, бункерные", [pl(n(s2.n), "игра", "игры", "игр"), n(s2.w) && pl(n(s2.w), "победа", "победы", "побед"), n(s2.h) && `${pl(n(s2.h), "дату", "даты", "дат")} вёл`], s2.xp, "#F27A1A"),
      off("Бункерные за столом", [n(bk.n) && pl(n(bk.n), "игра", "игры", "игр"), n(bk.h) && `${n(bk.h)} вёл`], bk.xp, "#8A6A12"),
      off("Ивенты дачников", [n(ev.n) && `пришёл ${pl(n(ev.n), "раз", "раза", "раз")}`, n(ev.h) && `устроил ${pl(n(ev.h), "раз", "раза", "раз")}`], ev.xp, "#14903F"),
      ["Стаж на даче", P.since ? `с ${new Date(P.since + "T12:00").toLocaleDateString("ru-RU", { day: "numeric", month: "long", year: "numeric" })} · 2 XP в день` : "", n(P.tenure), "#0B1B4D"],
      ["Для дачи", [n(P.ann?.n) && pl(n(P.ann.n), "анонс", "анонса", "анонсов"), n(P.inv?.n) && `${n(P.inv.n)} ${plural(n(P.inv.n), "приглашение приняли", "приглашения приняли", "приглашений приняли")}`].filter(Boolean).join(" · "), n(P.ann?.xp) + n(P.inv?.xp), "#5B3FD6"],
      ["Онлайн-игры и карта", "настольные игры, уход за персонажем", n(P.online), "#0A3BFF"],
      ...(P.support != null ? [["Поддержка дачи", "премиум, пополнения, помидоры", n(P.support), "#C9A227"], ["Подарок", "XP от владельца", n(P.bonus), "#E5243B"]] : [["Поддержка и подарки", "", n(P.extra), "#C9A227"]]),
    ].filter((x) => x[2] > 0) : [];
    const max = Math.max(1, ...parts.map((x) => x[2]));
    const nextT = visits < 10 ? [10, "×1,2"] : visits < 25 ? [25, "×1,35"] : visits < 50 ? [50, "×1,5"] : null;
    const multCard = P ? `<div class="u2-lv-mult"><b>${mult > 1 ? `Постоянный дачник · ×${String(mult).replace(".", ",")}` : "Живые встречи"}</b><small>${pl(visits, "день", "дня", "дней")} на даче вживую${nextT ? ` · ещё ${pl(nextT[0] - visits, "день", "дня", "дней")} — и все живые встречи ${nextT[1]}` : " — максимальный множитель"}</small></div>` : "";
    v.firstElementChild.innerHTML = `<div class="u2-lv-top"><span class="u2r-mav big">${avaP({ ...who, id: uid })}<b>${L.lvl}</b></span><div><b>${L.lvl} уровень дачника</b><small>${L.xp} XP · до ${L.lvl + 1}-го ещё ${L.left}</small></div></div>
      <div class="u2-lv-bar"><i style="width:${L.pct}%"></i></div>
      ${multCard}
      <h3>Из чего он сложился</h3>
      <div class="u2-lv-parts">${!P ? `<p class="u2-lv-none">Не получилось посчитать — открой ещё раз.</p>` : parts.length ? parts.map(([t, d, k, c]) => `<div class="u2-lv-p"><span><b>${t}</b>${d ? `<small>${d}</small>` : ""}</span><em>${k} XP</em><i><u style="width:${Math.max(4, Math.round((k / max) * 100))}%;background:${c}"></u></i></div>`).join("") : `<p class="u2-lv-none">Пока пусто — приходи на первую игру вживую.</p>`}</div>
      <h3>Как растёт уровень</h3>
      <p class="u2-lv-note">Больше всего — за живые встречи. Чем чаще приходишь, тем дороже каждая: 10 дней на даче — ×1,2, 25 — ×1,35, 50 — ×1,5.</p>
      <div class="u2-lv-rules">${[["Сыграл в мафию", "+30"], ["Победа в мафии", "+10"], ["Провёл игру в мафию", "+50"], ["Пришёл на волейбол, футбол, бункерные", "+80"], ["Победа в спорте", "+10"], ["Вёл дату спорта", "+150"], ["Сходил на ивент дачников", "+60"], ["Устроил ивент — и люди пришли", "+120"], ["Отправил анонс", "+30"], ["Каждый день с первой встречи", "+2"], ["Приглашение приняли", "+5"], ["Победа в онлайн-игре", "до +8"], ["Месяц PREMIUM", "+100"]].map(([t, k]) => `<div><span>${t}</span><b>${k}</b></div>`).join("")}</div>
'''
s = s[:i] + NEW + s[j:]
rep("""  // «из чего мой уровень»: the same numbers the server adds up (dacha_xp)""", """  // «из чего мой уровень»: the parts the server adds up (dacha_xp_parts, supabase/xp_v2.sql)""")
rep(""".u2-lv-rules { display: grid;""", """.u2-lv-mult { margin: 14px 0 2px; padding: 12px 14px; border-radius: 16px; background: #EEF2FF; } .u2-lv-mult b { display: block; font: 800 14.500px/1.25 var(--f-display); color: #0A3BFF; } .u2-lv-mult small { display: block; margin-top: 3px; font: 600 12.500px/1.35 var(--f-body); color: var(--muted); }
.u2-lv-note { margin: -4px 0 10px; font: 600 13px/1.4 var(--f-body); color: var(--muted); }
.u2-lv-rules { display: grid;""")

# ---------- владелец выдаёт XP ----------
rep("""        <div class="tmg-own"><input class="field" id="tmN" type="number" inputmode="numeric" min="1" max="1000" placeholder="сколько" aria-label="Сколько помидоров"><button class="pill sm" type="button" data-tmg="give">выдать</button><button class="pill sm ghost" type="button" data-tmg="take">забрать</button></div>
      </div></div></div>""", """        <div class="tmg-own"><input class="field" id="tmN" type="number" inputmode="numeric" min="1" max="1000" placeholder="сколько" aria-label="Сколько помидоров"><button class="pill sm" type="button" data-tmg="give">выдать</button><button class="pill sm ghost" type="button" data-tmg="take">забрать</button></div>
      </div></div></div>
      <div class="ticket xp-grant" style="width:100%"><div class="ticket-in"><div class="t-body">
        <div class="eyebrow">XP · выдаёшь ты</div>
        <h2 class="h2">Подарено XP: <b id="xpHas">…</b></h2>
        <div class="tmg-q"><button type="button" data-xpg="50">+50</button><button type="button" data-xpg="100">+100</button><button type="button" data-xpg="250">+250</button><button type="button" data-xpg="500">+500</button></div>
        <div class="tmg-own"><input class="field" id="xpN" type="number" inputmode="numeric" min="1" max="100000" placeholder="сколько" aria-label="Сколько XP"><button class="pill sm" type="button" data-xpg="give">выдать</button><button class="pill sm ghost" type="button" data-xpg="take">забрать</button></div>
      </div></div></div>""")
rep("""    if (canGrant && $("tmHas")) sb.rpc("give_tomatoes", { u: id, n: 0 }).then(({ data, error }) => { const el = $("tmHas"); if (el && !error) el.textContent = data; });""",
    """    if (canGrant && $("tmHas")) sb.rpc("give_tomatoes", { u: id, n: 0 }).then(({ data, error }) => { const el = $("tmHas"); if (el && !error) el.textContent = data; });
    if (canGrant && $("xpHas")) sb.rpc("give_xp", { u: id, n: 0 }).then(({ data, error }) => { const el = $("xpHas"); if (el) el.textContent = error ? "—" : data; });""")
rep("""      const pb = e.target.closest("[data-prem]");
      if (pb && canGrant) {""", """      const xq = e.target.closest("[data-xpg]");
      if (xq && canGrant) {
        let n = xq.dataset.xpg;
        if (n === "give" || n === "take") { const v = Math.floor(+($("xpN")?.value || 0)); if (!(v >= 1 && v <= 100000)) return toast("Впиши, сколько XP: от 1 до 100 000"); n = n === "take" ? -v : v; } else n = +n;
        xq.disabled = true; const { data, error } = await sb.rpc("give_xp", { u: id, n }); xq.disabled = false;
        if (error) return toast("Не получилось: " + humanErr(error));
        haptic("card"); if ($("xpHas")) $("xpHas").textContent = data; if ($("xpN")) $("xpN").value = "";
        try { drawProfLevel(id); } catch {}
        return toast(n > 0 ? `${isMe ? "Себе" : row.nick}: +${n} XP` : `Забрал XP — подарено теперь ${data}`);
      }
      const pb = e.target.closest("[data-prem]");
      if (pb && canGrant) {""")
rep(""".tm-grant .t-body { gap: 10px; } .tm-grant .h2 b { color: #E5243B; }""", """.tm-grant .t-body { gap: 10px; } .tm-grant .h2 b { color: #E5243B; }
.xp-grant .t-body { gap: 10px; } .xp-grant .h2 b { color: #0A3BFF; }""")
rep("""      : el.classList.contains("tm-grant") ? ["tmgrant", "tomato", "Выдать помидоры", "себе или любому дачнику"]""",
    """      : el.classList.contains("tm-grant") ? ["tmgrant", "tomato", "Выдать помидоры", "себе или любому дачнику"]
      : el.classList.contains("xp-grant") ? ["xpgrant", "star", "Выдать XP", "себе или любому дачнику"]""")
rep("""    more: '<circle cx="6" cy="12" r="1.300"/>""", """    star: '<path d="m12 3.500 2.600 5.300 5.900.900-4.250 4.100 1 5.800L12 16.900l-5.250 2.700 1-5.800L3.500 9.700l5.900-.900z"/>',
    more: '<circle cx="6" cy="12" r="1.300"/>""")

# ---------- онлайн-игры: XP теперь пятая часть ----------
rep("""(wasIn ? "+30 XP" : wasLeft ? "+5 XP" : "+10 XP")""", """(st.mode === "live" ? "+50 XP за игру вживую" : wasIn ? "+6 XP" : wasLeft ? "+1 XP" : "+2 XP")""")
rep('"Ничья — дураков нет · +15 XP"', '"Ничья — дураков нет · +3 XP"')
rep('"Ты — дурак 🃏 · +10 XP"', '"Ты — дурак 🃏 · +2 XP"')
rep('"Ты выбрался ✓ +20 XP" : "Ты победил ✓ +20 XP"', '"Ты выбрался ✓ +4 XP" : "Ты победил ✓ +4 XP"')
rep('"Все фишки твои — победа! +30 XP"', '"Все фишки твои — победа! +6 XP"')
rep('`+30 XP${r.result === "resign"', '`+6 XP${r.result === "resign"')
rep('тебе +${r.result === "win" ? 10 : 5} XP', 'тебе +${r.result === "win" ? 2 : 1} XP')
rep('r.winner === me.id ? "+40 XP" : "тебе +10 XP"', 'r.winner === me.id ? "+8 XP" : "тебе +2 XP"')
rep('"Ничья · +15 XP обоим"', '"Ничья · +3 XP обоим"')
rep('"Ты победил! +30 XP"', '"Ты победил! +6 XP"')
s = s.replace('· тебе +10 XP`}${row.result', '· тебе +2 XP`}${row.result') if s.count('· тебе +10 XP`}${row.result') == 1 else s
rep('`Стол выиграл <b>${esc(personOf(r.winner).nick)}</b> · +10 XP`', '`Стол выиграл <b>${esc(personOf(r.winner).nick)}</b> · +2 XP`')
rep('(win === me.id ? "Победа! +30 XP"', '(win === me.id ? "Победа! +6 XP"')
rep('"Ничья! +15 XP"', '"Ничья! +3 XP"')
rep('Остальным +20 XP, тебе +5 XP.', 'Остальным +4 XP, тебе +1 XP.')
rep('"Соперник получит победу и +30 XP, тебе +5 XP."', '"Соперник получит победу и +6 XP, тебе +1 XP."')
rep('feed: "Ням! +10 XP", wash: "Чистота! +10 XP", play: "Весело! +15 XP", sleep: "Выспался! +8 XP"', 'feed: "Ням! +2 XP", wash: "Чистота! +2 XP", play: "Весело! +3 XP", sleep: "Выспался! +2 XP"')

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("ok", n0, "->", s.count("\n"))
left = re.findall(r"\+(?:5|8|10|15|20|30|40) XP", s)
print("left:", left)

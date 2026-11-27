# 27.11: в колоде по людям — сверху каждого блока профиль человека (имя от владельца, аватар и ник из приложения), тап — профиль.
import io
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def patch(rel, pairs):
    p = ROOT / rel
    s = io.open(p, encoding="utf-8").read()
    for a, b in pairs:
        assert s.count(a) == 1, (rel, s.count(a), a[:100])
        s = s.replace(a, b)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
    print("ok", rel)

patch("index.html", [
    ('''.deck-person .deck-h .dp-ava { width: 36px; height: 36px; box-shadow: none; }''',
     '''.deck-person .deck-h .dp-ava { width: 36px; height: 36px; box-shadow: none; }
.dp-prof { display: flex; align-items: center; gap: 10px; width: 100%; padding: 6px 10px 6px 6px; margin-bottom: 10px; border-radius: 16px; background: var(--soft); text-align: left; color: var(--ink); }
.dp-prof:active { transform: scale(.98); }
.dp-prof .ava, .dp-prof img { width: 40px; height: 40px; flex: 0 0 40px; }
.dp-prof b { display: block; font: 800 15px/1.15 var(--f-body); color: var(--navy-ink); }
.dp-prof small { display: block; font: 700 12px/1.2 var(--f-body); color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.dp-prof .dp-n { margin-left: auto; font: 800 12px/1 var(--f-body); color: var(--muted); white-space: nowrap; }
.dp-prof .dp-go { font: 600 18px/1 var(--f-code); color: var(--muted); }'''),
    ('''  const PERSON_NAME = { p11: "Матвей" };''',
     '''  // кто на карточках — имена от владельца, профиль ищем по нику в Telegram
  const PERSON_NAME = { p01: "Руслан", p02: "Тигран", p03: "Алеся", p04: "Руслан", p05: "Диана", p06: "Сабрина", p08: "Лёля", p09: "Анатолий",
    p10: "Маша", p11: "Матвей", p12: "Денис", p13: "Ирина", p14: "Алина", p15: "Тимофей", p16: "Николай", p17: "Никита" };
  const PERSON_TG = { p01: "ruslan_shdl", p02: "tigranich", p03: "alyaskagobaby", p04: "feeet1sh", p05: "juusll", p06: "utumay", p08: "lovlisloy", p09: "tolikivanoff",
    p10: "de_groat", p11: "takoy_vot_ya", p12: "tivishka", p13: "iry_eng", p14: "alexee8a", p15: "timofey_og", p16: "sakharky", p17: "npodgornyi" };
  const personProfile = (pid) => PERSON_TG[pid] && (people || []).find((u) => (u.tg_username || "").toLowerCase() === PERSON_TG[pid]);'''),
    ('''    $("deckList").innerHTML = people.map((p) => `<div class="deck-role deck-person" id="dp-${p.id}">
        <div class="deck-h">${ava(p)}<b>${esc(p.name)}</b><small>${have(p)} из ${roles.length} ${plural(roles.length, "роли", "ролей", "ролей")}</small></div>''',
     '''    const head = (p) => { const u = personProfile(p.id), n = `${have(p)} из ${roles.length}`;
      return u ? `<button class="dp-prof" type="button" data-prof="${esc(u.id)}" aria-label="Профиль: ${esc(p.name)}">${avaP(u)}<span><b>${esc(p.name)}</b><small>${esc(u.nick)}${u.tg_username ? ` · @${esc(u.tg_username)}` : ""}</small></span><span class="dp-n">${n}</span><span class="dp-go">›</span></button>`
        : `<div class="deck-h">${ava(p)}<b>${esc(p.name)}</b><small>${n} ${plural(roles.length, "роли", "ролей", "ролей")}</small></div>`; };
    $("deckList").innerHTML = people.map((p) => `<div class="deck-role deck-person" id="dp-${p.id}">
        ${head(p)}'''),
    ('''  const renderDeck = () => {
    try { return renderDeckPeople(); } catch (err) { console.warn("deck by people", err); }''',
     '''  let deckPeopleAsked = false;
  const renderDeck = () => {
    if (!deckPeopleAsked && sb && me && !(people || []).length) { deckPeopleAsked = true; loadPeople().then(() => { if (!$("vDeck").hidden) renderDeck(); }).catch(() => {}); }
    try { return renderDeckPeople(); } catch (err) { console.warn("deck by people", err); }'''),
    ('''    if (e.target.closest("[data-locked]")) { haptic("tap"); return toast("Эта карточка пока закрыта"); }
    const ph = e.target.closest("[data-ph]");''',
     '''    if (e.target.closest("[data-locked]")) { haptic("tap"); return toast("Эта карточка пока закрыта"); }
    const pr = e.target.closest("[data-prof]"); if (pr) { haptic("tap"); return go("profile", pr.dataset.prof); }
    const ph = e.target.closest("[data-ph]");'''),
])

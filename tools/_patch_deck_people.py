# 27.11: колода по людям — у каждого человека все роли; где карточки ещё нет — заглушка.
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
    # --- CSS
    ('''.deck-card:active { transform: scale(.96) rotate(-1deg); }''',
     '''.deck-card:active { transform: scale(.96) rotate(-1deg); }
.deck-people { display: flex; gap: 10px; overflow-x: auto; padding: 4px 16px 14px; scroll-snap-type: x proximity; scrollbar-width: none; }
.deck-people::-webkit-scrollbar { display: none; }
.dp-btn { flex: 0 0 auto; display: grid; justify-items: center; gap: 5px; padding: 0; scroll-snap-align: start; color: var(--muted); }
.dp-btn small { font: 800 11px/1 var(--f-body); }
.dp-ava { display: block; width: 50px; height: 50px; border-radius: 50%; background: var(--soft) center 24% / 250% no-repeat; box-shadow: 0 0 0 2px #fff, 0 0 0 3.5px var(--hair); }
.dp-btn.full .dp-ava { box-shadow: 0 0 0 2px #fff, 0 0 0 3.5px var(--ink); }
.dp-btn:active .dp-ava { transform: scale(.94); }
.deck-person { scroll-margin-top: 70px; }
.deck-person .deck-h { align-items: center; }
.deck-person .deck-h .dp-ava { width: 36px; height: 36px; box-shadow: none; }
.deck-card.ph { position: relative; display: grid; place-content: center; justify-items: center; gap: 4px; aspect-ratio: 800 / 1180; border-radius: 10px; filter: none;
  border: 2px dashed currentColor; background: color-mix(in srgb, currentColor 7%, #fff); color: var(--ink); }
.deck-card.ph.team-city { color: var(--red); } .deck-card.ph.team-solo { color: var(--blue); }
.deck-card.ph b { font: italic 900 22px/1 var(--f-display); }
.deck-card.ph span { font: 800 11px/1.15 var(--f-body); color: var(--navy-ink); text-align: center; padding: 0 6px; }
.deck-card.ph small { font: 700 10px/1 var(--f-body); color: var(--muted); }'''),
    # --- текст шапки
    ('''<p class="lead">Каждая роль и все её варианты. При раздаче вариант выпадает случайно.</p></div>
      <div id="deckList"></div>''',
     '''<p class="lead">Каждый человек — в каждой роли. При раздаче карточка выпадает случайно, одно лицо за игру — только раз.</p></div>
      <div class="deck-people" id="deckPeople"></div>
      <div id="deckList"></div>'''),
    # --- отрисовка: по людям
    ('''  const deckRoles = () => [...BASE, CIVIL].filter((r) => CARD_ART[r.id]?.length);
  const renderDeck = () => {''',
     '''  const deckRoles = () => [...BASE, CIVIL].filter((r) => CARD_ART[r.id]?.length);
  // 27.11: колода по людям. Порядок ролей: мафия, соло, город — сетка 3×3
  const DECK_ORDER = ["maf", "don", "man", "kom", "pat", "doc", "kur", "pri", "mir"];
  const PERSON_NAME = { p11: "Матвей" };
  const PERSON_AVA = { p11: "cards/v3/p11-maf.webp" };       // на своей карточке лицо под гримом
  const deckPeople = () => {
    const roles = DECK_ORDER.map(roleById).filter((r) => r && CARD_ART[r.id]), by = {};
    roles.forEach((r) => CARD_ART[r.id].forEach((src) => {
      const p = artPerson(src); if (p === src) return;
      ((by[p] = by[p] || {})[r.id] = by[p][r.id] || []).push(src);
    }));
    const own = {}; Object.entries(ART_PERSON).forEach(([src, p]) => { own[p] = own[p] || src; });
    const ids = Object.keys(by).sort();
    return { roles, people: ids.map((id, i) => ({ id, n: i + 1, name: PERSON_NAME[id] || `Лицо ${i + 1}`, ava: PERSON_AVA[id] || own[id] || Object.values(by[id])[0][0], cards: by[id] })) };
  };
  const renderDeckPeople = () => {
    const { roles, people } = deckPeople();
    const total = people.reduce((a, p) => a + Object.values(p.cards).reduce((x, l) => x + l.length, 0), 0);
    $("deckEyebrow").textContent = `Колода · ${total} ${plural(total, "карточка", "карточки", "карточек")}`;
    $("deckStub").textContent = `${people.length} ${plural(people.length, "человек", "человека", "человек")}`;
    const have = (p) => roles.filter((r) => p.cards[r.id]).length;
    const ava = (p) => `<span class="dp-ava" style="background-image:url('${esc(p.ava)}')"></span>`;
    $("deckPeople").innerHTML = people.map((p) => `<button class="dp-btn${have(p) === roles.length ? " full" : ""}" type="button" data-person="${p.id}" aria-label="${esc(p.name)}: ${have(p)} из ${roles.length}">${ava(p)}<small>${have(p)}/${roles.length}</small></button>`).join("");
    $("deckList").innerHTML = people.map((p) => `<div class="deck-role deck-person" id="dp-${p.id}">
        <div class="deck-h">${ava(p)}<b>${esc(p.name)}</b><small>${have(p)} из ${roles.length} ${plural(roles.length, "роли", "ролей", "ролей")}</small></div>
        <div class="deck-grid">${roles.map((r) => (p.cards[r.id] || []).map((src) => `<button class="deck-card" type="button" data-deck="${r.id}" data-src="${esc(src)}" data-who="${esc(p.name)}" aria-label="${esc(p.name)} — ${esc(r.name)}"><img src="${esc(src)}" alt="" loading="lazy"></button>`).join("")
          || `<button class="deck-card ph team-${r.team}" type="button" data-ph="${esc(r.name)}" aria-label="${esc(p.name)} — ${esc(r.name)}: карточки пока нет"><b>${esc(r.code)}</b><span>${esc(r.name)}</span><small>скоро</small></button>`).join("")}</div>
      </div>`).join("");
  };
  $("deckPeople").onclick = (e) => {
    const b = e.target.closest("[data-person]"); if (!b) return;
    $("dp-" + b.dataset.person)?.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    haptic("tap");
  };
  const renderDeck = () => {
    try { return renderDeckPeople(); } catch (err) { console.warn("deck by people", err); }'''),
    # --- клик: карточка по src, заглушка — подсказка
    ('''    if (e.target.closest("[data-locked]")) { haptic("tap"); return toast("Эта карточка пока закрыта"); }
    const b = e.target.closest("[data-deck]"); if (!b) return;
    const r = roleById(b.dataset.deck), src = CARD_ART[r.id][+b.dataset.i];''',
     '''    if (e.target.closest("[data-locked]")) { haptic("tap"); return toast("Эта карточка пока закрыта"); }
    const ph = e.target.closest("[data-ph]"); if (ph) { haptic("tap"); return toast(`${ph.dataset.ph}: карточку ещё рисуем`); }
    const b = e.target.closest("[data-deck]"); if (!b) return;
    const r = roleById(b.dataset.deck), src = b.dataset.src || CARD_ART[r.id][+b.dataset.i];'''),
    ('''          <div class="eyebrow">${TEAM[r.team].long}</div><h2 class="h2">${esc(r.name)}</h2>''',
     '''          <div class="eyebrow">${TEAM[r.team].long}${b.dataset.who ? ` · ${esc(b.dataset.who)}` : ""}</div><h2 class="h2">${esc(r.name)}</h2>'''),
])

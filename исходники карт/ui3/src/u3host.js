  /* ---------- 22.12 пульт ведущего в новом виде: сверху стол по местам, ниже все, кого можно посадить ---------- */
  function u3Pick(t, signed) {
    const L = S.on.lineup, list = $("pickList"), at = new Set(L.map((x) => x.u).filter(Boolean)), was = u3Pick.n ?? L.length;
    const free = [...people].filter((p) => !at.has(p.id)).sort((a, b) => a.nick.localeCompare(b.nick)), A = free.filter((p) => signed.has(p.id)), B = free.filter((p) => !signed.has(p.id));
    const sit = (x, i) => { const p = x.u ? people.find((y) => y.id === x.u) : null, nm = p?.nick || x.g || "Дачник";
      return `<button class="pk${L.length > was && i === L.length - 1 ? " u3-in1" : ""}" type="button" data-rm="${i}" data-s="${esc(p ? pkKey(p) : pkNorm(nm))}" aria-label="Место ${i + 1}: ${esc(nm)}. Убрать из-за стола"><span class="pk-a">${p ? avaP(p) : `<span class="ava guest">${esc([...nm][0] || "?")}</span>`}<i class="pk-n">${i + 1}</i></span><b>${esc(nm)}</b></button>`; };
    const add = (p) => `<button class="pk" type="button" data-u="${p.id}" data-s="${esc(pkKey(p))}" aria-label="Посадить: ${esc(p.nick)}"><span class="pk-a">${avaP(p)}<i class="pk-n">+</i></span><b>${esc(p.nick)}</b><small>${esc(tgLine(p))}</small></button>`;
    const mark = () => list.querySelector(".u3-off")?.getBoundingClientRect().top, y0 = u3Pick.keep ? mark() : null;
    const ld = document.querySelector("#vPick .lead"); if (ld) ld.textContent = "Цифра на человеке — его место за столом. Нажми на того, кто за столом, чтобы убрать, и на любого ниже, чтобы посадить.";
    list.innerHTML = `<div class="u3-tb${L.length ? "" : " e"}"><div class="u3-ph pk-h"><b>За столом ${L.length}</b>${L.length > 1 ? `<button class="b" type="button" data-seating>Рассадить</button>` : ""}${L.length ? `<button type="button" data-clearpick>Убрать всех</button>` : ""}</div>
        ${L.length ? `<div class="u3-pg4">${L.map(sit).join("")}</div>` : `<p>Пока никого. Нажимай на людей ниже в том порядке, как они сидят.</p>`}</div>`
      + (A.length ? `<div class="u3-off"><div class="u3-ph pk-h"><b>Записались на ${esc(dayLabel(t.day))}</b><button class="b" type="button" data-allsigned>Посадить всех ${A.length}</button></div><div class="u3-pg4">${A.map(add).join("")}</div></div>` : "")
      + (B.length ? `<div class="u3-off"><div class="u3-ph pk-h"><b>${A.length || signed.size ? "Остальные дачники" : "Дачники"}</b></div><div class="u3-pg4">${B.map(add).join("")}</div></div>` : "")
      + `<div class="pk-none" id="pickNone" hidden></div>`;
    if (y0 != null) { const y1 = mark(); if (y1 != null && Math.abs(y1 - y0) > 1) window.scrollBy(0, y1 - y0); }   // стол вырос на ряд — список под пальцем не прыгает
    u3Pick.n = L.length; u3Pick.keep = false;
    $("pickLine").hidden = true; $("pickQuick").hidden = true; drawPick.sig = "";
    $("pickEmpty").hidden = people.length > 1; pickSearch(); drawPickSum();
  }
  $("pickList").addEventListener("click", () => { u3Pick.keep = true; }, true);
  $("pickList").addEventListener("click", (e) => { if (!u3On()) return;
    if (e.target.closest("[data-rm],[data-seating],[data-clearpick]")) return $("pickLine").onclick(e);
    if (e.target.closest("[data-allsigned]")) return $("pickQuick").onclick(e); });
  // какие игры идут: своя красная и первая, чужие синие
  const u3LiveGames = (list) => [...list].sort((a, b) => (b.host_id === me.id) - (a.host_id === me.id)).map((g) => {
    const n = g.seats?.[0]?.count || 0, mine = g.host_id === me.id, d = new Date(g.created_at), z = { timeZone: "Asia/Bangkok" }, day = d.toLocaleDateString("en-CA", z);
    const when = `${day === new Date().toLocaleDateString("en-CA", z) ? "сегодня" : d.toLocaleDateString("ru-RU", { ...z, day: "numeric", month: "long" })} в ${d.toLocaleTimeString("ru-RU", { ...z, hour: "2-digit", minute: "2-digit" })}`;
    return `<div class="u3-lg${mine ? "" : " o"}" data-lg="${g.id}" data-host="${esc(g.profiles?.nick || "")}">${stk("mafia")}<div class="u3-lgt"><b>${mine ? "Твоя игра идёт" : "Идёт игра"}</b><small>${mine ? "" : `Ведёт ${esc(g.profiles?.nick || "другой ведущий")}. `}${g.round ? `Круг ${g.round}, ` : "Карты розданы, "}${n} ${plural(n, "игрок", "игрока", "игроков")}<br>Начали ${when}</small></div>
      <div class="u3-lgb"><button type="button" data-lgopen>${mine ? "Продолжить" : "Открыть"}</button><button type="button" data-lgend>Завершить</button></div></div>`; }).join("");
  // ночь: открыта одна роль, после выбора сама открывается следующая
  const u3Acts4 = (a) => NIGHT.filter((x) => a.some(x.who)).map((x) => x.k);
  const u3NightOpen = (a) => { const key = `${live.game.id}|${live.game.round}`, n = flow().night; if (live.u3k !== key) { live.u3k = key; live.u3o = null; }
    return live.u3o ?? (u3Acts4(a).find((k) => !n[k]) || "none"); };
  $("console").addEventListener("click", (e) => { const h = u3On() && !e.target.closest("button") && e.target.closest("[data-hnopen]"); if (!h) return;
    haptic("tap"); live.u3o = u3NightOpen(alive()) === h.dataset.hnopen ? "none" : h.dataset.hnopen; drawConsole(); });

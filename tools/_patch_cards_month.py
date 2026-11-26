# 27.11: в личном рейтинге (вкладка «Мафия») — какие карты выпадали за 30 дней и в каком соотношении.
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
    ('''.grp-side.s-city .gr-bar em { background: var(--red); }''',
     '''.cm-box { display: grid; gap: 10px; padding: 12px; border-radius: 16px; background: var(--soft, #EEF0F5); }
.cm-bar { display: flex; height: 14px; border-radius: 99px; overflow: hidden; gap: 2px; background: var(--soft, #EEF0F5); }
.cm-bar i { display: block; min-width: 6px; } .cm-bar i.t-city { background: var(--red); } .cm-bar i.t-mafia { background: var(--ink); } .cm-bar i.t-solo { background: var(--blue); }
.cm-leg { display: flex; flex-wrap: wrap; gap: 6px 14px; } .cm-leg span { display: inline-flex; align-items: center; gap: 6px; font: 800 13px/1.2 var(--f-body); color: var(--navy-ink); }
.cm-leg span small { font: 700 12px/1 var(--f-body); color: var(--muted); } .cm-leg .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.cm-note { margin: 0; font: 600 12.5px/1.35 var(--f-body); color: var(--muted); }
.cm-roles { display: flex; flex-wrap: wrap; gap: 6px; } .cm-roles span { padding: 5px 10px; border-radius: 99px; background: #fff; font: 800 12px/1.2 var(--f-body); color: var(--navy-ink); box-shadow: inset 0 0 0 1.5px var(--hair); }
.cm-strip { display: flex; gap: 8px; overflow-x: auto; padding: 2px 2px 4px; scroll-snap-type: x proximity; }
.cm-card { flex: 0 0 58px; display: grid; gap: 3px; justify-items: center; scroll-snap-align: start; }
.cm-card img { width: 58px; height: 85px; object-fit: cover; border-radius: 7px; box-shadow: 0 1px 4px rgba(11,27,77,.18); }
.cm-card .cm-ph { width: 58px; height: 85px; border-radius: 7px; display: grid; place-items: center; font: 900 13px/1 var(--f-body); color: #fff; }
.cm-card small { font: 700 10.5px/1.1 var(--f-body); color: var(--muted); white-space: nowrap; } .cm-card small.w { color: #16A34A; }
.grp-side.s-city .gr-bar em { background: var(--red); }'''),
    # the data: one more call when the personal rating opens
    ('''const [st, ss, xp, , , gr, ...bds] = await Promise.all([sb.rpc("player_stats", { p: id }), sb.rpc("sport_stats", { p: id }), sb.rpc("dacha_xp", { u: id }), loadPeople(),''',
     '''const [st, ss, xp, cm, , , gr, ...bds] = await Promise.all([sb.rpc("player_stats", { p: id }), sb.rpc("sport_stats", { p: id }), sb.rpc("dacha_xp", { u: id }), sb.rpc("player_cards_month", { p: id }), loadPeople(),'''),
    ('''D = { id, row: people.find((p) => p.id === id) || { games: 0, wins: 0, hosted: 0 }, roles: st.data || [],''',
     '''D = { id, row: people.find((p) => p.id === id) || { games: 0, wins: 0, hosted: 0 }, month: cm?.error ? null : cm?.data || [], roles: st.data || [],'''),
    ('''      ${rs.length ? `<div class="pg-sub">За кого играл</div><div class="roles grp-roles">${rs.map(role).join("")}</div>` : ""}`;
  };''', '''      ${prMonth(D.month)}
      ${rs.length ? `<div class="pg-sub">За кого играл</div><div class="roles grp-roles">${rs.map(role).join("")}</div>` : ""}`;
  };
  // какие карты выпадали за 30 дней: доли сторон, роли и сами карты по порядку (новые слева)
  const prMonth = (rows) => {
    if (!rows) return "";
    if (!rows.length) return `<div class="pg-sub">Карты за 30 дней</div><div class="empty-note">За последний месяц доигранных игр нет.</div>`;
    const n = rows.length, cnt = (t) => rows.filter((r) => r.team === t).length;
    const sides = ["mafia", "city", "solo"].map((t) => ({ t, c: cnt(t) })).filter((x) => x.c);
    const pc = (c) => Math.round((c / n) * 100);
    const exp = rows.reduce((a, r) => a + (r.n ? r.m / r.n : 0), 0), maf = cnt("mafia");
    const byRole = {}; rows.forEach((r) => { byRole[r.role_name] = (byRole[r.role_name] || 0) + 1; });
    const roles = Object.entries(byRole).sort((a, b) => b[1] - a[1]);
    const col = { city: "var(--red)", mafia: "var(--ink)", solo: "var(--blue)" };
    const d = (x) => new Date(x).toLocaleDateString("ru-RU", { day: "numeric", month: "short" }).replace(".", "");
    return `<div class="pg-sub">Карты за 30 дней · ${n} ${prG(n)}</div>
      <div class="cm-box">
        <div class="cm-bar" role="img" aria-label="${sides.map((x) => `${TEAM[x.t].label}: ${pc(x.c)}%`).join(", ")}">${sides.map((x) => `<i class="t-${x.t}" style="flex:${x.c}"></i>`).join("")}</div>
        <div class="cm-leg">${sides.map((x) => `<span><i class="dot" style="background:${col[x.t]}"></i>${esc(TEAM[x.t].label)} ${pc(x.c)}%<small>${x.c} из ${n}</small></span>`).join("")}</div>
        <p class="cm-note">Мафия выпала ${maf} ${plural(maf, "раз", "раза", "раз")} из ${n}. По составу этих столов в среднем ожидалось ${exp.toLocaleString("ru-RU", { maximumFractionDigits: 1 })} — роли раздаются случайно, прошлые игры не влияют.</p>
        <div class="cm-roles">${roles.map(([r, c]) => `<span>${esc(r)} × ${c}</span>`).join("")}</div>
        <div class="cm-strip">${rows.map((r) => `<div class="cm-card" title="${esc(r.role_name)}">${r.role_art ? `<img src="${esc(r.role_art)}" alt="${esc(r.role_name)}" loading="lazy">` : `<span class="cm-ph" style="background:${col[r.team] || "var(--ink)"}">${esc((r.role_name || "?").slice(0, 3).toUpperCase())}</span>`}<small class="${r.won ? "w" : ""}">${d(r.played_at)}${r.won ? " · победа" : ""}</small></div>`).join("")}</div>
      </div>`;
  };'''),
])

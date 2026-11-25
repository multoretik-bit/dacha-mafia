# 25.11: четыре фола вместо трёх — 3-й фол: игрок молчит (пропускает речь), 4-й: выходит из игры.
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
    ('''.hc-f { display: flex; gap: 4px; }''',
     '''.hc-mute { display: inline-block; margin-left: 4px; padding: 2px 6px; border-radius: 99px; background: #E5243B; color: #fff; font: 800 10px/1.2 var(--f-body); vertical-align: middle; }
.hc-f { display: flex; align-items: center; gap: 4px; }'''),
    ('''  const hcFouls = (s) => `<span class="hc-f" aria-label="Фолы: ${s.fouls || 0} из 3">${[1, 2, 3].map((i) => `<i class="${i <= (s.fouls || 0) ? "on" : ""}"></i>`).join("")}</span>`;
  const hcDied = (s) => (s.died_how === "vote" ? "выгнан" : s.died_how === "night" ? "убит ночью" : s.died_how === "fouls" ? "3 фола" : "выбыл");''',
     '''  // 25.11: четыре фола — на третьем игрок молчит (пропускает свою речь), на четвёртом выходит
  const FOUL_MUTE = 3, FOUL_OUT = 4;
  const hcFouls = (s) => `<span class="hc-f" aria-label="Фолы: ${s.fouls || 0} из ${FOUL_OUT}${(s.fouls || 0) === FOUL_MUTE ? ", молчит" : ""}">${[1, 2, 3, 4].map((i) => `<i class="${i <= (s.fouls || 0) ? "on" : ""}"></i>`).join("")}${(s.fouls || 0) === FOUL_MUTE ? `<b class="hc-mute">молчит</b>` : ""}</span>`;
  const hcDied = (s) => (s.died_how === "vote" ? "выгнан" : s.died_how === "night" ? "убит ночью" : s.died_how === "fouls" ? "4 фола" : "выбыл");'''),
    ('''<small>${x.fouls || 0} из 3</small>''', '''<small>${x.fouls || 0} из ${FOUL_OUT}${(x.fouls || 0) === FOUL_MUTE ? " · пропускает речь" : ""}</small>'''),
    ('''to = Math.max(0, Math.min(3, (s.fouls || 0) + (b.dataset.foul ? 1 : -1)));''', '''to = Math.max(0, Math.min(FOUL_OUT, (s.fouls || 0) + (b.dataset.foul ? 1 : -1)));'''),
    ('''      if (to < 3) { if (await put()) { if (b.dataset.foul) logIt(`фол ${to}/3: ${pad(s.seat)} ${seatName(s)}`); save(); drawConsole(); } return; }
      return sheet({ eyebrow: "Третий фол", title: `${pad(s.seat)} ${seatName(s)} уходит`, text: `Роль: ${s.role_name}. После трёх фолов игрок выбывает у всех в приложении.`,''',
     '''      if (to < FOUL_OUT) {
        if (await put()) {
          if (b.dataset.foul) logIt(`фол ${to}/${FOUL_OUT}: ${pad(s.seat)} ${seatName(s)}${to === FOUL_MUTE ? " — молчит" : ""}`);
          if (b.dataset.foul && to === FOUL_MUTE) toast(`Третий фол: ${seatName(s)} молчит — пропускает свою речь`);
          save(); drawConsole();
        }
        return;
      }
      return sheet({ eyebrow: "Четвёртый фол", title: `${pad(s.seat)} ${seatName(s)} уходит`, text: `Роль: ${s.role_name}. На третьем фоле игрок молчит, на четвёртом выбывает у всех в приложении.`,'''),
])

# 21.11: онлайн-игры дают больше XP — ⅔ игровых очков вместо ⅕ (победа 30 → 20 XP вместо 6)
import io
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def fix(rel, pairs):
    p = R / rel; s = io.open(p, encoding="utf-8").read()
    for a, b in pairs:
        assert s.count(a) == 1, (rel, s.count(a), a[:90]); s = s.replace(a, b)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
fix("index.html", [
    ('wasIn ? "+6 XP" : wasLeft ? "+1 XP" : "+2 XP")', 'wasIn ? "+20 XP" : wasLeft ? "+3 XP" : "+7 XP")'),
    ('"Ничья — дураков нет · +3 XP"', '"Ничья — дураков нет · +10 XP"'),
    ('"Ты — дурак 🃏 · +2 XP"', '"Ты — дурак 🃏 · +7 XP"'),
    ('"Ты выбрался ✓ +4 XP" : "Ты победил ✓ +4 XP"', '"Ты выбрался ✓ +13 XP" : "Ты победил ✓ +13 XP"'),
    ('"Все фишки твои — победа! +6 XP"', '"Все фишки твои — победа! +20 XP"'),
    ('`Стол выиграл <b>${esc(personOf(r.winner).nick)}</b> · +2 XP`', '`Стол выиграл <b>${esc(personOf(r.winner).nick)}</b> · +7 XP`'),
    ('`+6 XP${r.result === "resign"', '`+20 XP${r.result === "resign"'),
    ('тебе +${r.result === "win" ? 2 : 1} XP', 'тебе +${r.result === "win" ? 7 : 3} XP'),
    ('r.winner === me.id ? "+8 XP" : "тебе +2 XP"', 'r.winner === me.id ? "+27 XP" : "тебе +7 XP"'),
    ('"Ничья · +3 XP обоим"', '"Ничья · +10 XP обоим"'),
    ('"Ты победил! +6 XP"', '"Ты победил! +20 XP"'),
    ('· тебе +2 XP`}${row.result', '· тебе +7 XP`}${row.result'),
    ('(win === me.id ? "Победа! +6 XP"', '(win === me.id ? "Победа! +20 XP"'),
    ('"Ничья! +3 XP"', '"Ничья! +10 XP"'),
    ('Остальным +4 XP, тебе +1 XP.', 'Остальным +13 XP, тебе +3 XP.'),
    ('"Соперник получит победу и +6 XP, тебе +1 XP."', '"Соперник получит победу и +20 XP, тебе +3 XP."'),
    ('feed: "Ням! +2 XP", wash: "Чистота! +2 XP", play: "Весело! +3 XP", sleep: "Выспался! +2 XP"', 'feed: "Ням! +7 XP", wash: "Чистота! +7 XP", play: "Весело! +10 XP", sleep: "Выспался! +5 XP"'),
    ('`+6 XP каждому', '`+20 XP каждому'),
    ('join(" и ")} · тебе +2 XP`', 'join(" и ")} · тебе +7 XP`'),
    ('["Победа в онлайн-игре", "до +8"]', '["Победа в онлайн-игре", "до +27"]'),
])
fix("supabase/xp_v2.sql", [
    ("-- ОНЛАЙН: настольные игры и жизнь на карте — пятая часть их очков (world_chars.xp / 5)", "-- ОНЛАЙН: настольные игры и жизнь на карте — ⅔ их очков (world_chars.xp · 2 / 3; до 21.11 вечера было / 5): победа 20 XP"),
    ("  online := coalesce((select xp from world_chars where user_id = u), 0) / 5;", "  online := coalesce((select xp from world_chars where user_id = u), 0) * 2 / 3;"),
])
print("ok")

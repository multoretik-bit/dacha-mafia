#!/bin/bash
# ship2.sh "сообщение" строка-для-проверки файлы...
cd "/c/Users/ТИВИЩКА/Documents/DACHA MAFIA" || exit 1
S="C:/Users/ТИВИЩКА/AppData/Local/Temp/claude/facca66202fec819/b836e148-f081-4d9c-abbd-5d050e98396e/scratchpad"
MSG="$1"; KEY="$2"; shift 2
node -e "const s=require('fs').readFileSync('index.html','utf8');for(const m of s.matchAll(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g)){new Function(m[1])}" || exit 1
python -X utf8 tools/db.py gate || { echo "идёт игра — не выкладываю"; exit 2; }
for f in index.html vercel.json "$@"; do git add "$f"; done
git commit -qm "$MSG

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" && git log --oneline -1
ok=0; for i in 1 2 3; do npx vercel@latest deploy --prod --yes > "$S/ship.log" 2>&1 && { ok=1; break; }; sleep 30; done
grep -E "Production|Error" "$S/ship.log" | head -2
[ $ok = 1 ] || exit 3
echo "на сайте: $(curl -s "https://dacha-mafia.vercel.app/?nc=$RANDOM" | grep -c "$KEY")"

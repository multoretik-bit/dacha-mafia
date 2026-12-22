#!/bin/bash
# gen.sh чат картинка...  — рисует концепты по очереди в одном чате ChatGPT
A="C:/Users/ТИВИЩКА/Documents/DACHA MAFIA/исходники карт/world/art"; CH="$1"; shift
cd "C:/Users/ТИВИЩКА/Documents/RETIKO Студии/Прочее (не RETIKO)/Дачники/tools" || exit 1
for n in "$@"; do [ -s "$A/$n.png" ] && continue; R="$A/heroes.png"; ST=(--prompt-file "$A/p-style.txt"); [ $n = logo2 ] && R="$A/logo.png"; [ $n = logo2 ] && ST=()
  for t in 1 2 3; do python -X utf8 gen_img.py --out "$A/$n.png" "${ST[@]}" --prompt-file "$A/p-$n.txt" --ref "$R" --chat-file "$A/$CH.chat.txt" > "$A/$n.log" 2>&1
    [ -s "$A/$n.png" ] && { echo "$n готово $(date +%H:%M)"; break; }; echo "$n: $(tail -1 "$A/$n.log" | cut -c1-220)"; sleep 45; done; done

set -e
python -X utf8 p_ui3.py
node -e "const s=require('fs').readFileSync('C:/Users/ТИВИЩКА/Documents/DACHA MAFIA/index.html','utf8');for(const m of s.matchAll(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g)){new Function(m[1])}console.log('syntax ok')"
python -X utf8 -c "import prof_base; prof_base.build(', ui3Set, renderMeBtn, W, u3Badges, drawWorldGames, navStack, CH, V, chOpen, chStart, vEnter, vExit, dwChat, chPut, chDraw, TB, G, GV, gvDraw, gvSheet, SQ, socSync, sqHome, SM, RK, SQH, sqWallet, sqStory, shOpen, renderShop, setHost: (v) => v')"

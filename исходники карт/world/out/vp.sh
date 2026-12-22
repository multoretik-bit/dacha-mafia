#!/bin/bash
# несколько листов параллельно: vp.sh 'json1' 'json2'
npx --prefix .. esbuild ../src/view.js --bundle --format=esm --outfile=view.js --log-level=warning; for j in "$@"; do NOB=1 python -X utf8 view.py "$j" & done; wait

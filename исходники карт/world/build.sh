#!/bin/bash
# сборка игры: исходники src/ → ../../world/world.js (вместе с three.js)
cd "$(dirname "$0")" && mkdir -p ../../world && npx esbuild src/index.js --bundle --minify --format=esm --target=es2020 --outfile=../../world/world.js --log-level=warning --legal-comments=none && ls -la ../../world/world.js && gzip -c ../../world/world.js | wc -c

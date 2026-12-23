#!/bin/bash
# полная сборка (мир + страница + harness.html) под замком: несколько помощников могут звать одновременно
S="$(cd "$(dirname "$0")" && pwd)"; L="$S/.lock3"; for i in $(seq 200); do mkdir "$L" 2>/dev/null && break; sleep 1; done; trap 'rmdir "$L"' EXIT
cd "/c/Users/ТИВИЩКА/Documents/DACHA MAFIA/исходники карт/world" && bash build.sh && bash out/devb.sh && cd "$S" && bash go2.sh

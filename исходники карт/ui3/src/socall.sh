cd "$(dirname "$0")"; W=${1:-390}; H=${2:-844}; i=0
for g in home,story,cal,wallet,react comp,find,page,empty rank,world shop,items map; do i=$((i+1)); python -X utf8 soc.py $W $H p$i $g > o_$i 2>&1 & done; wait; cat o_? | grep -v "^OK"

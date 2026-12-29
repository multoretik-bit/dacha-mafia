cd "$(dirname "$0")"; W=${1:-390}; H=${2:-844}
python -X utf8 soc.py $W $H p1 home,month,day,react,talk > o_1 2>&1 & python -X utf8 soc.py $W $H p2 comp,more,find > o_2 2>&1 & python -X utf8 soc.py $W $H p3 page,world > o_3 2>&1 & python -X utf8 soc.py $W $H p4 map > o_4 2>&1 & wait; cat o_1 o_2 o_3 o_4 | grep -v "^OK"

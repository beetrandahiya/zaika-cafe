#!/bin/bash
# FONTS=<folder of ttf files> PY=<python with bpy> ./render-all.sh <out folder>; about 40 minutes on 4 cores
D=$(cd "$(dirname "$0")"; pwd); O=$1; mkdir -p "$O"
one(){ f="$O/$1-$2.png"; [ -s "$f" ] && return; s=$(date +%s); "$PY" "$D/scenes.py" "$1" "$f.tmp.png" "$3" "${4//#/ }" 1 "$5" > "$f.log" 2>&1 && mv "$f.tmp.png" "$f"; echo "$1-$2 $(( $(date +%s)-s ))s"; }
export -f one; export D O PY FONTS
while read -r s h a b w; do z=Z; echo "$s hero hero $h 48"; done < "$D/jobs.txt" > "$O/q"
while read -r s h a b w; do echo "$s dish post $a 36"; echo "$s wrap wrap $w 32"; done < "$D/jobs.txt" >> "$O/q"
while read -r s h a b w; do echo "$s offer post $b 36"; echo "$s icon icon Z 32"; done < "$D/jobs.txt" >> "$O/q"
xargs -P2 -L1 bash -c 'one "$@"' _ < "$O/q"

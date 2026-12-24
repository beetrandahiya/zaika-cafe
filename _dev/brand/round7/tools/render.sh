#!/bin/bash
# PY=<python with bpy> TEX=<folder made by art.cjs> render.sh <out folder> <brands...>   finals, two at a time
T=$(cd "$(dirname "$0")"; pwd); o=$1; shift; mkdir -p "$o"; export T o PY TEX
for v in out in kit; do for k in "$@"; do [ -s "$o/$k-$v.png" ] || echo "$k $v"; done; done | xargs -P2 -L1 sh -c 'k=$0; v=$1; if [ $v = kit ]; then "$PY" "$T/kitset.py" $k "$o/$k-$v.tmp.png" 1 40; else "$PY" "$T/room.py" $k $v "$o/$k-$v.tmp.png" 1 40; fi > "$o/$k-$v.log" 2>&1 && mv "$o/$k-$v.tmp.png" "$o/$k-$v.png"; echo "$k $v"'

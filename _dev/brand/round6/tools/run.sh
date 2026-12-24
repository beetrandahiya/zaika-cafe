#!/bin/bash
# PY=<python with bpy> TEX=<folder made by art.cjs> run.sh <shop|table> <scale> <samples> <out folder> <brands...>   two renders at a time
T=$(cd "$(dirname "$0")"; pwd); w=$1 sc=$2 n=$3 o=$4; shift 4; mkdir -p "$o"; export T w sc n o PY TEX
for k in "$@"; do [ -s "$o/$k-$w.png" ] || echo "$k"; done | xargs -P2 -I{} sh -c '"$PY" "$T/$w.py" {} "$o/{}-$w.tmp.png" $sc $n > "$o/{}-$w.log" 2>&1 && mv "$o/{}-$w.tmp.png" "$o/{}-$w.png"; echo "{} $w"'

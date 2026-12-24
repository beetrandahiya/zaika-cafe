#!/bin/bash
# after render-all.sh: PY=<python with bpy> ./cups.sh <renders folder>
D=$(cd "$(dirname "$0")"; pwd); O=$1
while read -r s lid ground; do [ -s "$O/$s-cup.png" ] || { "$PY" "$D/cup.py" "$O/$s-wrap.png" "$O/$s-cup.tmp.png" "$lid" "$ground" 1 36 > "$O/$s-cup.log" 2>&1 && mv "$O/$s-cup.tmp.png" "$O/$s-cup.png"; echo "$s cup"; }; done <<'L'
balloon #FFC400 #FF1470
neon #FF2E88 #0B4A4F
melt #E3140B #FFBE0A
fuzz #C6FF00 #FF4B1F
disco #F4F0FF #4B0C7A
echo #1D2BFF #FF6FB5
block #101014 #FFC800
pixel #FF1F8F #2A1C8F
jelly #FF1F9C #9A1BFF
chrome #1330FF #FF9ECF
L

"""FONTS=<ttf folder> python logos.py -> ../logos.json : the names and marks as outlines, for the page and the 3D signs"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../round6/tools'))
import importlib.util
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../round6/tools/logos.py')).read().split('def out(')[0]; exec(src)
def svgp(d):
    from fontTools.svgLib.path import parse_path
    p = pathops.Path(); parse_path(d, p.getPen()); return tf(p, d=-1)
poly_of = lambda p: [[[round(a, 4), round(b, 4)] for a, b in c] for c in flat(p)]
def out(parts):
    b = [bb(p) for p, _ in parts]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = []
    for p, r in parts:
        q = tf(p, e=-cx, f=-cy); s = SVGPathPen(None, ntos=lambda v: f'{v:.4g}'); tf(q, d=-1).draw(s); R.append({'role': r, 'd': s.getCommands(), 'poly': poly_of(q)})
    return {'w': round(x1 - x0, 4), 'h': round(y1 - y0, 4), 'parts': R}
sc_ = lambda p, k: tf(p, k, 0, 0, k)
N = {}
# chain: a Z that is a burger. Bun, melting cheese, bun.
bun, che, heel = svgp('M4 40C4 14 26 2 50 2C74 2 96 14 96 40Z'), svgp('M56 45L96 45L96 47L46 73L4 73L4 71Z'), svgp('M4 78L96 78L96 84C96 94 90 98 82 98L18 98C10 98 4 94 4 84Z')
N['chain-mark'] = out([(bun, 'a'), (che, 'b'), (heel, 'a')]); wd = text('ZAIKA', 'bagel', 1, .01); N['chain-word'] = out([(wd, 'a')]); m = lambda p: tf(sc_(p, .0138), e=-1.62, f=1.18)
N['chain'] = out([(m(bun), 'a'), (m(che), 'b'), (m(heel), 'a'), (wd, 'a')])
# source: two boards and a leaf make the Z
a, l, b = rect(0, 78, 100, 22), svgp('M96 -73C96 -40 66 -27 4 -27C4 -60 34 -73 96 -73Z'), rect(0, 0, 100, 22)
N['source-mark'] = out([(a, 'a'), (l, 'b'), (b, 'a')]); wd = text('ZAIKA', 'josefin', 1, .2); N['source-word'] = out([(wd, 'a')]); wd = text('AIKA', 'josefin', 1, .2); m = lambda p: tf(sc_(p, .0101), e=-1.2); N['source'] = out([(m(a), 'a'), (m(l), 'b'), (m(b), 'a'), (wd, 'a')])
# bowl: the name served in a bowl
wd = text('zaika', 'gabarito', 1, -.01); W = w(wd); r = W / 2 + .16; half = cut(ell(W / 2, 0, r, r * .62), rect(-9, 0, 30, 9)); foot = rect(W / 2 - r * .34, -r * .62 - .06, r * .68, .16)
N['bowl-word'] = out([(wd, 'a')]); N['bowl'] = out([(tf(wd, f=.1), 'a'), (join(half, foot), 'b')]); z = text('z', 'gabarito', 1.5, 0); zz = w(z); h2 = cut(ell(zz / 2, 0, 1.0, .72), rect(-9, 0, 30, 9)); N['bowl-mark'] = out([(tf(z, f=.09), 'a'), (join(h2, rect(zz / 2 - .34, -.78, .68, .16)), 'b')])
# palm: fat lettering
N['palm'] = N['palm-word'] = out([(text('Zaika', 'abril', 1, .0), 'a')]); N['palm-mark'] = out([(text('Z', 'abril', 1, 0), 'a')])
for i, s in enumerate(('good food,', 'good mood')): N[f'palm-neon{i}'] = out([(text(s, 'sacra', 1, 0), 'a')])
# blocks: one letter per block
for i, ch in enumerate('ZAIKA'): N[f'block-{i}'] = out([(text(ch, 'jost', 1, 0), 'a')])
N['block-word'] = out([(text('ZAIKA', 'jost', 1, .04), 'a')]); N['block'] = N['block-word']; N['block-mark'] = N['block-0']
json.dump(N, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../logos.json'), 'w'), separators=(',', ':')); print({k: (v['w'], v['h'], len(v['parts'])) for k, v in N.items()})

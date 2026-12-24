"""FONTS=<ttf folder> python logos.py : draws the ten names as outlines -> ../logos.json (svg paths + polygons for the 3D scenes)"""
import json, math, os
import pathops
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.svgPathPen import SVGPathPen
FD = os.environ.get('FONTS', '.'); C = {}
def font(n):
    if n not in C: C[n] = TTFont(f'{FD}/{n}.ttf')
    return C[n]
def cap(f):
    gs = f.getGlyphSet(); from fontTools.pens.boundsPen import BoundsPen; b = BoundsPen(gs); gs[f.getBestCmap()[72]].draw(b); return b.bounds[3]
def text(s, fn, h=1, track=0, kern={}, grow=0):
    """outline text, cap height h, baseline y=0, y up, starts at x=0"""
    f = font(fn); gs = f.getGlyphSet(); cm = f.getBestCmap(); k = h / cap(f); p = pathops.Path(); x = 0
    for i, ch in enumerate(s):
        g = gs[cm[ord(ch)]]; q = pathops.Path(); g.draw(TransformPen(q.getPen(glyphSet=gs), (k, 0, 0, k, x, 0)))
        if grow: q = fat(pathops.simplify(q), grow)
        p = join(p, q)
        x += g.width * k + track * h + kern.get(s[i:i+2], 0) * h
    return norm(p)
def join(a, b): return pathops.op(a, b, pathops.PathOp.UNION) if len(list(a)) else pathops.simplify(b)
def cut(a, b): return pathops.op(a, b, pathops.PathOp.DIFFERENCE)
def tf(p, a=1, b=0, c=0, d=1, e=0, f=0): q = pathops.Path(); p.draw(TransformPen(q.getPen(), (a, b, c, d, e, f))); return q
def bb(p): return p.bounds
def norm(p): b = bb(p); return tf(p, e=-b[0])
def w(p): b = bb(p); return b[2] - b[0]
def ht(p): b = bb(p); return b[3] - b[1]
def at(p, cx, y): b = bb(p); return tf(p, e=cx - (b[0] + b[2]) / 2, f=y)
def fat(p, t):
    q = pathops.Path(p); q.stroke(t, pathops.LineCap.ROUND_CAP, pathops.LineJoin.MITER_JOIN, 4); return pathops.simplify(pathops.op(p, q, pathops.PathOp.UNION))
def poly(pts):
    p = pathops.Path(); n = p.getPen(); n.moveTo(pts[0]); [n.lineTo(q) for q in pts[1:]]; n.closePath(); return p
def rect(x, y, W, H): return poly([(x, y), (x + W, y), (x + W, y + H), (x, y + H)])
def ell(cx, cy, rx, ry=None):
    ry = ry or rx; k = .5522847; p = pathops.Path(); n = p.getPen(); n.moveTo((cx + rx, cy))
    for a, b, c in (((1, k), (k, 1), (0, 1)), ((-k, 1), (-1, k), (-1, 0)), ((-1, -k), (-k, -1), (0, -1)), ((k, -1), (1, -k), (1, 0))): n.curveTo(*[(cx + u * rx, cy + v * ry) for u, v in (a, b, c)])
    n.closePath(); return p
def ring(cx, cy, rx, t, ry=None): ry = ry or rx; return cut(ell(cx, cy, rx, ry), ell(cx, cy, rx - t, ry - t))
def flat(p, n=14):
    out = []; cur = None
    for v, a in p.segments:
        if v == 'moveTo': cur = [a[0]]; out.append(cur)
        elif v == 'lineTo': 
            q = cur[-1]; m = max(1, int(math.dist(q, a[0]) / .08)); cur += [(q[0] + (a[0][0] - q[0]) * i / m, q[1] + (a[0][1] - q[1]) * i / m) for i in range(1, m + 1)]
        elif v in ('qCurveTo', 'curveTo'):
            if a[-1] is None:  # closed curve with no corner to start from
                o = a[:-1]; st = ((o[-1][0] + o[0][0]) / 2, (o[-1][1] + o[0][1]) / 2); cur = [st]; out.append(cur); a = (*o, st)
            P = [cur[-1], *a]
            if v == 'qCurveTo' and len(a) > 2:
                off = a[:-1]; seg = []; s = P[0]
                for i, o in enumerate(off): e = a[-1] if i == len(off) - 1 else ((o[0] + off[i+1][0]) / 2, (o[1] + off[i+1][1]) / 2); seg.append((s, o, e)); s = e
            else: seg = [P]
            for P in seg:
                d = len(P) - 1
                for i in range(1, n + 1): t = i / n; cur.append(tuple(sum(math.comb(d, j) * (1 - t) ** (d - j) * t ** j * P[j][c] for j in range(d + 1)) for c in (0, 1)))
    return [c for c in out if len(c) > 2]
def warp(p, fn):
    q = pathops.Path(); n = q.getPen()
    for c in flat(p): c = [fn(*u) for u in c]; n.moveTo(c[0]); [n.lineTo(u) for u in c[1:]]; n.closePath()
    return q
def arc(s, fn, h, cx, cy, r, mid, track=0, up=True):
    """text on a circle, centred on angle mid (degrees, 90 = top)"""
    f = font(fn); gs = f.getGlyphSet(); cm = f.getBestCmap(); k = h / cap(f); adv = [gs[cm[ord(c)]].width * k + track * h for c in s]; L = sum(adv) - track * h; p = pathops.Path(); d = -L / 2
    for c, a in zip(s, adv):
        m = d + (a - track * h) / 2; t = math.radians(mid) + (-m if up else m) / (r + (h / 2 if up else -h / 2)); g = pathops.Path(); gs[cm[ord(c)]].draw(TransformPen(g.getPen(glyphSet=gs), (k, 0, 0, k, -gs[cm[ord(c)]].width * k / 2, 0)))
        rr = r if up else r; o = t - math.pi / 2 if up else t + math.pi / 2
        if len(list(g)): p = join(p, tf(g, math.cos(o), math.sin(o), -math.sin(o), math.cos(o), cx + rr * math.cos(t), cy + rr * math.sin(t)))
        d += a
    return p
def out(*parts):
    """parts: (path, role). centred on 0,0 -> dict"""
    B = [bb(p) for p, _ in parts]; x0, y0, x1, y1 = min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = []
    for p, r in parts:
        q = tf(p, e=-cx, f=-cy); s = SVGPathPen(None, ntos=lambda v: f'{v:.4f}'.rstrip('0').rstrip('.')); q2 = tf(q, d=-1, a=1); q2.draw(s); R.append({'d': s.getCommands(), 'role': r, 'poly': [[[round(a, 4), round(b, 4)] for a, b in c] for c in flat(q)]})
    return {'w': round(x1 - x0, 4), 'h': round(y1 - y0, 4), 'parts': R}
def under(m, s, fn, h, gap, track, role='b', rules=0):
    t = text(s, fn, h, track); b = bb(m); cx = (b[0] + b[2]) / 2; t = at(t, cx, b[1] - gap - h); P = [(t, role)]
    if rules:
        u = bb(t); y = b[1] - gap - h / 2 - rules / 2; g = h * 1.1
        P += [(rect(b[0], y, u[0] - g - b[0], rules), role), (rect(u[2] + g, y, b[2] - u[2] - g, rules), role)]
    return P
def stretch(p, sy): return tf(p, d=sy)
W = {}
W['cats'] = text('ZAIKA', 'caprasimo', 1, .01)
W['ape'] = text('ZAIKA', 'outfit8', 1, .02, {'KA': -.05})
W['panda'] = fat(stretch(text('ZAIKA', 'stint', 1, .07), 1.75), .045)
W['market'] = text('ZAIKA', 'ultra', 1, .02)
W['thief'] = text('ZAIKA', 'caudex', 1, .03, {'KA': -.05})
W['jungle'] = text('ZAIKA', 'playfair9', 1, .03, {'KA': -.04})
W['mount'] = text('ZAIKA', 'dela', 1, .02)
W['feast'] = text('ZAIKA', 'bodoni', 1, .04)
W['quilt'] = text('ZAIKA', 'rubik9', 1, .01)
W['flower'] = text('ZAIKA', 'AlfaSlabOne-Regular', 1, .02)
for q in 'ZAIK': W['l' + q] = text(q, 'AlfaSlabOne-Regular', 1); W['m' + q] = text(q, 'dela', 1)
W['cafe'] = text('CAFE', 'outfit8', 1, .3)
json.dump({k: out((p, 'a')) for k, p in W.items()}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../logos.json'), 'w')); print({k: round(w(p) / ht(p), 3) for k, p in W.items()})

"""FONTS=<ttf folder> python logos.py : draws the ten logos as outlines -> ../logos.json (svg paths + polygons for the 3D scenes)"""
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
L = {}
# 1 brasserie
m = text('ZAIKA', 'bodoni', 1, .1, {'ZA': -.04, 'KA': -.08}); L['brasserie'] = {'logo': out((m, 'a'), *under(m, 'CAFE', 'bodoni', .2, .26, .55, rules=.018)), 'word': out((m, 'a')),
  'mark': out((ring(0, 0, 1, .045, 1.28), 'b'), (ring(0, 0, .9, .018, 1.18), 'b'), (at(text('Z', 'bodoni', 1.15), 0, -.575), 'a'))}
# 2 script
pen = lambda p: cut(p, poly([(bb(p)[2] - .13, -.5), (bb(p)[2] + .1, -.5), (bb(p)[2] + .1, .6), (bb(p)[2] + .02, .42)]))
m = pen(text('Zaika', 'norican', 1, grow=.045)); t = text('CAFE', 'outfit', .17, .5); b = bb(m); L['script'] = {'logo': out((m, 'a'), (tf(t, e=b[2] - w(t) - .02, f=-.46), 'b')), 'word': out((m, 'a')), 'mark': out((ring(0, 0, 1, .05), 'b'), (at(pen(fat(text('Z', 'norican', 1.1), .06)), 0, -.55), 'a'))}
# 3 deco
m = fat(stretch(text('ZAIKA', 'poiret', 1, .04, {'ZA': -.06, 'KA': -.14}), 1.35), .1); L['deco'] = {'logo': out((m, 'a'), *under(m, 'CAFE', 'josefin', .2, .24, 1.6)), 'word': out((m, 'a')),
  'mark': out((cut(poly([(-1, -1), (1, -1), (1, .55), (.55, 1), (-.55, 1), (-1, .55)]), at(fat(stretch(text('Z', 'poiret', 1), 1.25), .12), 0, -.62)), 'a'),)}
# 4 day cafe
m = text('zaika', 'unbounded', 1, -.035); t = text('all day cafe', 'outfit', .2, .02); L['wide'] = {'logo': out((m, 'a'), (tf(t, e=.04, f=1.32), 'b')), 'word': out((m, 'a')), 'mark': out((at(text('z', 'unbounded', 1.5), 0, 0), 'a'),)}
# 5 block
r1 = text('ZA', 'archivoblack', 1, -.02, {'ZA': -.04}); r2 = text('IKA', 'archivoblack', 1, -.02, {'KA': -.08}); r1 = norm(tf(r1, a=2 / w(r1), d=2 / w(r1))); r2 = norm(tf(r2, a=2 / w(r2), d=2 / w(r2))); g = .07
m = join(tf(r2, f=0), tf(r1, f=ht(r2) + g)); H = ht(m); sq = rect(-.2, -.2, 2.4, H + .4); ca = text('CAFE', 'archivoblack', .17, .02); ka = text('KALKA', 'archivoblack', .17, .02)
L['block'] = {'logo': out((m, 'a'), (tf(ca, f=-.28), 'b'), (tf(ka, e=2 - w(ka), f=-.28), 'b')), 'word': out((m, 'a')), 'mark': out((cut(sq, m), 'a'),)}
# 6 bar
m = stretch(text('ZAIKA', 'bevan', 1, .015, {'KA': -.03}), 1.18); W = w(m); c = .13; n = round((W + .5) / c); c = (W + .5) / n
chk = lambda y: [pathops.Path()] and __import__('functools').reduce(join, [rect(-.25 + i * c, y + (j * c), c, c) for i in range(n) for j in (0, 1) if (i + j) % 2 == 0])
t = text('CAFE & KITCHEN', 'bevan', .17, .22); t = at(t, W / 2, -.42); L['bar'] = {'logo': out((m, 'a'), (t, 'b')), 'word': out((m, 'a')), 'check': out((chk(0), 'b')),
  'mark': out((ring(0, 0, 1, .07), 'b'), (at(stretch(text('Z', 'bevan', .95), 1.1), 0, -.52), 'a'))}
# 7 roundel
word = text('Zaika', 'young', 1, -.005); z = at(text('Z', 'young', .82), 0, -.41); disc = ell(0, 0, 1)
seal = cut(cut(cut(disc, ring(0, 0, .945, .022)), ring(0, 0, .64, .022)), join(join(arc('ZAIKA CAFE', 'young', .17, 0, 0, .7, 90, .22), arc('KALKA', 'young', .17, 0, 0, .87, 270, .22, False)), z))
for a in (197, 343): seal = cut(seal, ell(.785 * math.cos(math.radians(a)), .785 * math.sin(math.radians(a)), .035))
L['roundel'] = {'logo': out((tf(seal, a=.95, d=.95, e=-1.35, f=.5), 'b'), (word, 'a')), 'word': out((word, 'a')), 'mark': out((seal, 'a'),)}
# 8 bakery arch
m = text('ZAIKA', 'sansita', 1, .01, {'KA': -.03}); W = w(m); m = warp(m, lambda x, y: (x, y * (1.02 + .42 * (1 - ((x - W / 2) / (W / 2)) ** 2)))); t = text('CAFE & BAKES', 'sansita', .235, .13); t = tf(t, a=W / w(t), d=1)
L['bakery'] = {'logo': out((m, 'a'), (tf(t, f=-.42), 'b')), 'word': out((m, 'a')), 'mark': out((cut(ell(0, 0, 1), at(text('Z', 'sansita', 1.08), 0, -.54)), 'a'),)}
# 9 diner
m = text('ZAIKA', 'racing', 1, .02); W = w(m); sk = math.tan(math.radians(14)); S = []
for i in range(3): y = .06 + i * .33; ln = [1.0, .78, .56][i]; h = .2; S.append(poly([(-.16 - ln + y * sk, y), (-.16 + y * sk, y), (-.16 + (y + h) * sk, y + h), (-.16 - ln + (y + h) * sk, y + h)]))
s = join(join(S[0], S[1]), S[2]); t = text('CAFE  ALL DAY', 'racing', .2, .3); L['diner'] = {'logo': out((s, 'b'), (m, 'a'), (tf(t, e=W - w(t) - .12, f=-.36), 'b')), 'word': out((s, 'b'), (m, 'a')), 'mark': out((tf(s, a=.8, e=.05), 'b'), (tf(text('Z', 'racing', 1), e=.02), 'a'))}
# 10 poster
m = fat(stretch(text('ZAIKA', 'leaguegothic', 1, .02), 1.35), .02); t = text('CAFE', 'leaguegothic', .3, .06); b = bb(m); t = tf(t, 0, 1, -1, 0, b[2] + .4, 0); L['tall'] = {'logo': out((m, 'a'), (t, 'b')), 'word': out((m, 'a')), 'mark': out((cut(rect(-.62, -.85, 1.24, 1.7), at(fat(stretch(text('Z', 'leaguegothic', 1), 1.3), .02), 0, -.65)), 'a'),)}
# poster lettering drawn the same way as the logo
def block(rows, fn, W=2, g=.07):
    p = None; y = 0
    for r in reversed(rows): q = text(r, fn, 1, -.02); q = tf(norm(q), a=W / w(q), d=W / w(q)); q = tf(q, f=y - bb(q)[1]); y += ht(q) + g; p = q if p is None else join(p, q)
    return p
def arch(s, fn, amt=.42, W=None):
    m = text(s, fn, 1, .01); X = w(m); m = warp(m, lambda x, y: (x, y * (1.02 + amt * (1 - ((x - X / 2) / (X / 2)) ** 2)))); return tf(m, a=W / X, d=W / X * 1.0) if W else m
L['block']['extra'] = out((block(['LOADED', 'FRIES', 'ARE', 'HERE'], 'archivoblack'), 'a'))
top = arch('GARLIC', 'sansita', .42, 4); bot = text('BREAD', 'sansita', 1, .01); bot = tf(bot, a=4 / w(bot), d=1.25); L['bakery']['extra'] = out((tf(top, f=1.42), 'a'), (bot, 'a'))
L['tall']['extra'] = out((fat(stretch(text('TACO', 'leaguegothic', 1, .02), 1.75), .02), 'a'))
L['deco']['extra'] = out((fat(stretch(text('COLD', 'poiret', 1, .04), 1.35), .1), 'a'), (at(fat(stretch(text('COFFEE', 'poiret', 1, .04), 1.35), .1), w(text('COLD', 'poiret', 1, .04)) / 2, -1.75), 'a'))
L['wide']['tag'] = out((text('all day cafe', 'outfit', 1, .02), 'b')); L['block']['tag'] = out((text('CAFE   DOSA   PIZZA   SHAKES', 'archivoblack', 1, .08), 'a'))
json.dump(L, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../logos.json'), 'w')); print({k: (v['logo']['w'], v['logo']['h']) for k, v in L.items()})

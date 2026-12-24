"""palms and big leaves, leaflet by leaflet"""
from kit import *
import mathutils as mu
GREENS = ('#2F6B2C', '#3F8436', '#5A9C42'); _M = {}
def green(c):
    if c not in _M or _M[c].name not in bpy.data.materials: _M[c] = mat(c, rough=.38, sss=.08, sssr=.03, coat=.25, coatr=.3)
    return _M[c]
def strip(L, m):  # list of (points across) rows -> sheet
    k = len(L[0]); o = mesh([p for r in L for p in r], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(L) - 1) for j in range(k - 1)], m); return o
def spine(at, az, L, lift, arch, n=26):
    P = [mu.Vector(at)]; e = math.radians(lift * 180) if lift < 1 else math.radians(lift); d0 = mu.Vector((math.cos(az), 0, math.sin(az)))
    for i in range(n): a = e - arch * 2.6 * (i / n); P.append(P[-1] + (d0 * math.cos(a) + mu.Vector((0, math.sin(a), 0))) * L / n)
    return P, d0
def frond(at, az, L, lift, rnd, g=GREENS, arch=.7, flat=False, wide=.34):
    P, d0 = spine(at, az, L, 0.0 if flat else lift, 0.06 if flat else arch); n = len(P) - 1; side = d0.cross(mu.Vector((0, 1, 0))).normalized(); m = [green(c) for c in g]; Q = [[], [], []]
    for i in range(4, 60):
        f = i / 60; q = f * n; j = min(n - 1, int(q)); p = P[j].lerp(P[j + 1], q - j); t = (P[j + 1] - P[j]).normalized(); up = side.cross(t).normalized(); up = up if up.y > 0 else -up; l = L * wide * (math.sin(math.pi * min(1, f * .92 + .06)) ** .55) * (.92 + .16 * rnd.random())
        for s in (-1, 1):
            a = 1.05 - .62 * f + rnd.gauss(0, .04); d = (side * s * math.sin(a) + t * math.cos(a)).normalized(); w = L * .011 * (1.2 if flat else 1.25); rows = []
            for h in range(8): v = h / 7; c = p + d * l * v + up * (.05 * l * math.sin(math.pi * v) - (0.02 if flat else .32) * l * v * v); ww = w * (math.sin(math.pi * min(1, v * .85 + .12)) ** .7) * (1 if v < 1 else .05); rows.append((c - t * ww, c - up * ww * .35, c + t * ww))
            Q[rnd.randrange(3)].append(rows)
    for i in range(3):
        V, F = [], []
        for rows in Q[i]:
            b = len(V); V += [tuple(x) for r in rows for x in r]; F += [(b + a * 3 + c, b + a * 3 + c + 1, b + a * 3 + c + 4, b + a * 3 + c + 3) for a in range(7) for c in range(2)]
        V and mesh(V, F, m[i])
    V = []; r0 = L * .007
    for i, p in enumerate(P): r = r0 * (1.1 - i / n); V += [tuple(p + side * r * math.cos(q) + mu.Vector((0, 1, 0)) * r * math.sin(q)) for q in [2 * math.pi * j / 6 for j in range(6)]]
    mesh(V, [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j) for i in range(n) for j in range(6)], green('#7FA64A'))
def palm(at, h, n, rnd, g=GREENS):
    for i in range(n): az = i * 2.399 + rnd.random() * .4; f = i / n; frond((at[0] + .02 * math.cos(az), at[1], at[2] + .02 * math.sin(az)), az, h * (.8 + .3 * rnd.random()), .47 - .2 * f, rnd, g, .45 + .25 * f)
def paddle(at, az, L, lift, rnd, g=GREENS, arch=.35, flat=False, wide=.2):
    P, d0 = spine(at, az, L, 0.0 if flat else lift, .05 if flat else arch, 40); n = len(P) - 1; side = d0.cross(mu.Vector((0, 1, 0))).normalized(); m = green(rnd.choice(g)); k = 7
    for s in (-1, 1):
        rows = []; cut = 0
        for i in range(8, n + 1):
            f = (i - 8) / (n - 8); w = L * wide * math.sin(math.pi * min(1, f * .93 + .07)) ** .6 * (1.0 if f < 1 else .02); r = []
            if rnd.random() < .1 and len(rows) > 3: strip(rows, m); cut = rnd.uniform(.02, .05); rows = [[p + mu.Vector((d0.x, 0, d0.z)) * L * cut * (q / (k - 1)) for q, p in enumerate(rows[-1])]]
            for j in range(k): v = j / (k - 1); r.append(P[i] + side * s * w * v + (P[min(n, i + 1)] - P[i - 1]).normalized() * w * .35 * v + mu.Vector((0, 1, 0)) * (w * (.35 * v - .5 * v * v) + .008 * L * math.sin(i * 2.2) * v))
            rows.append(r)
        strip([[tuple(p) for p in r] for r in rows], m) if len(rows) > 1 else 0
    V = []
    for i, p in enumerate(P): r = L * .011 * (1.1 - i / n); V += [tuple(p + side * r * math.cos(q) + mu.Vector((0, 1, 0)) * r * math.sin(q)) for q in [2 * math.pi * j / 6 for j in range(6)]]
    mesh(V, [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j) for i in range(n) for j in range(6)], green('#A9C46A'))
def banana(at, h, n, rnd, g=GREENS):
    for i in range(n): az = i * 2.399 + rnd.random() * .5; paddle(at, az, h * (.8 + .3 * rnd.random()), .46 - .12 * i / n, rnd, g, .3 + .2 * i / n)
def trail(at, L, n, rnd, g=GREENS):  # hanging plant
    V = [[], [], []]
    for i in range(n):
        a = rnd.random() * 6.28; l = L * (.45 + .55 * rnd.random()); x, y, z = at; ox, oz = math.cos(a), math.sin(a)
        for j in range(int(l / .035)):
            y_ = y + .06 - j * .035; r = min(.05 + j * .02, .17) + .02 * math.sin(j * .5 + i); p = mu.Vector((x + ox * r, y_, z + oz * r)); d = mu.Vector((rnd.gauss(0, 1), -.7, rnd.gauss(0, 1))).normalized(); s = d.cross(mu.Vector((ox, .3, oz))).normalized(); k = .032 + .02 * rnd.random(); V[rnd.randrange(3)] += [tuple(q) for q in (p, p + d * k + s * k * .62, p + d * k * 2.1, p + d * k - s * k * .62)]
    for q in range(3): V[q] and mesh(V[q], [(i, i + 1, i + 2, i + 3) for i in range(0, len(V[q]), 4)], green(g[q]), False)

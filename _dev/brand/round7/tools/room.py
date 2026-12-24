"""python room.py <brand> <in|out> <out.png> [scale] [samples] : one cafe, seen from inside or from the street. Metres, x right, y up, z to the street."""
import sys, os, json; _a = sys.argv[:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mats import *
from plants import palm, banana, trail
import mathutils as mu
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); K, V_, out = _a[1:4]; SC = float(_a[4]) if len(_a) > 4 else 1; SMP = int(_a[5]) if len(_a) > 5 else 48
TEX = os.environ.get('TEX', '.'); LJ = json.load(open(H + '/logos.json')); IN = V_ == 'in'; ART = H + '/art/'
sc = reset(int(1600 * SC), int(1000 * SC), SMP); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.62 if IN else -.15
sc.cycles.max_bounces = 6; world('#DCE8F5', .9 if IN else .6)
X, D, Hh = 3.6, 8.0, 3.4; rnd = random.Random(11)
steel = mat('#C9CDD0', metal=1, rough=.26); black = mat('#191817', rough=.45); brass = mat('#D9A441', metal=1, rough=.2); copper = mat('#D98A66', metal=1, rough=.2); white = noisy('#F2EFE8', 3, .04, .7)
def tpic(path, sx, sy, ax='xy', rough=.4, emit=0, off=(0, 0)):
    """a picture repeated every sx by sy metres"""
    m = picture(path, emit, rough); N, Lk = m.node_tree.nodes, m.node_tree.links; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / sx, 1 / sy, 1); mp.inputs['Location'].default_value = (off[0], off[1], 0); Lk.new(coords(m, ax), mp.inputs['Vector']); [Lk.new(mp.outputs[0], n.inputs['Vector']) for n in N if n.type == 'TEX_IMAGE']; return m
T = lambda n: f'{TEX}/{K}-{n}.png'
timber = tpic(ART + 'wood.webp', 1.9, 1.4, 'zy', .5); timberx = tpic(ART + 'wood.webp', 1.9, 1.4, 'xy', .5); oak = wood('#B9824C', 'xz', .4); kota = tpic(ART + 'kota.webp', 1.2, 1.2, 'xz', .5); conc = tpic(ART + 'concrete.webp', 2.6, 2.6, 'xy', .75); concz = tpic(ART + 'concrete.webp', 2.6, 2.6, 'zy', .75)
leather = mat('#6B3F22', rough=.42, coat=.15)
Cc = {'chain': dict(ceil='#2B100A', seat=mat('#D92A1A', rough=.35, coat=.3), top=white, leg=steel, wood='#D9A05A', pad=mat('#D92A1A', rough=.4), front='#E2331F', lamp='bun'),
 'source': dict(ceil='#171614', seat=leather, top=mat('#EFEAE0', rough=.3), leg=black, wood='#8A5428', pad=mat('#A8622E', rough=.5), front='#2B2622', lamp='cane'),
 'bowl': dict(ceil='#F4F3EC', seat=mat('#2C7A4E', rough=.6), top=oak, leg=paint('#0E4B34'), wood='#D8AE78', pad=mat('#B7D84B', rough=.5), front='#0E4B34', lamp='bowl'),
 'palm': dict(ceil='#F7D9D2', seat=mat('#12503C', rough=.7, sheen=.6), top=mat('#F6F2EE', rough=.12, coat=.4), leg=copper, wood='#C98A5A', pad=mat('#E8776F', rough=.6), front='#0D3A2C', lamp='copper'),
 'block': dict(ceil='#D8D4CB', seat=mat('#1F5FA8', rough=.6), top=mat('#F4F1EA', rough=.3), leg=black, wood='#7A4524', pad=mat('#D9B67E', rough=.7), front='#1D1D1B', lamp='globe')}[K]
# ---------- shell
fl = {'chain': lambda: checker('#F6EAD6', '#EBD9BC', .4, 'xz', .18), 'source': lambda: bricks('#8F9388', '#A3A698', '#6C6F66', .6, .3, .006, 'xz', .5, .4, .25), 'bowl': lambda: noisy('#D9D4C8', 3, .08, .3), 'palm': lambda: tpic(T('floor'), 2.4, 2.4, 'xz', .15), 'block': lambda: noisy('#A9A69E', 2.2, .14, .32)}[K]()
box((0, -.05, -D / 2), (2 * X, .1, D), fl)
lw = {'chain': tpic(T('wall'), 6.28, Hh, 'zy', .35, 0, (0, 0)), 'source': bricks('#DDBD97', '#D2AF86', '#B89468', .11, .42, .006, 'zy', 0, .45, .5), 'bowl': tpic(T('wall'), 6.28, Hh, 'zy', .25), 'palm': tpic(T('wall'), 6.28, Hh, 'zy', .7), 'block': tpic(T('wall'), 6.28, Hh, 'zy', .22)}[K]
rw = {'chain': lambda: bricks('#FBF4E6', '#F6EDDB', '#D8CBB4', .2, .2, .005, 'zy', 0, .12, .4), 'source': lambda: lw, 'bowl': lambda: bricks('#F7F6F0', '#F1F0E8', '#9DB8A6', .15, .15, .005, 'zy', 0, .1, .4), 'palm': lambda: noisy('#F0AFA8', 2, .04, .8), 'block': lambda: concz}[K]()
bw = {'chain': lambda: bricks('#E2331F', '#D92C19', '#F3D9BE', .2, .2, .006, 'xy', 0, .12, .4), 'source': lambda: timberx, 'bowl': lambda: bricks('#1B6B49', '#155C3E', '#DDE8D8', .15, .15, .005, 'xy', 0, .1, .4), 'palm': lambda: bricks('#FBF7F3', '#F4EFEA', '#CDBBB2', .2, .1, .005, 'xy', .5, .1, .4), 'block': lambda: conc}[K]()
box((-X - .05, Hh / 2, -D / 2), (.1, Hh, D), lw); box((X + .05, Hh / 2, -D / 2), (.1, Hh, D), rw); box((0, Hh / 2, -D - .05), (2 * X + .2, Hh, .1), bw); cm = noisy(Cc['ceil'], 3, .05, .9); box((0, Hh + .3, -D / 2), (2 * X, .1, D), cm)
for q in (-1, 1): box((q * X, Hh + .14, -D / 2), (.05, .32, D), cm)
box((0, Hh + .14, -D), (2 * X, .32, .05), cm)
# ducts and light tracks
du = {'source': black, 'chain': mat('#3A1A12', rough=.5), 'bowl': white, 'palm': copper, 'block': mat('#F6B418', rough=.4)}[K]; rod((2.35, Hh + .02, -.1), (2.35, Hh + .02, -D + .1), .17, du, 24); [lathe([(.19, -.02), (.19, .02)], du, (0, 0, 0), 24) for _ in ()]
for x in (-1.9, .9): box((x, Hh + .06, -3.6), (.04, .04, 6.6), black if K != 'bowl' else white); [rod((x, Hh + .02, z), (x - .06 * (1 if x < 0 else -1), Hh - .14, z), .045, black if K != 'bowl' else white, 14) for z in (-1, -2.6, -4.2, -5.8)]
# ---------- counter
cx, cw, cz = .75, 4.3, -6.0; top = {'chain': steel, 'source': mat('#E5E0D4', rough=.25), 'bowl': oak, 'palm': mat('#F6F2EE', rough=.1, coat=.5), 'block': mat('#EDEAE2', rough=.35)}[K]
if K == 'source':  # rounded stone counter
    P = [(cx - cw / 2 + .5 - .5 * math.cos(a), cz - .35 + .7 * 0 + .35 + .5 * math.sin(a) - .15) for a in [math.pi / 2 * i / 10 for i in range(11)]] + [(cx + cw / 2, cz + .35)]; n = len(P); km = tpic(ART + 'kota.webp', 1.2, 1.2, 'xy', .45); mesh([(x, y, z) for y in (0, 1.05) for x, z in P], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], km, False); mesh([(x, 1.08, z + .05) for x, z in P] + [(cx + cw / 2, 1.08, cz - .5), (cx - cw / 2, 1.08, cz - .5)], [tuple(range(n + 2))], top, False); mesh([(x, y, z + .05) for y in (1.03, 1.08) for x, z in P], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], top, False)
else:
    box((cx, .52, cz), (cw, 1.04, .7), {'chain': bricks('#FBF4E6', '#F6EDDB', '#D8CBB4', .1, .3, .005, 'xy', 0, .12, .4), 'bowl': wood('#D8AE78', 'yx'), 'palm': mat('#12503C', rough=.5), 'block': black}[K], .005); box((cx, 1.06, cz + .02), (cw + .1, .05, .82), top, .008)
    if K == 'chain': quad([(cx - cw / 2, .02, cz + .356), (cx + cw / 2, .02, cz + .356), (cx + cw / 2, .92, cz + .356), (cx - cw / 2, .92, cz + .356)], tpic(T('wall'), 3.4, 1.84, 'xy', .3, 0, (0, .3)))
    if K == 'block': quad([(cx - cw / 2, .04, cz + .356), (cx + cw / 2, .04, cz + .356), (cx + cw / 2, 1.0, cz + .356), (cx - cw / 2, 1.0, cz + .356)], tpic(T('wall'), 4.43, 2.4, 'xy', .25, 0, (.2, .2)))
    if K == 'palm': [rod((cx - cw / 2 + .04 + i * .086, .03, cz + .36), (cx - cw / 2 + .04 + i * .086, 1.02, cz + .36), .036, mat('#12503C', rough=.4) if i == 0 else bpy.data.materials[-1], 10) for i in range(50)]
    if K == 'bowl': [box((cx - cw / 2 + .05 + i * .1, .52, cz + .37), (.045, 1.0, .03), oak) for i in range(43)]
# on the counter
Gm = glass(); gx = cx - 1.25; box((gx, 1.3, cz), (1.2, .44, .5), Gm); box((gx, 1.53, cz), (1.24, .02, .54), Cc['leg']); box((gx, 1.3, cz), (1.16, .012, .46), Gm)
for i in range(16): lathe([(0, 0), (.055, 0), (.075, .04), (.05, .075), (0, .085)], noisy(rnd.choice(['#C98338', '#B8692A', '#E0A95A', '#6B3A1E']), 20, .3), (gx - .5 + (i % 8) * .143, 1.09 if i < 8 else 1.31, cz + .1), 14)
box((cx + .1, 1.24, cz + .05), (.34, .24, .03), black, .01, (-.35, 0, 0)); box((cx + 1.35, 1.34, cz - .02), (.8, .46, .5), steel if K != 'palm' else copper, .04); [box((cx + 1.15 + i * .36, 1.22, cz + .26), (.05, .05, .12), black) for i in range(2)]; [lathe([(.032, 0), (.042, .1)], picture(T('wrap')), (cx + 1.05 + (i % 6) * .11, 1.585, cz + (i // 6) * .12), 14) for i in range(12)]
for i in range(4): lathe([(.04, .28 - i * 0), (.05, .28)], black, (0, -9, 0), 6)
bgm = picture(T('bag'), rough=.8); kb = mat('#C9A276', rough=.9)
for x_, r_ in ((cx + .55, .1), (cx + .78, -.12)):
    box((x_, 1.25, cz + .12), (.2, .33, .11), kb, 0, (0, r_, 0)); q = quad([(-.1, -.165, .057), (.1, -.165, .057), (.1, .165, .057), (-.1, .165, .057)], bgm); q.location = (x_, 1.25, cz + .12); q.rotation_euler = (0, r_, 0)
# back shelf and menu boards
bz = -6.35; box((cx, 2.78, bz - .05), (cw + .5, 1.02, .07), black, .01); W_ = cw + .42; quad([(cx - W_ / 2, 2.78 - W_ * .1083, bz), (cx + W_ / 2, 2.78 - W_ * .1083, bz), (cx + W_ / 2, 2.78 + W_ * .1083, bz), (cx - W_ / 2, 2.78 + W_ * .1083, bz)], picture(T('board'), .85)); [rod((cx + q * 1.9, 3.25, bz), (cx + q * 1.9, Hh + .3, bz), .012, black) for q in (-1, 1)]
for y in (1.45, 1.85): box((cx + .3, y, -D + .16), (cw + .2, .04, .3), oak if K not in ('source',) else wood('#8A5428', 'xz')); [((lathe([(.05, 0), (.06, .1), (.05, .2), (.03, .22)], rnd.choice([mat('#E9E3D6', rough=.4), Cc['pad'], Cc['seat'], mat('#B5653A', rough=.7)]), (cx - 1.75 + i * .2, y + .02, -D + .16), 16)) if rnd.random() < .72 else trail((cx - 1.75 + i * .2, y + .1, -D + .2), .3, 9, rnd)) for i in range(20) if rnd.random() < .9]
box((cx, .5, -D + .3), (cw + .8, 1, .55), steel)
# ---------- chairs, tables, sofa
wd = wood(Cc['wood'], 'xz', .38, (6, 40))
def cushion(at, w, d, m, h=.05): return box((at[0], at[1] + h / 2, at[2]), (w, h, d), m, min(h / 2.2, .03))
def chair(x, z, a, kind=None):  # a: which way it faces (radians, 0 = towards +x)
    kind = kind or {'chain': 'steel', 'source': 'wood', 'bowl': 'wood', 'palm': 'wire', 'block': 'cane'}[K]; n0 = set(bpy.data.objects); L = []
    if kind == 'wood':
        for sz in (-1, 1): L += [rod((.2, 0, sz * .22), (.17, .62, sz * .235), .017, wd), rod((-.24, 0, sz * .2), (-.2, .74, sz * .2), .018, wd), rod((.17, .62, sz * .235), (-.2, .665, sz * .235), .019, wd)]
        P = [(-.2 - .07 * math.sin(math.pi * i / 10), .74, -.24 + .048 * i) for i in range(11)]; V = [(x_ + dx, y_ + dy, z_) for x_, y_, z_ in P for dx, dy in ((-.014, -.075), (.014, -.075), (.014, .075), (-.014, .075))]; mesh(V, [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(10) for j in range(4)], wd); box((-.02, .405, 0), (.42, .03, .42), wd, .006); cushion((-.02, .42, 0), .4, .4, Cc['pad'])
    elif kind == 'cane':  # the V legged chair
        for sz in (-1, 1): L += [rod((.02, .44, sz * .22), (.24, 0, sz * .22), .02, wd, 8), rod((-.02, .44, sz * .22), (-.26, 0, sz * .22), .02, wd, 8), rod((.22, .43, sz * .22), (-.24, .41, sz * .22), .018, wd, 8), rod((-.05, .42, sz * .22), (-.27, .82, sz * .22), .018, wd, 8), rod((.2, .64, sz * .24), (-.2, .64, sz * .24), .02, wd, 8), rod((.12, .22, sz * .22), (.16, .64, sz * .24), .015, wd, 8)]
        cn = checker('#E0BE88', '#C99F62', .018, 'xz', .7); box((-.01, .43, 0), (.42, .015, .42), cn); b = box((-.235, .7, 0), (.015, .22, .42), checker('#E0BE88', '#C99F62', .018, 'zy', .7)); b.rotation_euler = (0, 0, .45); [rod((-.2 - i * .08, .6 + i * .2, -.22), (-.2 - i * .08, .6 + i * .2, .22), .016, wd, 8) for i in (0, 1)]
    elif kind == 'steel':
        for sz in (-1, 1): rod((.2, 0, sz * .2), (.16, .44, sz * .17), .012, Cc['leg']); rod((-.22, 0, sz * .2), (-.17, .44, sz * .17), .012, Cc['leg']); rod((-.17, .44, sz * .17), (-.24, .84, sz * .16), .012, Cc['leg'])
        cushion((0, .43, 0), .4, .4, Cc['pad'], .055); b = box((-.225, .73, 0), (.045, .24, .38), Cc['pad'], .02); b.rotation_euler = (0, 0, .16)
    else:
        for sz in (-1, 1): rod((.18, 0, sz * .18), (.12, .44, sz * .13), .009, copper); rod((-.2, 0, sz * .18), (-.12, .44, sz * .13), .009, copper)
        n = 26; F = lambda u, v: ((-.05 - .2 * v ** 1.2) * math.cos(u) * (1) + .0, .45 + .36 * v * max(0, math.cos(u / 1.7)) ** .7, .22 * math.sin(u)); [rod(F(-1.9 + 3.8 * i / n, 0), F(-1.9 + 3.8 * i / n, 1), .005, copper, 6) for i in range(n + 1)]; Q = [F(-1.9 + 3.8 * i / n, 1) for i in range(n + 1)]; [rod(Q[i], Q[i + 1], .009, copper, 8) for i in range(n)]; lathe([(0, .44), (.2, .44), (.22, .47), (.2, .5), (0, .505)], Cc['pad'], (0, 0, 0), 30)
    M = mu.Matrix.Translation((x, .001, z)) @ mu.Matrix.Rotation(a, 4, 'Y')
    for o in set(bpy.data.objects) - n0: o.matrix_world = M @ o.matrix_basis
cup = picture(T('wrap'), rough=.4)
def dress(x, z, y=.745):
    lathe([(.029, 0), (.041, .11)], cup, (x + .13, y, z + .1), 24); lathe([(.043, .108), (.043, .118), (0, .122)], mat('#F4F1EA', rough=.3), (x + .13, y, z + .1), 24)
    if rnd.random() < .8: m = picture(T('menu'), rough=.6); a = rnd.uniform(-.4, .4); q = quad([(-.105, 0, .148), (.105, 0, .148), (.105, 0, -.148), (-.105, 0, -.148)], m); q.location = (x - .1, y + .003, z - .02); q.rotation_euler = (0, a + 1.57, 0)
    lathe([(.03, 0), (.035, .07), (.03, .07)], mat('#D9D4C8', rough=.5), (x - .02, y, z - .2), 16); trail((x - .02, y + .08, z - .2), .06, 8, rnd)
def table(x, z, w=.66, d=.66, rd=False):
    lathe([(0, .71), (w / 2, .71), (w / 2, .74), (0, .74)], Cc['top'], (x, 0, z), 48) if rd else box((x, .727, z), (w, .032, d), Cc['top'], .006); rod((x, .02, z), (x, .71, z), .028, Cc['leg'], 14); lathe([(.22, 0), (.22, .015), (.03, .03)], Cc['leg'], (x, 0, z), 36); dress(x, z)
sm = Cc['seat']; L0, L1 = -5.1, -.7  # long sofa on the left wall
box((-X + .28, .2, (L0 + L1) / 2), (.5, .4, L1 - L0), {'source': timber, 'bowl': wood('#D8AE78', 'zy'), 'chain': black, 'palm': copper, 'block': concz}[K]); n = int((L1 - L0) / (.55 if K != 'source' else .16))
cushion((-X + .3, .4, (L0 + L1) / 2), .54, L1 - L0, sm, .09)
for i in range(n): u = (L1 - L0) / n; box((-X + .08, .72, L0 + u * (i + .5)), (.12, .46, u - .006), sm, .03)
if K == 'source': box((-X + .06, .99, (L0 + L1) / 2), (.1, .05, L1 - L0), timber); box((-X + .06, 1.02, (L0 + L1) / 2), (.05, .012, L1 - L0), glow('#FFD9A0', 9))
for z in (-1.25, -2.4, -3.55, -4.7): table(-X + .95, z); chair(-X + 1.5, z + rnd.uniform(-.05, .05), math.pi + rnd.uniform(-.25, .25))
# right side
def pot(x, z, r=.24, h=.46, m=None): lathe([(0, 0), (r * .72, 0), (r, h), (r * .93, h), (r * .9, h - .05), (0, h - .05)], m or {'source': kota, 'chain': paint('#FFB51B'), 'bowl': white, 'palm': copper, 'block': paint('#F6B418')}[K], (x, 0, z), 40)
if K == 'source':  # long rounded planter in stone, full of palms
    x0, z0, z1, r = 1.65, -4.1, -2.0, .36; P = [(x0 + r * math.cos(a), z1 + r * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]] + [(x0 - r * math.cos(a), z0 - r * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]; n = len(P); km = tpic(ART + 'kota.webp', 1.2, 1.2, 'zy', .5); mesh([(x, y, z) for y in (0, .72) for x, z in P], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], km, False); mesh([(x0 + (x - x0) * f, .72, z) for f in (1, .8) for x, z in P], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], km, False); mesh([(x, .66, z) for x, z in P], [tuple(range(n))], mat('#2C1D12', rough=1), False)
    for i, z in enumerate((-4.1, -3.4, -2.7, -2.05)): palm((x0, .66, z), 1.0, 9, rnd)
    for z in (-1.6, -2.8, -4.0): table(X - .75, z); chair(X - .75, z + .55, math.pi / 2); chair(X - .75, z - .55, -math.pi / 2)
    m = tpic(T('wall'), 1.0, 1.0, 'zy'); quad([(-X + .02, 1.25, L) for L in ()] or [(-X + .012, 1.12, -1.7), (-X + .012, 1.12, -4.3), (-X + .012, 3.1, -4.3), (-X + .012, 3.1, -1.7)][::-1], tpic(T('wall'), 3.66, 1.98, 'zy', .5, 0, (.2, .43))); [box((-X + .02, 2.11, z), (.05, 2.0, .02), glow('#FFD49A', 8)) for z in (-1.68, -4.32)]
else:
    for z in ((-1.7, -3.7) if K != 'chain' else ()): table(1.75, z, .8, .8, K in ('palm', 'bowl')); [chair(1.75 + .62 * math.cos(a), z - .62 * math.sin(a), a + math.pi) for a in ((.2, 1.7, 3.2, 4.8) if K != 'block' else (0, math.pi, math.pi / 2, -math.pi / 2))]
    if K == 'chain':  # booths
        for z in (-1.0, -2.6, -4.2): [box((X - .7, .24, z + q * .55), (1.35, .4, .42), sm, .03) or box((X - .7, .82, z + q * .76), (1.35, .85, .1), sm, .03) for q in (-1, 1)]; box((X - .7, .73, z), (1.2, .035, .6), white, .01); rod((X - .7, 0, z), (X - .7, .72, z), .04, steel); dress(X - .95, z)
        q = quad([(X - .01, 1.45, -1.3), (X - .01, 1.45, -4.1), (X - .01, 3.0, -4.1), (X - .01, 3.0, -1.3)][::1], mat('#E2331F', rough=.3)); letters(LJ['chain-mark'], (X - .03, 2.22, -2.7), 1.25, {'a': glow('#FFF1DA', 1.6), 'b': glow('#FFB51B', 1.8)}, .05, .004, (0, -math.pi / 2, 0), 'h')
    if K == 'bowl':  # trellis wall and ceiling with hanging plants
        gm = paint('#1B6B49'); [rod((X - .12, 0.0, z), (X - .12, Hh, z), .011, gm, 6) for z in [-.4 - i * .3 for i in range(17)]]; [rod((X - .12, y, -.4), (X - .12, y, -5.2), .011, gm, 6) for y in [.1 + i * .3 for i in range(12)]]; [trail((X - .2, rnd.uniform(1.3, 3.3), -.5 - i * .27), rnd.uniform(.5, 1.3), 16, rnd) for i in range(18)]
        [rod((-1.4, Hh - .12, z), (X, Hh - .12, z), .013, gm, 6) for z in [-.6 - i * .5 for i in range(10)]]; [rod((x, Hh - .12, -.6), (x, Hh - .12, -5.1), .013, gm, 6) for x in [-1.4 + i * .5 for i in range(11)]]; [trail((rnd.uniform(-1.3, 3.2), Hh - .12, rnd.uniform(-5, -.9)), rnd.uniform(.35, .8), 15, rnd) for i in range(26)]
        pot(X - .45, -5.1); banana((X - .45, .4, -5.1), 1.6, 8, rnd); pot(X - .5, -.8); palm((X - .5, .4, -.8), 1.35, 11, rnd)
    if K == 'palm': [(pot(x, z), (palm if i % 2 else banana)((x, .4, z), h, 11, rnd)) for i, (x, z, h) in enumerate(((X - .5, -.9, 1.6), (X - .5, -2.7, 1.7), (X - .45, -4.7, 1.7), (-X + .4, -5.6, 1.6), (-1.75, -6.4, 1.3)))]
    if K == 'block':
        [lathe([(.17, 0), (.17, Hh + .3)], paint('#F6B418'), (x, 0, z), 40) for x, z in ((2.75, -2.75),)]; [(pot(x, z), palm((x, .4, z), h, 11, rnd)) for x, z, h in ((X - .5, -.9, 1.5), (X - .45, -5.0, 1.5), (.05, -5.0, 1.0))]
        for i, (c, y0, y1, z0, z1) in enumerate((('#D8412B', 1.2, 2.2, -1.5, -2.5), ('#F6B418', 2.2, 3.2, -2.5, -3.5), ('#1F5FA8', 1.2, 2.2, -3.5, -4.5), ('#F7F4EC', 2.2, 3.2, -4.5, -5.5), ('#2E7D5B', 1.2, 2.2, -2.5, -3.5))): box((X - .02, (y0 + y1) / 2, (z0 + z1) / 2), (.05, y1 - y0 - .02, abs(z1 - z0) - .02), paint(c), .004)
# ---------- sign over the counter / on the back wall
if K == 'palm':
    nm = glow('#FF4F77', 9)
    for i, y in enumerate((2.0, 1.62)): pass
def neon(k, at, w, rot=(0, 0, 0)): letters(LJ[k], at, w, {'a': glow('#FF3F70', 1.7)}, .008, .0006, rot)
bx, by, bz_ = -2.62, 2.05, -D + .02
if K == 'palm': neon('palm-neon0', (bx - .1, 2.16, bz_), 1.35); neon('palm-neon1', (bx - .06, 1.68, bz_), 1.45)
elif K == 'chain': letters(LJ['chain-mark'], (bx, by, bz_), 1.25, {'a': glow('#FFF1DA', 1.0), 'b': glow('#FFB51B', 1.2)}, .06)
elif K == 'source': letters(LJ['source'], (bx, by, bz_), 1.6, {'a': black, 'b': paint('#4F7A36')}, .04)
elif K == 'bowl': letters(LJ['bowl'], (bx, by, bz_), 1.45, {'a': paint('#F6F3E6'), 'b': paint('#C9E265')}, .05)
else:
    for i, (b, f) in enumerate((('#F6B418', '#1D1D1B'), ('#1F5FA8', '#F7F4EC'), ('#D8412B', '#F7F4EC'), ('#F7F4EC', '#1D1D1B'), ('#2E7D5B', '#F7F4EC'))): box((bx + (i - 2) * .34, by, bz_ + .02), (.335, .34, .06), paint(b), .003); letters(LJ[f'block-{i}'], (bx + (i - 2) * .34, by, bz_ + .055), .19, {'a': paint(f)}, .015, .002, (0, 0, 0), 'h')
if K == 'block': [(box((cx - 1.6 + i * .8 - 0, 0, 0), (.01, .01, .01), black)) for i in ()]
# ---------- lamps
def lamp(x, z, y=2.35):
    k = Cc['lamp']; rod((x, y + .1, z), (x, Hh + .25, z), .006, black, 6)
    if k == 'bun': lathe([(.30, 0), (.31, .05), (.28, .15), (.2, .23), (.08, .275), (0, .28)], mat('#E9A23B', rough=.25, coat=.5), (x, y, z), 40); lathe([(.29, .0), (0, .01)], glow('#FFE7BE', 3), (x, y, z), 40)
    elif k == 'cane': lathe([(.13, 0), (.155, .1), (.155, .28), (.13, .36), (.05, .37)], mat('#F0C88C', emit=1.1, ecol='#FFC273', rough=.8), (x, y, z), 40); [lathe([(.157 - .02 * abs(i - 5) / 5, .02 + i * .032), (.16 - .02 * abs(i - 5) / 5, .028 + i * .032)], mat('#A8733A', rough=.8), (x, y, z), 40) for i in range(11)]
    elif k == 'bowl': lathe([(.34, 0), (.32, .08), (.24, .17), (.11, .22), (.11, .25), (0, .25)], paint(rnd.choice(['#F2583E', '#FFC93C', '#C9E265'])), (x, y, z), 44); lathe([(.33, .0), (0, .01)], glow('#FFF3DA', 3), (x, y, z), 40)
    elif k == 'copper': lathe([(.05, .34), (.055, .26), (.1, .2), (.19, .06), (.2, 0)], copper, (x, y, z), 40); ball((x, y + .05, z), .07, glow('#FFE0B0', 12))
    else: ball((x, y + .1, z), .15, glow('#FFF0D6', 3.2)); lathe([(.05, .24), (.05, .3), (0, .3)], black, (x, y, z))
    l = bpy.data.lights.new('p', 'POINT'); l.energy = 30; l.color = hexc('#FFD9A8')[:3]; l.shadow_soft_size = .12; o = bpy.data.objects.new('p', l); sc.collection.objects.link(o); o.location = (x, y - .22, z)
for z in (-1.25, -2.4, -3.55, -4.7): lamp(-X + .95, z)
[lamp(x, z, 2.45) for x, z in ({'chain': ((X - .7, -1.0), (X - .7, -2.6), (X - .7, -4.2)), 'source': ((X - .75, -1.6), (X - .75, -2.8), (X - .75, -4.0))}.get(K) or ((1.75, -1.7), (1.75, -3.7)))]; lamp(cx - 1.4, cz + .2, 2.02) if K == 'x' else None
area((0, Hh + .2, -3.0), 5, 210 if K != 'source' else 160, '#FFE6C8', (0, 0, -3.0), 4.5); area((cx, Hh + .1, -7.2), 4, 90, '#FFE6C8', (cx, 1, -7.6), .8); area((0, 3.0, -.6), 5, 60, '#FFEFD9', (-2, 1.6, -5), .4); area((-1.5, Hh + .1, -2.6), .5, 70, '#FFDDB0', (-X, 1.7, -2.6), 4.5)
# ---------- the front
fr_ = paint(Cc['front']) if K != 'source' else black
if not IN:
    F = 1.15; T0 = 3.3; stone = bricks('#A8A39A', '#B8B3A9', '#77736B', .8, .5, .008, 'xz', .5, .75, .3); box((0, -.08, 2.6), (40, .16, 5.2), stone, .01); box((0, -.2, 12), (40, .1, 14), noisy('#4A4A4D', 30, .3, .9))
    up = {'chain': lambda: noisy('#EBDCC2', 3, .06, .9), 'source': lambda: bricks('#A65A3C', '#93492F', '#C9B8A4', .23, .075, .007), 'bowl': lambda: noisy('#ECEAE0', 3, .06, .9), 'palm': lambda: noisy('#F3C5BC', 3, .05, .9), 'block': lambda: conc}[K](); box((0, 6.2, -.1), (2 * X + .3, 3.6, .3), up)
    for q in (-1, 1): box((q * (X + 4.15), 4, -.15), (8, 8, .4), noisy('#C9C2B4' if q < 0 else '#BDB7AC', 3, .08, .9)); [box((q * (X + 2.4), .1 + i * .105, .1), (3.3, .1, .05), mat('#8E9296', rough=.45, metal=.6), .015) for i in range(26)]
    for x in (-2.3, 0, 2.3): box((x, 5.75, .04), (1.3, 1.6, .1), black, .01); quad([(x - .6, 5.0, .1), (x + .6, 5.0, .1), (x + .6, 6.5, .1), (x - .6, 6.5, .1)], mat('#26313C', rough=.05)); box((x, 5.75, .11), (.04, 1.5, .02), black)
    box((0, T0 + F / 2, .1), (2 * X + .3, F, .5), fr_, .01); u = 2 * X + .26; quad([(-u / 2, T0 + .05, .356), (u / 2, T0 + .05, .356), (u / 2, T0 + .05 + u * .1375, .356), (-u / 2, T0 + .05 + u * .1375, .356)], picture(T('fasc'), rough=.45)); y = T0 + .05 + u * .06875; z = .37
    if K == 'chain': letters(LJ['chain'], (0, y, z), 2.95, {'a': mat('#FFF1DA', rough=.3, emit=.35, ecol='#FFF1DA'), 'b': mat('#FFB51B', rough=.3, emit=.3, ecol='#FFB51B')}, .08)
    elif K == 'source': letters(LJ['source'], (0, y, z), 3.7, {'a': black, 'b': paint('#4F7A36')}, .05)
    elif K == 'bowl': letters(LJ['bowl'], (0, y, z), .84, {'a': paint('#F6F3E6'), 'b': paint('#C9E265')}, .05, .004, (0, 0, 0), 'h')
    elif K == 'palm': letters(LJ['palm'], (0, y, z), 2.0, {'a': paint('#0D3A2C')}, .05)
    else:
        for i, (b, f) in enumerate((('#F6B418', '#1D1D1B'), ('#1F5FA8', '#F7F4EC'), ('#D8412B', '#F7F4EC'), ('#F7F4EC', '#1D1D1B'), ('#2E7D5B', '#F7F4EC'))): s_ = u * .1375 * 1.12; x = (i - 2) * s_; box((x, y, z + .06), (s_ - .01, s_, .16), paint(b), .006); letters(LJ[f'block-{i}'], (x, y, z + .145), s_ * .56, {'a': paint(f)}, .03, .003, (0, 0, 0), 'h')
    # glazing: thin frames, a door in the middle right
    for x in (-X - .07, -1.3, .1, 1.3, X + .07): box((x, T0 / 2, .05), (.07 if abs(x) < 3 else .2, T0, .14), fr_, .004)
    for a, b in ((-X, -1.3), (-1.3, .1), (1.3, X)): box(((a + b) / 2, .05, .05), (b - a, .1, .14), fr_); quad([(a, .1, .05), (b, .1, .05), (b, T0, .05), (a, T0, .05)], Gm)
    box((0, 2.45, .05), (2 * X, .06, .12), fr_); quad([(.1, 2.48, .05), (1.3, 2.48, .05), (1.3, T0, .05), (.1, T0, .05)], Gm)
    quad([(.17, .06, .05), (1.23, .06, .05), (1.23, 2.42, .05), (.17, 2.42, .05)], Gm); [box((x, 1.24, .05), (.07, 2.36, .06), fr_) for x in (.17, 1.23)]; [box((.7, y_, .05), (1.0, .08, .06), fr_) for y_ in (.1, 2.38)]; rod((.3, .8, .13), (.3, 1.6, .13), .016, brass if K != 'palm' else copper)
    for x, h, f in ((-X + .1, 1.5, palm), (X - .1, 1.5, palm)): pot(x, .85, .28, .55); f((x, .5, .85), h, 12, rnd)
    for x in (-2.3,): lathe([(0, .71), (.34, .71), (.34, .74), (0, .74)], Cc['top'], (x, 0, 1.3), 48); rod((x, 0, 1.3), (x, .71, 1.3), .028, Cc['leg']); lathe([(.22, 0), (.22, .015), (.03, .03)], Cc['leg'], (x, 0, 1.3), 36); chair(x - .6, 1.3, 0); chair(x + .6, 1.3, math.pi); lathe([(.029, 0), (.041, .11)], cup, (x + .1, .742, 1.35), 24)
    q = lambda x, y, z: (2.35 + x, y, 1.5 + z); quad([q(-.36, .06, .2), q(.36, .06, .2), q(.36, .96, 0), q(-.36, .96, 0)], picture(T('post'))); quad([q(.38, .04, .19), q(-.38, .04, .19), q(-.38, .98, -.012), q(.38, .98, -.012)], black); quad([q(-.38, .04, .194), q(.38, .04, .194), q(.38, .98, -.006), q(-.38, .98, -.006)], black)
    sun((-50, -32, 0), 3.4, '#FFF1DC', 1.2); area((6, 7, 12), 8, 420, '#E8F0FF', (0, 2, 0))
else:
    area((0, 1.9, .5), 7, 170, '#EAF2FF', (0, 1.4, -4), 3.0); box((0, 4, 14), (1, 1, 1), black)
def cam(loc, at, fov):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'HORIZONTAL'; c.angle = math.radians(fov); o.location = loc; z = (mu.Vector(loc) - mu.Vector(at)).normalized(); x = mu.Vector((0, 1, 0)).cross(z).normalized(); o.rotation_euler = mu.Matrix((x, z.cross(x), z)).transposed().to_euler(); c.clip_start = .05; c.shift_y = 0
if IN: cam(*{'source': ((1.05, 1.6, .5), (-1.05, 1.52, -6)), 'chain': ((1.5, 1.6, .5), (-.9, 1.5, -6))}.get(K, ((1.35, 1.6, .5), (-.95, 1.5, -6))), 69)
else: cam((2.6, 1.9, 11.4), (0, 2.2, 0), 44)
render(out); print('ok room', K, V_)

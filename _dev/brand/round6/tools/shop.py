"""python shop.py <brand> <out.png> [scale] [samples] : the shopfront. Metres, x right, y up, z towards the street."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from PIL import Image
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); K, out = sys.argv[1:3]; SC = float(sys.argv[3]) if len(sys.argv) > 3 else 1; SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 72
TEX = os.environ.get('TEX', '.'); B = json.load(open(H + '/brands.json'))[K]; LJ = json.load(open(H + '/logos.json')); LG = LJ[K]; c, s = B['c'], B['shop']; dusk = s['sky'] == 'dusk'; rnd = random.Random(B['n'])
sc = reset(int(1600 * SC), int(1000 * SC), SMP); sc.view_settings.exposure = .35 if dusk else -.2
world('#5A7299' if dusk else '#D5E4F7', .5 if dusk else .5)
# --- materials with real-world scale -------------------------------------------------
def coords(m, ax='xy', k=1):
    N, Lk = m.node_tree.nodes, m.node_tree.links; g = N.new('ShaderNodeNewGeometry'); a = N.new('ShaderNodeSeparateXYZ'); b = N.new('ShaderNodeCombineXYZ'); Lk.new(g.outputs['Position'], a.inputs[0])
    for i, q in enumerate(ax): Lk.new(a.outputs['xyz'.index(q)], b.inputs[i])
    v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[3].default_value = k; Lk.new(b.outputs[0], v.inputs[0]); return v.outputs[0]
def bump(m, src, k=.3, d=.01):
    n = m.node_tree.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = k; n.inputs['Distance'].default_value = d; m.node_tree.links.new(src, n.inputs['Height']); m.node_tree.links.new(n.outputs[0], bsdf(m).inputs['Normal'])
def shade(h, f): h = h.lstrip('#'); return '#' + ''.join(f'{max(0, min(255, int(int(h[i:i+2], 16) * f))):02x}' for i in (0, 2, 4))
def bricks(c1, c2, mortar, w, h, gap, ax='xy', off=.5, rough=.8, b=.5):
    m = mat(c1, rough=rough); t = m.node_tree.nodes.new('ShaderNodeTexBrick'); t.offset = off; I = t.inputs
    I['Color1'].default_value = hexc(c1); I['Color2'].default_value = hexc(c2); I['Mortar'].default_value = hexc(mortar); I['Scale'].default_value = 1; I['Brick Width'].default_value = w; I['Row Height'].default_value = h; I['Mortar Size'].default_value = gap; I['Mortar Smooth'].default_value = .1
    m.node_tree.links.new(coords(m, ax), I['Vector']); m.node_tree.links.new(t.outputs['Color'], bsdf(m).inputs['Base Color'])
    inv = m.node_tree.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; m.node_tree.links.new(t.outputs['Fac'], inv.inputs[1]); bump(m, inv.outputs[0], b, .006); return m
def noisy(col, k=6, amt=.12, rough=.85, ax='xy', b=.15):
    m = mat(col, rough=rough); N, Lk = m.node_tree.nodes, m.node_tree.links; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = k; n.inputs['Detail'].default_value = 8; Lk.new(coords(m, 'xyz'), n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = hexc(shade(col, 1 - amt)); r.color_ramp.elements[1].color = hexc(shade(col, 1 + amt * .4)); Lk.new(n.outputs[0], r.inputs[0]); Lk.new(r.outputs[0], bsdf(m).inputs['Base Color']); bump(m, n.outputs[0], b, .01); return m
def wood(col='#A5672F', ax='xy', rough=.45, st=(1.2, 22)):
    m = mat(col, rough=rough); N, Lk = m.node_tree.nodes, m.node_tree.links; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (st[0], st[1], 1); Lk.new(coords(m, ax), mp.inputs['Vector']); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 6; Lk.new(mp.outputs[0], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = hexc(shade(col, .62)); r.color_ramp.elements[1].color = hexc(shade(col, 1.12)); Lk.new(n.outputs[0], r.inputs[0]); Lk.new(r.outputs[0], bsdf(m).inputs['Base Color']); return m
def checker(a, b, size, ax='xz', rough=.2):
    m = mat(a, rough=rough); t = m.node_tree.nodes.new('ShaderNodeTexChecker'); t.inputs['Color1'].default_value = hexc(a); t.inputs['Color2'].default_value = hexc(b); t.inputs['Scale'].default_value = 1 / size; m.node_tree.links.new(coords(m, ax), t.inputs['Vector']); m.node_tree.links.new(t.outputs[0], bsdf(m).inputs['Base Color']); return m
def paint(col, rough=.32): return mat(col, rough=rough, coat=.25, coatr=.15)
def glow(col, k): return mat(col, emit=k, ecol=col, rough=.6)
def picture(path, emit=0, rough=.5):
    m = mat('#ffffff', rough=rough); n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.abspath(path)); m.node_tree.links.new(n.outputs[0], bsdf(m).inputs['Base Color'])
    if emit: m.node_tree.links.new(n.outputs[0], bsdf(m).inputs['Emission Color']); bsdf(m).inputs['Emission Strength'].default_value = emit
    return m
def quad(p, m):  # p: bottom-left, bottom-right, top-right, top-left
    o = mesh(p, [(0, 1, 2, 3)], m, False); u = o.data.uv_layers.new()
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = q
    return o
def glass():
    m = bpy.data.materials.new('glass'); m.use_nodes = True; N, Lk = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); mx = N.new('ShaderNodeMixShader'); t = N.new('ShaderNodeBsdfTransparent'); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.35
    Lk.new(f.outputs[0], mx.inputs[0]); Lk.new(t.outputs[0], mx.inputs[1]); Lk.new(g.outputs[0], mx.inputs[2]); Lk.new(mx.outputs[0], o.inputs[0]); return m
def lathe(prof, m, at=(0, 0, 0), n=28):
    V = [(at[0] + r * math.sin(2 * math.pi * i / n), at[1] + y, at[2] + r * math.cos(2 * math.pi * i / n)) for r, y in prof for i in range(n)]; return mesh(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], m)
def rod(a, b, r, m, n=10):
    import mathutils as mu
    a, b = mu.Vector(a), mu.Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); V = [p + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * r for p in (a, b) for i in range(n)]; return mesh([tuple(x) for x in V], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
def ball(at, r, m): return lathe([(r * math.sin(math.pi * i / 14) + 1e-4, -r * math.cos(math.pi * i / 14)) for i in range(15)], m, at)
def letters(L, at, size, mats, depth=.05, bev=.004, rot=(0, 0, 0), by='w'):
    """logo outlines -> solid sign letters. size = metres wide (or tall)"""
    k = size / L[by]; obs = []
    for p in L['parts']:
        cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth / 2; cu.bevel_depth = bev
        for q in p['poly']:
            sp = cu.splines.new('POLY'); sp.points.add(len(q) - 1); sp.use_cyclic_u = True
            for i, (x, y) in enumerate(q): sp.points[i].co = (x * k, y * k, 0, 1)
        o = bpy.data.objects.new('l', cu); sc.collection.objects.link(o); cu.materials.append(mats[p['role']]); o.rotation_euler = rot; o.location = (at[0], at[1], at[2] + (depth / 2 + bev if not any(rot) else 0)); obs.append(o)
    return obs
# --- the street ----------------------------------------------------------------------
stone = bricks('#A8A39A', '#B8B3A9', '#77736B', .8, .5, .008, 'xz', .5, .75, .3); asphalt = noisy('#4A4A4D', 30, .3, .9)
box((0, -.08, 2.0), (30, .16, 4.0), stone, .01); box((0, -.12, 4.08), (30, .16, .16), noisy('#BDB8AE', 8, .15), .015); box((0, -.24, 9), (30, .1, 10), asphalt)
W2 = 3.3; TOP = 3.05; wc = s['wallc']
wallm = {'brick': lambda: bricks(wc, shade(wc, .82), shade(wc, .7) if wc < '#7' else '#CFC5B6', .23, .075, .007), 'plaster': lambda: noisy(wc, 3, .08, .9), 'concrete': lambda: noisy(wc, 2.2, .16, .8, b=.1)}[s['wall']]()
FH = s['FH']; FT = TOP + FH
for sx in (-1, 1): box((sx * (W2 + 3.5), 3, -.15), (7, 6, .3), wallm)
box((0, (TOP + 6.6) / 2, -.16), (2 * W2, 6.6 - TOP, .3), wallm); box((0, 6.35, .0), (30, .12, .5), noisy(shade(wc, .9), 4, .1))
for x in (-2.0, 0, 2.0):  # flat above
    if not s['mural']: box((x, FT + 1.35, -.02), (.95, 1.35, .12), paint('#E9E4DA'), .01); quad([(x - .4, FT + .75, .045), (x + .4, FT + .75, .045), (x + .4, FT + 1.95, .045), (x - .4, FT + 1.95, .045)], mat('#1B2430', rough=.05)); box((x, FT + 1.35, .05), (.04, 1.2, .03), paint('#E9E4DA')); box((x, FT + .64, .06), (1.1, .07, .2), noisy('#D8D2C6'))
def plate(path, x, y, w, z, flip=False, n=4):
    """a picture cut out of board: x,y = top left, w = width"""
    im_ = Image.open(path); h = w * im_.size[1] / im_.size[0]; m = picture(path); nt = m.node_tree; tx = [q for q in nt.nodes if q.type == 'TEX_IMAGE'][0]; tx.extension = 'CLIP'; nt.links.new(tx.outputs['Alpha'], bsdf(m).inputs['Alpha']); a, b = (x + w, x) if flip else (x, x + w)
    for i in range(n): quad([(a, y - h, z + i * .012), (b, y - h, z + i * .012), (b, y, z + i * .012), (a, y, z + i * .012)], m)
ART = H + '/art/'
if s['mural']: quad([(-W2, FT + .02, .006), (W2, FT + .02, .006), (W2, FT + .02 + 2 * W2 * 900 / 2400, .006), (-W2, FT + .02 + 2 * W2 * 900 / 2400, .006)], picture(f'{TEX}/{K}-mural.png', rough=.9))
# neighbours: plain closed shutters
sh = mat('#8E9296', rough=.45, metal=.6)
for sx in (-1, 1):
    for i in range(26): box((sx * 5.35, .1 + i * .105, .02), (3.1, .1, .05), sh, .015)
    box((sx * 5.35, 3.15, .08), (3.4, .55, .16), noisy('#B9B2A6', 4, .1), .01)
# --- the shop ------------------------------------------------------------------------
steel = mat('#C9CDD0', metal=1, rough=.28); FR = steel if s['front'] == 'steel' else paint(s['front']); fr2 = steel if s['front'] == 'steel' else paint(shade(s['front'], .8) if s['front'] != '#EDEBE6' else '#D9D6CE')
Z = .06; lay = {'C': (-.62, .62), 'L': (-2.75, -1.55), 'R': (1.55, 2.75)}[s['layout']]; BASE = .62
box((0, TOP + .02, Z), (2 * W2, .14, .34), FR, .008)
for x in (-W2 + .14, W2 - .14): box((x, TOP / 2, Z), (.28, TOP, .32), FR, .008); box((x, .14, Z + .01), (.31, .28, .36), fr2, .008); box((x, TOP - .2, Z + .01), (.31, .1, .36), fr2, .008); s['front'] != 'steel' and box((x, TOP / 2, Z + .165), (.14, TOP - 1.0, .02), fr2, .006)
tl = bricks(s['tile'], shade(s['tile'], .93), '#8C867C' if s['tile'] > '#8' else '#D9D2C4', .2, .075, .004, off=.5, rough=.12, b=.35) if 'tile' in s else None
G = glass(); wins = [(-W2 + .28, lay[0]), (lay[1], W2 - .28)]
for a, b in wins:
    if b - a < .3: b - a > .01 and box(((a + b) / 2, TOP / 2, Z), (b - a, TOP, .26), FR, .005); continue
    box(((a + b) / 2, BASE / 2, Z), (b - a, BASE, .24), tl or FR, .005); box(((a + b) / 2, BASE + .02, Z + .03), (b - a, .06, .34), FR, .008)
    if K in ('cats', 'mount', 'flower', 'jungle', 'quilt', 'market'):
        q_ = quad([(a, .03, Z + .125), (b, .03, Z + .125), (b, BASE - .01, Z + .125), (a, BASE - .01, Z + .125)], picture(f'{TEX}/{K}-riser.png', rough=.3)); U = [(a + W2) / (2 * W2), (b + W2) / (2 * W2)]
        for i, (u_, v_) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): q_.data.uv_layers[0].data[i].uv = (U[u_], v_ * .8)
        if K == 'market':  # a real sloping fruit stand on the pavement
            sm_ = picture(ART + 'market-crates.webp', rough=.5); w_ = (b - a) - .1; hh_ = 1.05; q_ = quad([(a + .05, .22, Z + .95), (b - .05, .22, Z + .95), (b - .05, .98, Z + .2), (a + .05, .98, Z + .2)], sm_); r_ = w_ / hh_ * 1113 / 1714
            for i, (u_, v_) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): q_.data.uv_layers[0].data[i].uv = (u_ * r_, v_)
            box(((a + b) / 2, .11, Z + .55), (w_, .2, .8), FR); [mesh([(x_, .2, Z + .95), (x_, .98, Z + .2), (x_, .2, Z + .2)], [(0, 1, 2), (2, 1, 0)], FR, False) for x_ in (a + .05, b - .05)]
    elif not tl:
        n = max(1, round((b - a) / .8)); u = (b - a) / n
        for i in range(n): box((a + u * (i + .5), BASE / 2, Z + .12), (u - .16, BASE - .2, .02), fr2, .008)
    for x in (a + .035, b - .035): box((x, (BASE + TOP) / 2, Z), (.07, TOP - BASE, .12), FR, .004)
    TR = 2.42; box(((a + b) / 2, TR, Z), (b - a, .055, .1), FR, .004); n = max(1, round((b - a) / 1.15)); 
    for i in range(1, n): box((a + (b - a) * i / n, (TR + TOP) / 2, Z), (.045, TOP - TR, .09), FR, .004)
    if b - a > 3 : box(((a + b) / 2, (BASE + TR) / 2, Z), (.055, TR - BASE, .09), FR, .004)
    quad([(a, BASE, Z), (b, BASE, Z), (b, TOP, Z), (a, TOP, Z)], G)
a, b = lay; dm = FR; mid = (a + b) / 2
for x in (a + .06, b - .06): box((x, 1.2, Z - .02), (.12, 2.4, .1), dm, .005)
for y, h in ((.16, .3), (2.3, .16), (2.42, .06)): box((mid, y, Z - .02), (b - a - .24, h, .098), dm)
quad([(a, .2, Z), (b, .2, Z), (b, TOP, Z), (a, TOP, Z)], G); brass = mat('#D9A441', metal=1, rough=.22); hd = steel if K in ('wide', 'diner', 'tall') else brass; rod((b - .16, .95, Z + .09), (b - .16, 1.45, Z + .09), .014, hd); [rod((b - .16, y, Z + .09), (b - .16, y, Z), .01, hd) for y in (1.0, 1.4)]; box((mid, .16, Z + .035), (b - a - .1, .2, .01), hd)
box((mid, .02, .3), (b - a + .1, .05, .5), noisy('#CFC8BA', 6, .1), .01)
# --- inside ---------------------------------------------------------------------------
pap, ink = c['paper'], c['ink']; warm = '#FFD9A0'; D = 5.2
inwall = noisy(pap, 2, .04, .8); fl = {'checker': lambda: checker(pap, ink if K != 'bakery' else '#C98F55', .3), 'wood': lambda: wood('#9A6536', 'zx'), 'terrazzo': lambda: noisy('#DDD6CA', 40, .3, .25)}[s['floor']]()
box((0, .03, -D / 2), (2 * W2, .02, D), fl); box((0, 1.6, -D), (2 * W2, 3.2, .1), inwall); [box((sx * W2, 1.6, -D / 2), (.1, 3.2, D), inwall) for sx in (-1, 1)]; box((0, 3.18, -D / 2), (2 * W2, .06, D), noisy('#F4EDE0'))
back = bricks(*( (s['tile'], shade(s['tile'], .94)) if 'tile' in s else (c['pop'], shade(c['pop'], .93))), '#CFC7B8', .2, .1, .004, off=0, rough=.15, b=.3); quad([(-W2, .03, -D + .06), (W2, .03, -D + .06), (W2, 3.17, -D + .06), (-W2, 3.17, -D + .06)], picture(f'{TEX}/{K}-paper.png', .22, .8)); [quad([(x_, .03, z0), (x_, .03, z1), (x_, 3.17, z1), (x_, 3.17, z0)], picture(f'{TEX}/{K}-paper.png', .12, .8)) for x_, z0, z1 in ((-W2 + .06, -.05, -D + .05), (W2 - .06, -D + .05, -.05))]
ct = wood('#8F5A2C', 'yx'); top = noisy('#EFE9DD', 12, .12, .2); cx = 1.0 if s['layout'] == 'L' else -.9 if s['layout'] == 'R' else 0
box((cx, .52, -3.6), (3.6, 1.0, .7), ct if K != 'diner' else paint(c['bg']), .01); box((cx, 1.05, -3.6), (3.75, .06, .82), top, .01)
for i in range(3): bx = cx - 1.2 + i * .5; box((bx, 1.27, -3.55), (.42, .36, .4), G); box((bx, 1.46, -3.55), (.44, .02, .42), hd)
for i in range(9): lathe([(0, 0), (.07, 0), (.09, .05), (0, .09)], noisy(rnd.choice(['#C98338', '#B8692A', '#E0A95A']), 20, .3), (cx - 1.36 + (i % 9) * .15, 1.09, -3.42), 14)
box((cx + 1.1, 1.3, -3.6), (.62, .46, .5), steel, .03); [box((cx + .95 + i * .3, 1.2, -3.33), (.05, .12, .1), mat('#222', rough=.4)) for i in range(2)]; [lathe([(.035, 0), (.045, .11)], paint(pap), (cx + .4 + (i % 4) * .1, 1.55 if 0 else 1.08, -3.4), 14) for i in range(4)]
bh = 1.15; quad([(cx - 1.75, 1.95, -D + .1), (cx + 1.75, 1.95, -D + .1), (cx + 1.75, 1.95 + 1.0, -D + .1), (cx - 1.75, 1.95 + 1.0, -D + .1)], picture(f'{TEX}/{K}-board.png', 1.1))
box((cx, 1.62, -D + .2), (3.5, .04, .26), ct)
for i in range(22): x = cx - 1.65 + i * .157; rnd.random() < .8 and (lathe([(.035, 0), (.05, .13)], paint(rnd.choice([c['bg'], pap, c['pop']])), (x, 1.64, -D + .2), 14) if rnd.random() < .55 else box((x, 1.73, -D + .2), (.1, .17, .1), paint(rnd.choice([c['bg'], c['pop'], pap])), .006))
def table(x, z, y=.75, r=.32): lathe([(0, y - .03), (r, y - .03), (r, y), (0, y)], top if s['seat'] != 'bench' else wood('#A8743F', 'xz'), (x, .04, z)); rod((x, .04, z), (x, y, z), .025, mat('#222', rough=.4)); lathe([(.2, 0), (.2, .02), (0, .03)], mat('#222', rough=.4), (x, .04, z))
def chair(x, z, f, m):  # simple cafe chair, f: facing
    seat = .45; lathe([(0, seat), (.19, seat), (.2, seat + .025), (0, seat + .03)], m, (x, .02, z)); [rod((x + .15 * i, .02, z + .15 * j), (x + .11 * i, seat, z + .11 * j), .011, m) for i in (-1, 1) for j in (-1, 1)]
    P = [(x + f * -.17, seat + .02 + .42 * math.sin(math.pi * t / 10), z - .17 + .034 * t) for t in range(11)]; [rod(P[i], P[i + 1], .012, m) for i in range(10)]; P = [(x + f * -.17, seat + .02 + .27 * math.sin(math.pi * t / 8), z - .1 + .025 * t) for t in range(9)]; [rod(P[i], P[i + 1], .009, m) for i in range(8)]
dark = mat('#1D1B1A', rough=.35, metal=.3); chm = paint(c['pop'])
for tx in ((-2.1, 2.1) if s['layout'] == 'C' else (.2, 2.2) if s['layout'] == 'L' else (-2.2, -.2)): table(tx, -1.0); chair(tx - .5, -1.0, 1, chm); chair(tx + .5, -1.0, -1, chm); lathe([(.03, 0), (.04, .09)], paint(pap), (tx + .08, .79, -.95), 14)
PX_ = (-2.1, 0, 2.1) if s['layout'] == 'C' else ((-.3, 1.0, 2.3) if s['layout'] == 'L' else (-2.3, -1.0, .3))
for px in PX_:
    y = 2.3; rod((px, y + .1, -1.0), (px, 3.2, -1.0), .006, dark)
    if s['lamps'] == 'globe': ball((px, y, -1.0), .15, glow('#FFE3B8', 7)); lathe([(.05, .13), (.05, .2), (0, .2)], brass, (px, y, -1.0))
    elif s['lamps'] == 'dome': lathe([(.24, 0), (.2, .12), (.1, .2), (.04, .22), (.04, .3)], paint(c['bg'] if K != 'roundel' else '#C9743A'), (px, y, -1.0)); ball((px, y + .04, -1.0), .07, glow('#FFDDA8', 22))
    else: lathe([(0, 0), (.27, 0), (.29, .03), (.27, .07), (0, .07)], glow('#FFF0D8', 5), (px, y + .05, -1.0))
    l = bpy.data.lights.new('p', 'POINT'); l.energy = 26; l.color = hexc(warm)[:3]; l.shadow_soft_size = .12; o = bpy.data.objects.new('p', l); sc.collection.objects.link(o); o.location = (px, y - .3, -1.0)
area((0, 3.1, -3.0), 4.5, 130 if dusk else 190, warm, (0, 0, -3.0), 2.6); area((cx, 3.0, -4.4), 3, 38, warm, (cx, 1.7, -5.1), .4)
# --- the sign -------------------------------------------------------------------------
fc = s.get('fasc', s['front']); FM = wood('#8A5528', 'xy', .4) if fc == 'wood' else paint(fc, .38); fy = TOP + .09 + (FH - .09) / 2; fz = Z + .14
if s['fascia'] == 'step':
    box((0, fy - .1, Z), (2 * W2, FH - .3, .3), FM, .01); [box((0, fy - .1 + (FH - .3) / 2 + .06 + i * .12, Z), (2 * W2 - 1.0 - i * 1.1, .12, .3 - i * .04), FM, .008) for i in range(3)]; [box((0, y, fz + .02), (2 * W2, .035, .03), FR) for y in (TOP + .16, TOP + .23)]; fy -= .02
elif s['fascia'] == 'diner':
    box((0, fy, Z), (2 * W2, FH - .06, .3), FM, .05); [box((0, y, Z + .02), (2 * W2 + .06, .05, .34), steel, .02) for y in (TOP + .1, TOP + .19, FT - .06, FT + .03)]
elif s['fascia'] == 'check':
    box((0, fy, Z), (2 * W2, FH, .3), FM, .01); [box((-W2 + .055 + i * .11, y, fz + .012), (.11, .11, .01), paint('#141414')) for r, y in enumerate((TOP + .16, TOP + .27, FT - .13, FT - .02)) for i in range(60) if (i + r) % 2 == 0]
elif s['fascia'] == 'arch':
    n = 40; P = [(-W2, TOP + .09), (W2, TOP + .09)] + [(W2 - 2 * W2 * i / n, TOP + .62 + .72 * max(0, math.cos(math.pi * (.5 - i / n) * 1.0)) ** 1.6) for i in range(n + 1)]; N_ = len(P); mesh([(x, y, z) for z in (Z - .15, Z + .15) for x, y in P], [tuple(range(N_, 2 * N_)), tuple(reversed(range(N_)))] + [(i, (i + 1) % N_, N_ + (i + 1) % N_, N_ + i) for i in range(N_)], FM, False)
    for i in range(n): a_, b_ = P[2 + i], P[3 + i]; rod((a_[0], a_[1], Z + .02), (b_[0], b_[1], Z + .02), .05, FR, 8)
    fy += .02
else:
    box((0, fy, Z), (2 * W2, FH - .09, .28), FM, .01)
    if s['fascia'] in ('panel', 'wide', 'stack', 'tall'): box((0, FT + .03, Z + .05), (2 * W2 + .16, .1, .46), FR, .02); box((0, TOP + .11, Z + .03), (2 * W2 + .06, .05, .38), FR, .01)
solid = lambda h: paint(h, .3)
quad([(-W2, TOP + .14, fz + .004), (W2, TOP + .14, fz + .004), (W2, FT - .02, fz + .004), (-W2, FT - .02, fz + .004)], picture(f'{TEX}/{K}-fasc.png', rough=.4))
u = 2 * W2 / 100; X0, Y0 = lambda x: -W2 + x * u, lambda y: FT - .02 - y * u; zz = fz + .012
for i_, e in enumerate(B['fascia']):
    zz += .0015 if K in ('flower',) else .008
    if e['t'] == 'img': plate(ART + e['s'] + '.webp', X0(e['x']), Y0(e['y']), e['w'] * u, zz + (.05 if e['s'] in ('ape', 'panda', 'feast', 'tabby', 'cats') else .012 if K != 'flower' else .02), bool(e.get('flip')), 1 if K == 'flower' else 4)
    elif e['t'] == 'box': box((X0(e['x'] + e['w'] / 2), Y0(e['y'] + e['h'] / 2), fz + .008), (e['w'] * u, e['h'] * u, .02), paint(e['c']), .003)
    else: Lw = LJ[e['p']]; hh = e['w'] * Lw['h'] / Lw['w']; col = c['ink'] if e.get('ink') else c['paper'] if K == 'flower' else c['a']; letters(Lw, (X0(e['x'] + e['w'] / 2), Y0(e['y'] + hh / 2), fz + .02), e['w'] * u, {'a': solid(col)}, .05 if K != 'flower' else .02)
# round hanging sign with the picture
n = 48; x0 = -W2 - .3; r = .42; cy_, zc = 2.62, .72; m = picture(f'{TEX}/{K}-icon.png', rough=.35); V = [(x0 + .04, cy_ + r * math.sin(2 * math.pi * i / n), zc + r * math.cos(2 * math.pi * i / n)) for i in range(n)]; o = mesh(V, [tuple(reversed(range(n)))], m, False); ul = o.data.uv_layers.new()
for l in o.data.loops: v = V[l.vertex_index]; ul.data[l.index].uv = (.5 - (v[2] - zc) / (2 * r), .5 + (v[1] - cy_) / (2 * r))
W_ = [(x0 + dx, cy_ + r * 1.04 * math.sin(2 * math.pi * i / n), zc + r * 1.04 * math.cos(2 * math.pi * i / n)) for dx in (-.03, .035) for i in range(n)]; mesh(W_, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], FR, False); rod((x0, cy_ + r + .06, .1), (x0, cy_ + r + .06, zc + r), .014, dark)
# awning
if s.get('awning'):
    A = s['awning']; ay, dz, dy = TOP + .02, A['drop'] + .15, .62; n = 26; u = 2 * W2 / n; ms = [mat(x, rough=.85) for x in A['c']] if A['c'] != 'tex' else [picture(f'{TEX}/{K}-awn.png', rough=.9)]
    for i in range(n):
        x0, x1 = -W2 + i * u, -W2 + (i + 1) * u; m = ms[i % len(ms)]; mv = m if A['c'] != 'tex' else mat(c['pop'] if K == 'quilt' else c['bg'], rough=.85); q_ = quad([(x0, ay - dy, Z + .16 + dz), (x1, ay - dy, Z + .16 + dz), (x1, ay, Z + .16), (x0, ay, Z + .16)], m)
        if A['c'] == 'tex': [setattr(q_.data.uv_layers[0].data[w_], 'uv', ((i + a_) / n, b_)) for w_, (a_, b_) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
        k = 8; V = [(x0, ay - dy, Z + .162 + dz), (x1, ay - dy, Z + .162 + dz)] + [(x1 - u * j / k, ay - dy - .13 - .07 * math.sin(math.pi * j / k), Z + .162 + dz) for j in range(k + 1)]; mesh(V, [tuple(reversed(range(len(V))))], mv, False)
    for x in (-W2 + .03, 0, W2 - .03): rod((x, ay - dy, Z + .15 + dz), (x, ay - .35, Z + .16), .012, dark)
# window lettering (vinyl)
VC = c['paper']; V = {'a': mat(VC, rough=.6, emit=.55, ecol=VC)}
for a, b in wins:
    if b - a > 1.2: letters(LG, ((a + b) / 2, 1.5, Z + .004), 1.2 if K != 'panda' else .8, V, .001, 0)
# street furniture
def shrub(x, z, h, r, kind):
    pot = paint(c['bg'] if K not in ('panda', 'feast') else c['ink']) if K != 'bakery' else noisy('#B5653A', 9, .15)
    box((x, .22, z), (.46, .44, .46), pot, .015) if kind == 'box' else lathe([(.14, 0), (.22, .4), (.2, .4), (.19, .36), (0, .36)], pot, (x, 0, z)); rod((x, .4, z), (x + .02, h - r * .5, z), .02, wood('#6B4A2C', 'xy'))
    g = [mat(q, rough=.55, sheen=.2) for q in (('#2F5B2A', '#417A36', '#234A22') if kind == 'box' else ('#6E8A5C', '#87A272', '#557048'))]; n = 2600 if kind == 'box' else 900; Vv = [[], [], []]
    for i in range(n):
        t, q = rnd.random() * 2 * math.pi, math.acos(2 * rnd.random() - 1); rr = r * (.8 + .22 * rnd.random()) if kind == 'box' else r * (rnd.random() ** .4) * 1.15; p = (x + rr * math.sin(q) * math.cos(t), h + rr * math.cos(q) * (1 if kind == 'box' else 1.35), z + rr * math.sin(q) * math.sin(t)); L_ = (.045 if kind == 'box' else .1) * (.7 + .6 * rnd.random()); a = [rnd.gauss(0, 1) for _ in range(3)]; b_ = [rnd.gauss(0, 1) for _ in range(3)]; na = math.hypot(*a); nb = math.hypot(*b_); a = [v / na * L_ for v in a]; b_ = [v / nb * L_ * (.5 if kind == 'box' else .2) for v in b_]
        Vv[i % 3] += [tuple(p[j] - a[j] for j in range(3)), tuple(p[j] + b_[j] for j in range(3)), tuple(p[j] + a[j] for j in range(3)), tuple(p[j] - b_[j] for j in range(3))]
    for q in range(3): mesh(Vv[q], [(i, i + 1, i + 2, i + 3) for i in range(0, len(Vv[q]), 4)], g[q], False)
    if kind == 'box': ball((x, h, z), r * .8, g[2])
if s['plants'] == 'box': [shrub(x, .62, 1.0, .3, 'box') for x in (lay[0] - .32, lay[1] + .32)]
elif s['plants'] == 'olive': [shrub(x, .6, 1.45, .36, 'olive') for x in ([lay[1] + .35] if s['layout'] == 'L' else [lay[0] - .35] if s['layout'] == 'R' else [lay[0] - .35, lay[1] + .35])]
X = {'C': (-2.1, 2.1), 'L': (1.4,), 'R': (-1.4,)}[s['layout']]; bw = wood('#A06A38', 'xz')
if s['seat'] == 'bistro': [(table(x, 1.15, .72, .29), chair(x - .52, 1.15, 1, chm), chair(x + .52, 1.15, -1, chm), lathe([(.03, 0), (.04, .1)], paint(pap), (x + .07, .76, 1.2), 14)) for x in X]
elif s['seat'] == 'bench': [([box((x, .45, .72 + i * .1), (1.7 if s['layout'] != 'C' else 1.35, .035, .085), bw, .006) for i in range(4)], [box((x + sx * (.7 if s['layout'] != 'C' else .52), .22, .87), (.05, .44, .36), dark, .004) for sx in (-1, 1)]) for x in X]
elif s['seat'] == 'stools': [(lathe([(0, .74), (.17, .74), (.18, .78), (.17, .83), (0, .84)], paint(c['pop']), (x + d, 0, .85)), rod((x + d, 0, .85), (x + d, .75, .85), .03, steel), lathe([(.19, 0), (.19, .02), (.03, .05)], steel, (x + d, 0, .85))) for x in X for d in (-.45, .15, .75)]
# A-board
ax = {'C': 3.0, 'L': -3.05 + .0, 'R': 3.1}[s['layout']]; ax = 3.05 if s['layout'] != 'L' else 2.95; w_, h_ = .36, .92; q = lambda x, y, z: (ax + x * .96, y, 1.75 + z - x * .28); quad([q(-w_, .06, .2), q(w_, .06, .2), q(w_, h_, .0), q(-w_, h_, .0)], dark); quad([q(-w_ + .03, .1, .2), q(w_ - .03, .1, .2), q(w_ - .03, h_ - .03, .02), q(-w_ + .03, h_ - .03, .02)], picture(f'{TEX}/{K}-post.png')); quad([q(-w_, .06, -.25), q(w_, .06, -.25), q(w_, h_, -.01), q(-w_, h_, -.01)], dark)
# light
if dusk: area((-7, 9, 9), 7, 520, '#B9CCF2', (0, 2, 0)); area((6, 5, 10), 5, 170, '#FFD7B0', (0, 1.8, 0))
else: sun((-48, -34, 0), 3.6, '#FFF1DC', 1.2); area((6, 7, 11), 8, 420, '#E8F0FF', (0, 2, 0))
camera(10.6 if s['mural'] else 9.6, 34, 1.5, {'L': 13, 'R': -11, 'C': 9}[s['layout']] if s['layout'] != 'R' else 12, (-.05, 2.75 if s['mural'] else 2.4, 0)); render(out); print('ok shop')

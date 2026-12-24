"""python kitset.py <brand> <out.png> [scale] [samples] : food on a tray with cup, carton and bag. Units: 5 cm."""
import sys, os; _b = sys.argv[:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); TEX = os.environ.get('TEX', '.'); K = _b[1]
FRY = {'chain': '#FFB51B', 'block': '#D8412B'}.get(K, '#F4F1EA'); os.environ['BOX'] = FRY; os.environ['STRAW'] = '#12463A' if K == 'palm' else '#E23A22'
from kit import *
import food as fd
from plants import palm, banana
import mathutils as mu, json
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); ART = H + '/art/'; out = _b[2]; SC = float(_b[3]) if len(_b) > 3 else 1; SMP = int(_b[4]) if len(_b) > 4 else 48; B = json.load(open(H + '/brands.json'))[K]
sc = reset(int(1400 * SC), int(1000 * SC), SMP); sc.view_settings.exposure = .02; world('#F3EDE4', .45); sc.cycles.max_bounces = 6
def tex(path, rough=.6, coat=0, rep=None):
    m = mat('#ffffff', rough=rough, coat=coat, coatr=.1); N, Lk = m.node_tree.nodes, m.node_tree.links; n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.abspath(path)); Lk.new(n.outputs[0], bsdf(m).inputs['Base Color'])
    if rep: g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); c = N.new('ShaderNodeCombineXYZ'); Lk.new(g.outputs['Position'], s.inputs[0]); [Lk.new(s.outputs[a], c.inputs[i]) for i, a in enumerate(rep[2])]; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / rep[0], 1 / rep[1], 1); mp.inputs['Location'].default_value = (.13, .02, 0); Lk.new(c.outputs[0], mp.inputs['Vector']); Lk.new(mp.outputs[0], n.inputs['Vector'])
    return m
T = lambda n: f'{TEX}/{K}-{n}.png'
def grid(fn, nx, ny, m):
    V = [fn(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]; o = mesh(V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m); u = o.data.uv_layers.new()
    for l in o.data.loops: u.data[l.index].uv = ((l.vertex_index % (nx + 1)) / nx, (l.vertex_index // (nx + 1)) / ny)
    return o
def place(fn, at, rot=0, k=1):
    a = set(bpy.data.objects); fn(); M = mu.Matrix.Translation(at) @ mu.Matrix.Rotation(rot, 4, 'Y') @ mu.Matrix.Scale(k, 4)
    for o in set(bpy.data.objects) - a: o.matrix_world = M @ o.matrix_basis
# table top and wall
tm = {'chain': lambda: mat('#FBF1DE', rough=.25), 'source': lambda: tex(ART + 'wood.webp', .45, 0, (26, 19, 'XZ')), 'bowl': lambda: tex(ART + 'wood.webp', .45, 0, (26, 19, 'XZ')), 'palm': lambda: tex(T('floor'), .15, .3, (22, 22, 'XZ')), 'block': lambda: tex(ART + 'concrete.webp', .5, 0, (20, 20, 'XZ'))}[K](); box((0, -.75, 0), (60, .8, 24), tm, .05)
wm = {'chain': lambda: tex(T('wall'), .4, 0, (30, 16.2, 'XY')), 'source': lambda: tex(ART + 'kota.webp', .8, 0, (14, 14, 'XY')), 'bowl': lambda: mat('#C9E265', rough=.7), 'palm': lambda: mat('#F0AFA8', rough=.7), 'block': lambda: mat('#F6B418', rough=.6)}[K](); box((0, 12, -9), (90, 30, .4), wm)
# tray
R_, TW, TD = random.Random(2), 11.4, 7.2; tr = {'chain': mat('#4A1D12', rough=.35), 'source': mat('#6B4022', rough=.5), 'bowl': mat('#0E4B34', rough=.4), 'palm': mat('#D98A66', metal=1, rough=.25), 'block': mat('#1D1D1B', rough=.4)}[K]
box((0, -.22, 0), (TW, .16, TD), tr, .07); [box((q * (TW / 2 - .06), -.05, 0), (.16, .34, TD), tr, .07) for q in (-1, 1)]; [box((0, -.05, q * (TD / 2 - .06)), (TW, .34, .16), tr, .07) for q in (-1, 1)]
grid(lambda u, v: ((u - .5) * 10.6, -.125 + .012 * math.sin(9 * u + 4 * v), (.5 - v) * 6.6), 30, 20, tex(T('liner'), .75))
Y0 = -.11
def bag():
    BW, BH, BD = 5.4, 6.9, 2.6; nz = nd.gaussian_filter(np.random.RandomState(5).randn(25, 19), 2.2) * .4; grid(lambda u, v: ((u - .5) * BW, v * BH, BD / 2 * (1 - .16 * v) + nz[int(v * 24), int(u * 18)] * math.sin(math.pi * u) * .5), 18, 24, tex(T('bag'), .75)); im = Image.open(T('bag')).convert('RGB'); sd = mat('#%02x%02x%02x' % im.getpixel((6, 700)), rough=.8); z1 = BD / 2 * .84
    for q in (-1, 1): x = q * BW / 2; i_ = x - q * .5; mesh([(x, 0, BD / 2), (x, BH, z1), (i_, BH, 0), (x - q * .08, 0, 0), (x, BH, -z1), (x, 0, -BD / 2)], [(0, 1, 2, 3), (3, 2, 4, 5)], sd, False)
    mesh([(-BW / 2, 0, -BD / 2), (BW / 2, 0, -BD / 2), (BW / 2, BH, -z1), (-BW / 2, BH, -z1)], [(0, 1, 2, 3)], sd, False); rp = mat('#E8DCC4' if K != 'block' else '#1D1D1B', rough=.9)
    for z in (z1 - .05, -z1 + .05):
        P = [mu.Vector((-1.2 * math.cos(math.pi * t / 20), BH - .4 + 2.1 * math.sin(math.pi * t / 20) ** .8, z)) for t in range(21)]
        for p, q in zip(P, P[1:]): d = (q - p).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); mesh([tuple(s + (u * math.cos(.785 * i) + w * math.sin(.785 * i)) * .08) for s in (p, q) for i in range(8)], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)], rp)
def cup():
    n = 96; r0, r1, h = .66, .92, 2.5; V = [(r * math.sin(2 * math.pi * i / n), y, r * math.cos(2 * math.pi * i / n)) for r, y in ((r0, 0), (r1, h)) for i in range(n)]; o = mesh(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], tex(T('wrap'), .35, .3)); u = o.data.uv_layers.new(); k = 0
    for i in range(n):
        for a, b in ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1)): u.data[k].uv = (a / n * 1.0 + .5, b); k += 1
    lm = mat({'chain': '#FFF1DA', 'source': '#2E2A22', 'bowl': '#F6F3E6', 'palm': '#0D3A2C', 'block': '#1D1D1B'}[K], rough=.25, coat=.3); fd.lathe([(r1 - .02, h - .02), (r1 + .06, h - .02), (r1 + .07, h + .1), (r1 + .01, h + .15), (r1 - .06, h + .16), (r1 - .12, h + .38), (r1 - .17, h + .4), (1e-3, h + .36)], lm)
def carton():  # square take-away box with a printed lid
    W, h = 3.1, 1.15; b = {'source': '#C9A276', 'bowl': '#0E4B34', 'palm': '#F7B9B4', 'chain': '#E2331F', 'block': '#F6B418'}[K]; m = mat(b, rough=.7); box((0, h / 2, 0), (W, h, W), m, .06); box((0, h + .02, 0), (W + .08, .28, W + .08), m, .05); q = W / 2 - .02; o = mesh([(-q, h + .165, q), (q, h + .165, q), (q, h + .165, -q), (-q, h + .165, -q)], [(0, 1, 2, 3)], tex(T('lid'), .6), False); u = o.data.uv_layers.new(); [setattr(u.data[i], 'uv', x) for i, x in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
place(bag, (-4.4, -.35, -5.4), .2)
S_ = {'chain': [(fd.burger, (0, Y0, 0), 0, 1), (fd.fries, (-2.95, Y0, .15), .25, 1.05), (cup, (2.75, Y0, -1.2), 0, 1), (carton, (3.6, -.35, -5.2), -.25, 1)],
 'source': [(fd.dosa, (-.35, Y0, .75), .08, 1), (cup, (3.6, Y0, -1.6), 0, 1), (fd.coffee, (3.75, Y0, 1.6), 0, .8), (carton, (3.3, -.35, -5.4), -.25, 1)],
 'bowl': [(fd.pizza, (-1.5, Y0, .45), .3, 1.22), (cup, (2.75, Y0, -1.5), 0, 1), (carton, (3.6, -.35, -5.4), -.25, 1), (fd.fries, (4.0, Y0, 1.3), -.35, .85)],
 'palm': [(fd.shake, (-2.6, Y0, .3), 0, 1.0), (fd.burger, (.35, Y0, .4), 0, .92), (cup, (2.9, Y0, -1.1), 0, 1), (carton, (3.7, -.35, -5.4), -.25, 1)],
 'block': [(fd.burger, (0, Y0, 0), 0, 1), (fd.fries, (2.75, Y0, .4), -.25, 1.0), (cup, (-2.7, Y0, -.9), 0, 1), (carton, (3.6, -.35, -5.4), -.25, 1)]}[K]
for f, at, a, k in S_:
    if f is fd.burger: f() if k == 1 and at[0] == 0 else place(f, at, a, 1)
    else: place(f, at, a, k)
if K in ('source', 'palm', 'bowl'): palm((8.6, -1.5, -5.5), 7, 11, R_); banana((-9.5, -2, -6.5), 9, 7, R_)
area((-11, 15, 11), 6, 3600, '#FFF2DF', (0, 1, 0)); area((14, 9, 9), 9, 700, '#E6EEFF', (0, 1, 0)); area((0, 16, -5), 8, 700, '#FFE9CC', (0, 3, -8))
camera(14.9, 30, 15, 3, (.0, 2.75, -1.1)); render(out); print('ok kit')

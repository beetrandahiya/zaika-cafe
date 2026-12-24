"""python food.py <burger|stack|fries|pizza|dosa|shake|coffee> <out.png> [scale] [samples] : food modelled in 3D, transparent background. Stand-ins until the real photos arrive. Units: about 5 cm."""
import sys, os; _a = sys.argv[:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import mathutils as mu
rnd = random.Random(7); RS = np.random.RandomState(3)
def node(m, t, **k):
    n = m.node_tree.nodes.new(t)
    for a, v in k.items(): n.inputs[a].default_value = v
    return n
def ramp(m, src, stops):
    r = m.node_tree.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = hexc(c)
    m.node_tree.links.new(src, r.inputs[0]); return r.outputs[0]
def noise(m, scale=4, detail=8, rough=.6, dist=0, st=(1, 1, 1)):
    g = m.node_tree.nodes.new('ShaderNodeTexCoord'); mp = m.node_tree.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; m.node_tree.links.new(g.outputs['Object'], mp.inputs[0]); n = node(m, 'ShaderNodeTexNoise', Scale=scale, Detail=detail, Roughness=rough, Distortion=dist); m.node_tree.links.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
def bump(m, src, k=.4, d=.03):
    n = node(m, 'ShaderNodeBump', Strength=k, Distance=d); m.node_tree.links.new(src, n.inputs['Height']); m.node_tree.links.new(n.outputs[0], bsdf(m).inputs['Normal'])
def speck(stops, scale=4, rough=.5, b=.3, d=.03, st=(1, 1, 1), dist=0, **k):
    m = mat('#ffffff', rough=rough, **k); s = noise(m, scale, dist=dist, st=st); m.node_tree.links.new(ramp(m, s, stops), bsdf(m).inputs['Base Color']); bump(m, noise(m, scale * 3, st=st), b, d); return m
def lathe(prof, m, at=(0, 0, 0), n=96, wob=0, seed=1):
    r_ = np.random.RandomState(seed); ph = r_.rand(4) * 6; V = []
    for r, y in prof:
        for i in range(n): a = 2 * math.pi * i / n; k = 1 + wob * (math.sin(3 * a + ph[0]) + .6 * math.sin(5 * a + ph[1]) + .4 * math.sin(9 * a + ph[2])); V.append((at[0] + r * k * math.sin(a), at[1] + y, at[2] + r * k * math.cos(a)))
    return mesh(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], m)
def rprof(R, h, r=None, k=8):  # rounded puck
    r = min(r or h / 2, h / 2); P = [(1e-3, 0)]
    P += [(R - r + r * math.sin(math.pi / 2 * i / k), r - r * math.cos(math.pi / 2 * i / k)) for i in range(k + 1)] + [(R - r + r * math.cos(math.pi / 2 * i / k), h - r + r * math.sin(math.pi / 2 * i / k)) for i in range(k + 1)]; return P + [(1e-3, h)]
def crown(y, R=1.02, H=.68):
    m = mat('#C97B2E', rough=.32, coat=.35, coatr=.25, sss=.06, sssr=.1); g = m.node_tree.nodes.new('ShaderNodeNewGeometry'); sp = m.node_tree.nodes.new('ShaderNodeSeparateXYZ'); m.node_tree.links.new(g.outputs['Position'], sp.inputs[0]); mr = node(m, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = y; mr.inputs['From Max'].default_value = y + H; m.node_tree.links.new(sp.outputs['Y'], mr.inputs['Value'])
    ad = node(m, 'ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; m.node_tree.links.new(noise(m, 2.4), ad.inputs[0]); ad.inputs[1].default_value = .3; sb = node(m, 'ShaderNodeMath'); sb.operation = 'SUBTRACT'; m.node_tree.links.new(mr.outputs[0], sb.inputs[0]); sb.inputs[1].default_value = .15; m.node_tree.links.new(sb.outputs[0], ad.inputs[2])
    m.node_tree.links.new(ramp(m, ad.outputs[0], ((.0, '#F0CB8C'), (.16, '#E2A24C'), (.45, '#C97526'), (1, '#A9551A'))), bsdf(m).inputs['Base Color']); bump(m, noise(m, 14), .12, .02)
    P = [(1e-3, 0), (R * .9, 0), (R * .98, .05), (R, .14)] + [(R * math.cos(t) ** .72, .14 + (H - .14) * math.sin(t)) for t in [math.pi / 2 * i / 26 for i in range(1, 26)]] + [(1e-3, H)]; lathe(P, m, (0, y, 0), wob=.006)
    sm = mat('#F6E3BC', rough=.45, sss=.1, sssr=.05); pts = []
    for _ in range(1500):
        t = math.acos(1 - rnd.random() * .62); a = rnd.random() * 2 * math.pi; r = R * math.sin(t) ** 1 ; yy = .14 + (H - .14) * math.sin(math.acos(min(1, (r / R) ** (1 / .72)))); p = (r * math.sin(a), y + yy, r * math.cos(a))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 > .0155 for q in pts): pts.append(p)
    for p in pts:
        n = mu.Vector((p[0] / R ** 2, (p[1] - y) / H ** 2 * .9, p[2] / R ** 2)).normalized(); th = rnd.random() * 6; u = n.orthogonal().normalized(); v = n.cross(u); d = u * math.cos(th) + v * math.sin(th); e = n.cross(d); V = []; 
        for j in range(7):
            f = j / 6; w = .026 * math.sin(math.pi * f) ** .6 * (1 - .35 * f) + 1e-4
            for i in range(8): q = 2 * math.pi * i / 8; V.append(tuple(mu.Vector(p) + d * (f - .5) * .1 + e * w * math.cos(q) + n * (w * .7 * math.sin(q) + .004)))
        mesh(V, [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(6) for i in range(8)], sm)
def heel(y, R=.98): lathe(rprof(R, .3, .13), speck(((.3, '#D08A3A'), (.7, '#E6AE62')), 3, .45, .1, .02, sss=.05, sssr=.1), (0, y, 0), wob=.008); lathe([(1e-3, .301), (R - .1, .301), (R - .06, .285)], speck(((.3, '#F2D9A6'), (.6, '#E0AE66')), 9, .8, .5, .02), (0, y, 0))
def patty(y, R=1.0, veg=True):
    P = rprof(R, .3, .14, 10); m = speck(((.3, '#5A2A10'), (.48, '#9A5420'), (.62, '#C87A30'), (.8, '#E0A24E')), 5, .55, 1, .06, coat=.15, coatr=.4); o = lathe(P, m, (0, y, 0), 200, .012, 5); t = bpy.data.textures.new('t', 'CLOUDS'); t.noise_scale = .13; sb = o.modifiers.new('s', 'SUBSURF'); sb.levels = sb.render_levels = 1; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = .085; d.mid_level = .5
def cheese(y, s=.92, rot=.5, col='#FFB21C'):
    n = 44; V = []; c, q = math.cos(rot), math.sin(rot)
    for j in range(n + 1):
        for i in range(n + 1):
            x, z = (i / n * 2 - 1) * s, (j / n * 2 - 1) * s; r = math.hypot(x, z); o = max(0, r - .86); dr = 1.05 * o ** 1.15 * (1 + .12 * math.sin(5 * x + 3 * z)); k = 1 - .55 * o / max(r, .01) * min(1, dr * 2); x, z = x * k, z * k; V.append((x * c - z * q, y - dr + .012 * math.sin(4 * x) * math.cos(3 * z), x * q + z * c))
    o = mesh(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat(col, rough=.28, sss=.25, sssr=.12, coat=.4, coatr=.2)); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .05; m.offset = 1; b = o.modifiers.new('b', 'BEVEL'); b.width = .015; b.segments = 2
def lettuce(y, R=1.14, seed=1, col=('#5E9A24', '#8FC43C', '#CFE68A')):
    r_ = np.random.RandomState(seed); ph = r_.rand(6) * 6.28; n, k = 420, 26; V = []
    for j in range(k + 1):
        f = j / k; r = .02 + (R - .02) * f
        for i in range(n): a = 2 * math.pi * i / n; w = f ** 3; h = w * (.10 * math.sin(11 * a + ph[0]) + .07 * math.sin(23 * a + ph[1] + 2 * f) + .035 * math.sin(47 * a + ph[2])) - .16 * f ** 5; rr = r * (1 + w * (.045 * math.sin(7 * a + ph[3]) + .03 * math.sin(31 * a + ph[4]))); V.append((rr * math.sin(a), y + h, rr * math.cos(a)))
    m = mat('#7DB52F', rough=.36, sss=.18, sssr=.1, coat=.25, coatr=.25); g = m.node_tree.nodes.new('ShaderNodeNewGeometry'); L = node(m, 'ShaderNodeVectorMath'); L.operation = 'MULTIPLY'; L.inputs[1].default_value = (1, 0, 1); m.node_tree.links.new(g.outputs['Position'], L.inputs[0]); l2 = node(m, 'ShaderNodeVectorMath'); l2.operation = 'LENGTH'; m.node_tree.links.new(L.outputs[0], l2.inputs[0]); ad = node(m, 'ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; m.node_tree.links.new(noise(m, 5), ad.inputs[0]); ad.inputs[1].default_value = .5; mr = node(m, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .7; mr.inputs['From Max'].default_value = 1.2; mr.inputs['To Max'].default_value = .7; m.node_tree.links.new(l2.outputs['Value'], mr.inputs['Value']); m.node_tree.links.new(mr.outputs[0], ad.inputs[2]); m.node_tree.links.new(ramp(m, ad.outputs[0], ((.2, col[2]), (.55, col[1]), (.95, col[0]))), bsdf(m).inputs['Base Color']); bump(m, noise(m, 9, st=(1, 1, 1)), .3, .02)
    o = mesh(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], m); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .012
def tomato(x, y, z, r=.5, tilt=0):
    n = 72; img = np.zeros((256, 256, 4), np.float32); yy, xx = np.mgrid[-1:1:256j, -1:1:256j]; rr = np.hypot(xx, yy); a = np.arctan2(yy, xx); skin = np.array(hexc('#C4210F')[:3]); fl = np.array(hexc('#E8452A')[:3]); gel = np.array(hexc('#F08A3C')[:3]); sd = np.array(hexc('#F7D58A')[:3]); c = np.where((rr > .92)[..., None], skin, fl); pk = (np.abs(np.sin(a * 2.5 + .4)) > .42) & (rr > .28) & (rr < .78); c = np.where(pk[..., None], gel * .55 + fl * .3, c)
    r_ = np.random.RandomState(int(abs(x * 97 + z * 31)) + 5)
    for _ in range(46):
        t, q = r_.rand() * 6.28, .34 + r_.rand() * .38
        if abs(math.sin(t * 2.5 + .4)) > .5: c = np.where((((xx - q * math.cos(t)) ** 2 + (yy - q * math.sin(t)) ** 2) < .0016)[..., None], sd, c)
    img[..., :3] = np.clip(c, 0, 1) ** (1 / 2.2); img[..., 3] = 1; im = bpy.data.images.new('t', 256, 256); im.pixels = img.ravel().tolist(); m = mat('#ffffff', rough=.12, coat=.6, coatr=.05, sss=.1, sssr=.1); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.links.new(t.outputs[0], bsdf(m).inputs['Base Color'])
    th = .1; V = [(0, th / 2, 0)] + [(r * k * math.sin(2 * math.pi * i / n), yy_, r * k * math.cos(2 * math.pi * i / n)) for k, yy_ in ((.93, th / 2), (1, th * .3), (1, -th * .3), (.93, -th / 2)) for i in range(n)] + [(0, -th / 2, 0)]; F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(3) for i in range(n)] + [(len(V) - 1, 1 + 3 * n + (i + 1) % n, 1 + 3 * n + i) for i in range(n)]
    o = mesh(V, F, m); u = o.data.uv_layers.new()
    for l in o.data.loops: v = V[l.vertex_index]; u.data[l.index].uv = (.5 + v[0] / (2.02 * r), .5 + v[2] / (2.02 * r))
    o.location = (x, y, z); o.rotation_euler = (tilt, 0, tilt * .5)
def onion(x, y, z, r, t=.035, tilt=.1, col='#B64C8E'):
    n, k = 60, 10; V = [((r + t * 1.6 * math.cos(q) * .6) * (1 + .04 * math.sin(2 * a)) * math.sin(a), t * 1.5 * math.sin(q), (r + t * 1.6 * math.cos(q) * .6) * math.cos(a)) for a in [2 * math.pi * i / n for i in range(n)] for q in [2 * math.pi * j / k for j in range(k)]]; o = mesh(V, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], mat(col, rough=.15, sss=.4, sssr=.1, coat=.5)); o.location = (x, y, z); o.rotation_euler = (tilt, 0, tilt)
def leafm(col='#3F8F2B'): return mat(col, rough=.35, sss=.1, sssr=.05, coat=.2)
def basil(x, y, z, L=.34, rot=0):
    n, k = 14, 7; V = []; 
    for i in range(n + 1):
        f = i / n; w = .42 * L * math.sin(math.pi * f ** .8) ** .9
        for j in range(k): g = j / (k - 1) * 2 - 1; V.append((g * w, .05 * L * (1 - g * g) + .16 * L * abs(g) ** 1.5 * math.sin(math.pi * f) - .1 * L * f * f, (f - .5) * L))
    o = mesh(V, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)], leafm()); o.location = (x, y, z); o.rotation_euler = (0, rot, 0); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .008
def burger(gap=0, seeds=True):
    y = 0; heel(y); y += .31 + gap * .8
    lettuce(y + .06, 1.12, 2); y += .12 + gap
    for i, (x, z) in enumerate(((-.42, .32), (.44, .36), (.02, -.46))): tomato(x, y + .05 + .02 * i, z, .52, .03)
    y += .15 + gap; patty(y); y += .3; cheese(y + .075, .95, .6); y += .06 + gap * 1.15
    [onion(x, y + .04, z, r) for x, z, r in ((-.4, .35, .42), (.38, .42, .36), (.1, -.3, .45), (.45, .1, .25))]; y += .09 + gap * .8
    patty(y, .98) if gap == 0 else None; y += .3 if gap == 0 else 0
    if gap == 0: cheese(y + .075, .95, 1.2); y += .06
    lettuce(y + .05, 1.12, 9); y += .1 + gap; crown(y); return y + .68
def fries():
    fm = speck(((.3, '#D9962E'), (.5, '#F0BE52'), (.75, '#F8D67C')), 5, .5, .25, .02, sss=.08, sssr=.06); r = [(-.78, .0), (.78, .0)]
    for i in range(74):
        L = 1.3 + rnd.random() * .75; x = (rnd.random() * 2 - 1) * .72; z = (rnd.random() * 2 - 1) * .17 * (1 - .5 * abs(x) / .72); o = box((0, 0, 0), (.135, L, .135), fm, .018); o.rotation_euler = (rnd.gauss(0, .035), rnd.random() * 3, -x * .22 + rnd.gauss(0, .05)); o.location = (x * .98, 1.25 + rnd.random() * .42 + .12 * (1 - abs(x)), z)
    n = 40; V = []; col = os.environ.get('BOX', '#E23A22'); W0, W1, H = .72, .98, 1.55
    def P(u, v, s): w = W0 + (W1 - W0) * v; a = (u * 2 - 1); top = H * (1 - .30 * (1 - a * a)) if s > 0 else H * (1.04 + .16 * (1 - a * a)); d = .34 * (1 - a * a) ** .6 * (.75 + .25 * v) + .02; return (a * w, v * top, s * d)
    for s in (1, -1):
        V = [P(i / n, j / n, s) for j in range(n + 1) for i in range(n + 1)]; o = mesh(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat(col, rough=.45), True); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((l.vertex_index % (n + 1)) / n, (l.vertex_index // (n + 1)) / n)) for l in o.data.loops]; sd = o.modifiers.new('s', 'SOLIDIFY'); sd.thickness = .02
        if s > 0 and os.environ.get('BOXTEX'): m = o.data.materials[0]; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(os.environ['BOXTEX'])); m.node_tree.links.new(t.outputs[0], bsdf(m).inputs['Base Color'])
def coffee():
    st = mat('#D5D8DA', metal=1, rough=.16); lathe([(1e-3, 0), (.95, 0), (1.05, .06), (1.18, .5), (1.27, .55), (1.27, .6), (1.14, .56), (1.0, .1), (1e-3, .06)], st, (0, 0, 0), 140); lathe([(1e-3, .06), (.55, .06), (.6, .1), (.74, 1.5), (.86, 1.6), (.86, 1.64), (.72, 1.56), (.66, 1.45), (1e-3, 1.45)], st, (0, 0, 0), 140); fm = speck(((.4, '#A8693A'), (.55, '#D9AE7E'), (.68, '#F3DDBD')), 3, .5, .6, .03, sss=.1, sssr=.05); lathe([(1e-3, 1.56), (.5, 1.55), (.71, 1.5)], fm, (0, 0, 0), 100)
    for _ in range(150): a, r = rnd.random() * 6.28, .1 + .58 * rnd.random() ** .3; q = .006 + .02 * rnd.random() ** 2; lathe([(q * math.sin(math.pi * i / 8) + 1e-4, -q * math.cos(math.pi * i / 8)) for i in range(9)], mat('#F1DCBE', rough=.1, trans=.3, coat=.5), (r * math.sin(a), 1.545, r * math.cos(a)), 14)
def pizza():
    dg = speck(((.32, '#8A4312'), (.45, '#C9822F'), (.62, '#E9BC72')), 2.6, .6, .5, .05); R = 2.0; n = 220; r_ = np.random.RandomState(4); ph = r_.rand(8) * 6
    V = []; k = 16
    for i in range(n):
        a = 2 * math.pi * i / n; w = 1 + .012 * math.sin(4 * a + ph[0]) + .01 * math.sin(9 * a + ph[1]); t = .19 * (1 + .16 * math.sin(6 * a + ph[2]) + .12 * math.sin(13 * a + ph[3]))
        for j in range(k): q = 2 * math.pi * j / k; V.append(((R * w + t * 1.05 * math.cos(q)) * math.sin(a), .12 + t * .85 * math.sin(q), (R * w + t * 1.05 * math.cos(q)) * math.cos(a)))
    mesh(V, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], dg)
    m = mat('#ffffff', rough=.3, coat=.35, coatr=.2, sss=.08, sssr=.08); s1 = noise(m, 1.5, 6, .55); m.node_tree.links.new(ramp(m, s1, ((.36, '#B62A10'), (.42, '#D8501C'), (.47, '#F3B64A'), (.56, '#FBE3A4'), (.7, '#F7D07A'), (.78, '#D98A2E'))), bsdf(m).inputs['Base Color']); bump(m, s1, .9, .08)
    k = 40; V = [(R * j / k * math.sin(2 * math.pi * i / n), .16 + .03 * math.sin(5 * j / k * math.cos(i / 9)) * (1 - j / k), R * j / k * math.cos(2 * math.pi * i / n)) for j in range(1, k + 1) for i in range(n)]; mesh(V + [(0, .17, 0)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [(len(V), i, (i + 1) % n) for i in range(n)], m)
    pts = []
    def spot(mn):
        for _ in range(400):
            a, r = rnd.random() * 6.28, 1.66 * rnd.random() ** .5; p = (r * math.sin(a), r * math.cos(a))
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > mn for q in pts): pts.append(p); return p
        return p
    [tomato(*(lambda p: (p[0], .2, p[1]))(spot(.62)), .3, .06) for _ in range(9)]
    for _ in range(9):  # capsicum rings
        x, z = spot(.46); o_ = onion(x, .23, z, .2, .045, .1, '#4E9A2A')
    [onion(*(lambda p: (p[0], .24, p[1]))(spot(.38)), .16, .025, .12) for _ in range(9)]
    [basil(*(lambda p: (p[0], .27, p[1]))(spot(.34)), .42, rnd.random() * 6) for _ in range(10)]; cm = mat('#FFCF2E', rough=.2, sss=.2, sssr=.05, coat=.5)
    for _ in range(46): a, r = rnd.random() * 6.28, 1.75 * rnd.random() ** .5; o = lathe(rprof(.055, .07, .03, 4), cm, (0, 0, 0), 12); o.location = (r * math.sin(a), .19, r * math.cos(a)); o.rotation_euler = (rnd.random(), 0, rnd.random())
def dosa():
    st = mat('#D9DCDE', metal=1, rough=.2); lathe([(1e-3, 0), (2.3, 0), (2.42, .05), (2.5, .16), (2.56, .16), (2.5, .02), (2.36, -.04), (1e-3, -.04)], st, (0, 0, 0), 160); lf = speck(((.3, '#2F7A28'), (.7, '#4C9A34')), 3, .35, .25, .02, st=(.4, 1, 14)); V = [(2.28 * math.sin(2 * math.pi * i / 120), .02, 2.28 * math.cos(2 * math.pi * i / 120)) for i in range(120)]; mesh(V, [tuple(range(120))], lf, False)
    m = mat('#ffffff', rough=.42, coat=.2, coatr=.3, sss=.05, sssr=.05); s1 = noise(m, 1.6, 9, .62, .6, (1.4, 1, 1)); m.node_tree.links.new(ramp(m, s1, ((.34, '#8E3F0E'), (.45, '#C46D1E'), (.55, '#E09A3C'), (.72, '#F1C778'))), bsdf(m).inputs['Base Color']); bump(m, noise(m, 12), .5, .02)
    n, k = 90, 70; V = []
    for i in range(n + 1):
        f = i / n; x = (f - .5) * 5.7
        for j in range(k + 1): t = j / k; a = -2.2 + t * 8.4; r = .30 + .30 * t + .02 * math.sin(7 * f + 5 * t); e = .06 * math.sin(9 * a) * abs(f - .5) ** 2; V.append((x + (.13 * math.sin(3 * a) if i in (0, n) else 0), .60 + (r + e) * .86 * math.sin(a), .35 + (r + e) * 1.05 * math.cos(a)))
    o = mesh(V, [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)], m); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .025; o.rotation_euler = (0, .16, 0)
    pm = speck(((.35, '#D99A22'), (.6, '#F0C24E')), 4, .55, 1, .08); [lathe(rprof(.12, .16, .07, 4), pm, (sx * 2.7 + rnd.gauss(0, .07), .42 + rnd.random() * .3, .3 - sx * .42 + rnd.gauss(0, .17)), 12, .1, i) for i in range(16) for sx in (1, -1)]
    for x, z, c, r in ((-1.25, -1.15, (('#F4EFE0', '#FFFDF4')), .5), (0, -1.45, (('#5C8F2C', '#8DB84A')), .5), (1.3, -1.15, (('#A8400E', '#D9741E')), .56)):
        lathe([(1e-3, .05), (r * .72, .05), (r, .42), (r + .05, .44), (r + .05, .4), (r * .78, .0), (1e-3, 0)], st, (x, .03, z), 80); lathe([(1e-3, .36), (r * .94, .36)], speck(((.35, c[0]), (.65, c[1])), 6, .25, .6, .03, coat=.4), (x, .03, z), 80)
        for _ in range(7): a, q = rnd.random() * 6, rnd.random() * r * .7; o = lathe(rprof(.03, .03, .014, 3), mat('#2B1A12', rough=.4), (x + q * math.sin(a), .39, z + q * math.cos(a)), 10)
        basil(x + .1, .42, z + .05, .26, rnd.random() * 6)
def shake():
    g = mat('#ffffff', rough=.02, trans=1, ior=1.3); dr = speck(((.35, '#8A5530'), (.62, '#B07A4C')), 1.4, .12, .03, .01, dist=1.5, coat=1, coatr=.03); H = 2.7; r0, r1 = .5, .74; lathe([(r1 - .02, H - .1), (r1 + .05, H - .1), (r1 + .06, H + .1), (r1 + .03, H + .12), (r1, H + .08)], mat('#F4F6F4', rough=.05, coat=.8), (0, 0, 0)); lathe([(1e-3, 0), (r0 + .06, 0), (r0 + .07, .16), (r0 + .03, .17)], mat('#EDF1F0', rough=.05, coat=1), (0, 0, 0)); lathe([(1e-3, .16), (r0 + .03, .16), (r1 + .02, H - .15), (r1 - .05, H - .08), (1e-3, H - .06)], dr, (0, 0, 0)); cm = mat('#FFF8EA', rough=.45, sss=.3, sssr=.15)
    k, n = 200, 16; V = []  # swirl of cream
    for i in range(k): f = i / k; a = f * 2 * math.pi * 3.6; R_ = .55 * (1 - f) ** .8 + .02; y = H + .06 + f * .95; t = .25 * (1 - f) ** .7 + .02; V += [((R_ + t * math.cos(q)) * math.cos(a), y + t * math.sin(q), (R_ + t * math.cos(q)) * math.sin(a)) for q in [2 * math.pi * j / n for j in range(n)]]
    mesh(V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)], cm); lathe([(1e-3, 0), (.6, 0), (.5, .3), (1e-3, .7)], cm, (0, H - .02, 0)); ch = mat('#4A2412', rough=.35, coat=.4)
    for _ in range(60): a, f = rnd.random() * 6.28, rnd.random(); r = .62 * (1 - f) + .1; o = box((r * math.sin(a), H + .22 + f * .85, r * math.cos(a)), (.1, .02, .035), ch, .004); o.rotation_euler = (rnd.random() * 3, rnd.random() * 3, rnd.random() * 3)
    sm = mat(os.environ.get('STRAW', '#E23A22'), rough=.3); n = 24; p0, p1 = mu.Vector((.1, 1.6, -.15)), mu.Vector((.62, H + 1.75, -.3)); d = (p1 - p0).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); V = [tuple(p + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * .075) for p in (p0, p1) for i in range(n)]; o = mesh(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], sm); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .012
if __name__ == '__main__':
    K, out = _a[1:3]; SC = float(_a[3]) if len(_a) > 3 else 1; SMP = int(_a[4]) if len(_a) > 4 else 64
    SIZE = {'burger': (1200, 1100), 'stack': (1100, 1700), 'fries': (1000, 1300), 'pizza': (1400, 1200), 'dosa': (1600, 1000), 'shake': (900, 1500), 'coffee': (1100, 1100), 'frond': (1500, 900), 'paddle': (1500, 700), 'plant': (1200, 1300)}[K]
    sc = reset(int(SIZE[0] * SC), int(SIZE[1] * SC), SMP); sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; world('#FFF4E4', .55)
    if K == 'burger': h = burger(); camera(2.95, 22, 9, 0, (0, h / 2 - .12, 0))
    elif K == 'stack': h = burger(.36); camera(3.05, 20, 8, 0, (0, h / 2 - .1, 0))
    elif K == 'fries':
        fries()
        camera(2.35, 22, 8, 0, (0, 1.28, 0))
    elif K == 'pizza':
        pizza()
        camera(5.1, 24, 50, 0, (0, .05, .05))
    elif K == 'dosa':
        dosa()
        camera(6.3, 24, 33, -6, (0, .12, -.15))
    elif K == 'shake':
        shake()
        camera(2.75, 20, 8, 0, (.02, 2.2, 0))
    elif K == 'coffee':  # filter coffee: steel tumbler in its bowl
        coffee()
        camera(3.3, 24, 24, 0, (0, .78, 0))
    elif K in ('frond', 'paddle', 'plant'):
        import plants; globals().update({k: v for k, v in vars(plants).items() if k[0] != '_'})
        if K == 'frond': frond((-2.6, 0, .5), 0, 5.4, .30, rnd, g=GREENS, arch=.18, flat=True); camera(6.2, 20, 82, 0, (0, .2, 0))
        elif K == 'paddle': paddle((-2.7, 0, 0), 0, 5.4, .1, rnd, GREENS, flat=True); camera(6.2, 20, 78, 0, (0, .2, 0))
        else: palm((0, 0, 0), 4.2, 13, rnd); camera(6.0, 24, 6, 0, (0, 2.6, 0))
    s_ = {'pizza': 1.6, 'dosa': 1.9, 'frond': 2, 'paddle': 2, 'plant': 2}.get(K, 1); area((-4 * s_, 6 * s_, 4 * s_), 2.8 * s_, 430 * s_ ** 2, '#FFF3E2', (0, .8, 0)); area((5 * s_, 3 * s_, 3 * s_), 4 * s_, 130 * s_ ** 2, '#FFE6CC', (0, .8, 0)); area((0, 4 * s_, -5 * s_), 4 * s_, 90 * s_ ** 2, '#FFFFFF', (0, 1, 0)); render(out); print('ok', K)

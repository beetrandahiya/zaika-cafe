"""python scenes.py <style> <out.png> <hero|post|icon> <LINE/LINE> [scale] [samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
rnd = random.Random(7)
style, out, kind, text = sys.argv[1:5]; SC = float(sys.argv[5]) if len(sys.argv) > 5 else 1; SMP = int(sys.argv[6]) if len(sys.argv) > 6 else 72
RW, RH = {'hero': (1600, 640), 'post': (760, 950), 'icon': (400, 400), 'wrap': (640, 640)}[kind]; FW, FH = 10, 10 * RH / RW
lines = text.split('/'); TW, TH = {'hero': (8.9, 2.75), 'post': (8.7, 8.0), 'icon': (7.4, 6.2), 'wrap': (8.4, 6.6)}[kind]; CY = {'hero': 0, 'post': -1.15, 'icon': 0, 'wrap': 0}[kind]
reset(int(RW * SC), int(RH * SC), SMP)
def cam(rx=0, ry=0, w=10, **k): return camera(w, 28, rx, ry, (0, CY, 0), **k)
def W(font, mats, **k): return word(lines, font, TW, TH, mats, **k)
def frame_text(font, track=0, lead=1.12, res=90, fit=1.0):
    """the word as one flat picture covering more than the frame"""
    w, h = int((FW + 5) * res), int((FH + 5) * res); im = np.zeros((h, w)); L = layout(lines, font, track, lead); s = min(TW / span(L), TH / (1 + (len(lines) - 1) * lead)) * fit
    for ch, a, x, y, _ in L:
        if ch == ' ': continue
        b = nd.zoom(a, s * res / PX, order=1); cx = w / 2 + x * s * res; top = h / 2 - (y * s + CY * 0) * res - (kit.PAD[0] + PX * .65) * s * res / PX; X, Y = int(cx - b.shape[1] / 2), int(top); 
        im[Y:Y + b.shape[0], X:X + b.shape[1]] = np.maximum(im[Y:Y + b.shape[0], X:X + b.shape[1]], b)
    return im, res
def imgtex(m, arr, coat=True):
    I = bpy.data.images.new('t', arr.shape[1], arr.shape[0], float_buffer=False); I.pixels.foreach_set(np.dstack([arr[::-1], np.ones(arr.shape[:2])]).astype('f').ravel()); I.pack()
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = I; m.node_tree.links.new(n.outputs[0], bsdf(m).inputs['Base Color']); return I
def quad(w, h, z, m):
    o = mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], m, False); u = o.data.uv_layers.new()
    for l, c in zip(u.data, [(0, 0), (1, 0), (1, 1), (0, 1)]): l.uv = c
    o.location.z = z; return o
def ball(p, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=p); o = bpy.context.object; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def swirl(w, h, pal, seed=3, k=2.2):
    r = np.random.default_rng(seed); N = lambda s: (lambda n: n / n.std())(nd.gaussian_filter(r.standard_normal((h // 4, w // 4)), s, mode='wrap')); Z = lambda n: nd.zoom(n, 4, order=1)[:h, :w]
    a, b = N(34), N(34); yy, xx = np.mgrid[0:h // 4, 0:w // 4]; f = N(30); q = f
    for _ in range(3): q = nd.map_coordinates(q, [yy + a * 26, xx + b * 26], order=1, mode='wrap')
    q = Z(nd.gaussian_filter(q, 1)); v = (q * k) % len(pal); i = v.astype(int); d = v - i; P = np.array([hexs(c) for c in pal]); return np.dstack([nd.gaussian_filter(P[i][:, :, c], 1.1) for c in range(3)]), d
def hexs(c): return [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
POST = None

if style == 'balloon':
    world('#ffd9ec', 1.0); M = [mat('#FF1470', metal=1, rough=.1)]; Y = mat('#FFC400', metal=1, rough=.12)
    W('bagel', M, track=-.02, depth=.46, wrinkle=.38, seam=6, rot=.1, jig=.03, zj=.1); plane(-2.2, mat('#00B4F5', rough=.6)).visible_glossy = False
    got = []; want = {'hero': 9, 'post': 6, 'icon': 3, 'wrap': 6}[kind]
    for _ in range(400):
        r = rnd.uniform(.16, .42); q = (rnd.uniform(-5, 5), CY + rnd.choice((-1, 1)) * (TH / 2 + .15 + rnd.uniform(0, .6)), rnd.uniform(-1.4, -.6))
        if kind == 'post': q = (rnd.choice((-1, 1)) * rnd.uniform(3.7, 4.9), rnd.uniform(-3.2, 4.6), q[2])
        if len(got) < want and all(math.hypot(q[0] - a, q[1] - b) > r + c + .25 for a, b, c in got): got.append((q[0], q[1], r)); ball(q, r, Y)
    area((-5, 7, 7), 5, 700); area((7, 2, 5), 2, 260, '#fff3b0'); area((0, -9, 4), 7, 240, '#ff70c0'); cam(3, -7)

elif style == 'neon':
    world('#0a1418', .25); tile = [mat(c, rough=.12, coat=.6) for c in ('#0B4A4F', '#0D555A', '#083F45')]; T = 1.0
    for i in range(-8, 9):
        for j in range(-17, 15): box((i * T + (j % 2) * T / 2, j * T / 2, -.75), (T * .965, T * .47, .2), rnd.choice(tile), .035, (rnd.uniform(-.012, .012), rnd.uniform(-.012, .012), 0))
    im, res = frame_text(os.environ.get('NEON', 'Kavoon-Regular'), track=.01, lead=1.45, res=80, fit=.94); im = nd.gaussian_filter(im, 1.5); di = nd.distance_transform_edt(im > .5) - nd.distance_transform_edt(im <= .5)
    def tube(level, col, r, z, k):
        m = mat('#000000', emit=k, ecol=col)
        for c in measure.find_contours(nd.gaussian_filter(di, 2.5), level):
            if len(c) < 60: continue
            c = c[:-1][::4]; cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; sp = cu.splines.new('POLY'); sp.points.add(len(c) - 1); sp.use_cyclic_u = True
            for q, (y, x) in zip(sp.points, c): q.co = ((x - im.shape[1] / 2) / res, -(y - im.shape[0] / 2) / res, z, 1)
            o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)
    tube(-13, '#FF2E88', .05, -.22, 9); tube(7, '#FFB13B', .045, -.1, 8); area((-4, 6, 6), 5, 420, '#3fe0d0'); cam(3, -8); POST = 'glow'

elif style == 'melt':
    kit.PAD[:] = [60, 175]; world('#ffe3b8', .55)
    def drip(a, seed=0, **k):
        r = np.random.default_rng(seed); a = a.copy(); H, wd = a.shape; low = H - 1 - np.argmax((a > .5)[::-1], 0); has = (a > .5).any(0); xs = np.where(has & (low > kit.PAD[0] + PX * .8))[0]; yy, xx = np.mgrid[0:H, 0:wd]; last = -99
        for x in xs[8:-8]:
            if x - last < r.integers(24, 50): continue
            last = x; L = r.choice([.18, .3, .5, .85], p=[.3, .3, .25, .15]) * PX; q = r.uniform(7, 11); y0, y1 = low[x] - 14, low[x] + L
            t = np.clip((yy - y0) / (y1 - y0), 0, 1); wdt = q * (1.9 * np.exp(-t * 5) + .62 + .55 * t ** 5); a = np.maximum(a, ((np.hypot(xx - x, yy - np.clip(yy, y0, y1)) < wdt)).astype(float))
        return inflate(nd.gaussian_filter(a, 2.2), **{q: v for q, v in k.items()})
    m = mat('#FFBE0A', rough=.22, coat=1, coatr=.05, sss=.2, sssr=.15); word(lines, 'chango', TW, TH * .92, [m], fn=drip, track=-.05, lead=1.3, depth=.34, seed=4, rot=.0)
    plane(-.42, mat('#E3140B', rough=.42)); area((-5, 8, 7), 5, 780, '#fff4dd'); area((7, 4, 5), 2, 220, '#ffd18a'); area((0, -8, 6), 6, 140, '#ff6a4a'); cam(-2, 7)

elif style == 'fuzz':
    world('#e9d5ff', .8); cols = ['#C6FF00', '#FF4B1F', '#FF3FA4', '#00D5FF', '#FFD500']; O, s = W('bagel', None, track=.12, depth=.2, rot=.05, jig=.03, seed=2, lead=1.28)
    for i, o in enumerate(O):
        m = mat(cols[i % 5], rough=.75, sheen=.4); o.data.materials.append(m); me = o.data; n = len(me.polygons); A = np.empty(n); me.polygons.foreach_get('area', A); C = np.empty(n * 3); me.polygons.foreach_get('center', C); Nn = np.empty(n * 3); me.polygons.foreach_get('normal', Nn); C, Nn = C.reshape(-1, 3), Nn.reshape(-1, 3)
        r = np.random.default_rng(i); cnt = int(min(70000, 11000 * A.sum())); ix = r.choice(n, cnt, p=A / A.sum()); L = .17 * min(s, 3.2) / 2.4 * r.uniform(.55, 1.15, cnt)[:, None]; P = C[ix] + r.normal(0, .012 * s, (cnt, 3)); clump = nd.gaussian_filter(r.standard_normal((40, 40, 3)), (1.2, 1.2, 0)) * 3; g = ((P[:, :2] / s + .8) * 22).astype(int) % 40
        D = Nn[ix] + r.normal(0, .22, (cnt, 3)) + clump[g[:, 0], g[:, 1]] * .55; D /= np.linalg.norm(D, axis=1)[:, None]; K = 6; t = np.linspace(0, 1, K)[None, :, None]; Q = P[:, None] + D[:, None] * L[:, None] * t + np.array([0, -1, .12]) * (t ** 2) * L[:, None] * .55
        h = bpy.data.hair_curves.new('h'); h.add_curves([K] * cnt); h.attributes['position'].data.foreach_set('vector', Q.astype('f').ravel()); rad = np.tile(np.linspace(1, .15, K) * .0075 * s ** .5, cnt).astype('f'); (h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', rad); h.materials.append(m)
        ho = bpy.data.objects.new('h', h); bpy.context.scene.collection.objects.link(ho); ho.location, ho.rotation_euler = o.location, o.rotation_euler
    plane(-1.0, mat('#6A1BFF', rough=.55)); area((-5, 8, 7), 5, 900); area((7, 2, 6), 3, 260, '#ffd9a0'); cam(4, -6)

elif style == 'disco':
    world('#7a2bd6', .55); O, s = W('TitanOne-Regular', None, track=.05, depth=.3, power=.35, rot=.03); mir = mat('#F4F0FF', metal=1, rough=.045); dark = mat('#1a0d24', rough=.5); ts = .125 * (s / 2.6) ** .5
    for i, o in enumerate(O):
        o.data.materials.append(dark); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = ts; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V = np.array([v.co[:] for v in me.vertices]); F = np.array([p.vertices[:] for p in me.polygons if len(p.vertices) == 4]); q = V[F]; ce = q.mean(1, keepdims=True); n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        r = np.random.default_rng(i); d = (q - ce) * .9; d = d - (d * n[:, None]).sum(2, keepdims=True) * n[:, None]; tilt = r.normal(0, .075, (len(q), 1, 3)); d = d + np.cross(np.broadcast_to(tilt, d.shape), d); q2 = ce + d + n[:, None] * .02; t = mesh(q2.reshape(-1, 3), np.arange(len(q2) * 4).reshape(-1, 4), mir, False); t.location, t.rotation_euler = o.location, o.rotation_euler; o.modifiers.remove(md); o.scale = (.985,) * 3
    pal = ['#FF1FA8', '#FF1FA8', '#2B6BFF', '#FFB02E', '#ffffff', '#9A3CFF']
    for i in range(300):
        a, b = rnd.uniform(-1.5, 1.5), rnd.uniform(-1.3, 1.3); D = 15; p = (D * math.sin(a), D * math.sin(b), D * math.cos(a) * math.cos(b) + 1); q = rnd.uniform(.35, 1.5); o = ball(p, q, mat('#000000', emit=rnd.uniform(6, 20), ecol=rnd.choice(pal))); o.visible_diffuse = False; o.visible_camera = False; o.visible_shadow = False
    plane(-1.1, mat('#E0118F', rough=.3))
    for i in range(130):
        o = mesh([(math.cos(t * .785) * .13, math.sin(t * .785) * .085, 0) for t in range(8)], [tuple(range(8))], mat('#000000', emit=rnd.uniform(.7, 2.4), ecol=rnd.choice(pal)), False); o.location = (rnd.uniform(-7, 7), rnd.uniform(-7, 7), -1.09); o.rotation_euler = (0, 0, rnd.uniform(-.6, .6)); k = rnd.uniform(.5, 1.3); o.scale = (k, k, 1)
    area((-4, 7, 6), 4, 620, '#ffd0f0'); area((6, -4, 6), 3, 350, '#3f7bff'); cam(3, -9); POST = 'star'

elif style == 'echo':
    world('#ffffff', .7); im, res = frame_text('LilitaOne-Regular', track=.03, lead=1.1, res={'hero': 70, 'post': 44, 'wrap': 50, 'icon': 50}[kind], fit=.93); h, w = im.shape; yy, xx = np.mgrid[0:h, 0:w]; ux, uy = (xx - w / 2) / res, (yy - h / 2) / res
    wx = xx + res * (.20 * np.sin(uy * 1.9 + .6) + .1 * np.sin(ux * 1.2)); wy = yy + res * (.34 * np.sin(ux * .95 + .4)); a = nd.map_coordinates(im, [wy, wx], order=1); d = nd.distance_transform_edt(a <= .5) / res; d = nd.gaussian_filter(d, 3 * res / 70) + .05 * np.sin(ux * 2.2 + uy * 3)
    pal = ['#FF2D16', '#FF8A00', '#FFD400', '#FF6FB5', '#1D2BFF']; step = .245; n = 17
    slab(a > .5, .0, .34, mat('#FFF6E5', rough=.2, coat=.6), w, h, res)
    for i in range(1, n): slab(d < i * step, -.13 * i, -.13 * i + .2, mat(pal[(i - 1) % 5], rough=.28, coat=.5), w, h, res)
    plane(-.13 * n, mat(pal[(n - 1) % 5], rough=.3)); sun((-38, -34, 0), 3.6, '#fff4e0', 3); area((5, 4, 9), 6, 260); cam(0, 0)

elif style == 'block':
    world('#ffffff', .75); H = TH if kind != 'hero' else 3.0; F = bpy.data.fonts.load(f'{FD}/dela.ttf'); fl = CY - {'hero': 1.5, 'post': 3.4, 'icon': 3, 'wrap': 3.4}[kind]; cols = ['#FF2A2A', '#0D5BFF', '#FFC800', '#FF5FB0', '#00B46A']
    def stripe(a, b, sc, ax='Z', name='WAVE'):
        m = mat(a, rough=.45); N = m.node_tree.nodes; l = m.node_tree.links; c = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.bands_direction = ax; w.inputs['Scale'].default_value = sc; r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[0].color = hexc(a); r.color_ramp.elements[1].position = .5; r.color_ramp.elements[1].color = hexc(b); l.new(c.outputs['Object'], w.inputs['Vector']); l.new(w.outputs[0], r.inputs[0]); l.new(r.outputs[0], bsdf(m).inputs['Base Color']); return m
    def check(a, b, sc):
        m = mat(a, rough=.35, coat=.3); N = m.node_tree.nodes; c = N.new('ShaderNodeTexCoord'); k = N.new('ShaderNodeTexChecker'); k.inputs['Color1'].default_value = hexc(a); k.inputs['Color2'].default_value = hexc(b); k.inputs['Scale'].default_value = sc; m.node_tree.links.new(c.outputs['Object'], k.inputs['Vector']); m.node_tree.links.new(k.outputs[0], bsdf(m).inputs['Base Color']); return m
    sd = stripe('#101014', '#FFFDF5', 1.35); nl = len(lines); lh = {'hero': 2.75, 'post': 6.6 / nl, 'icon': 5.6, 'wrap': 6.4 / nl}[kind]; q = 0
    for j, ln in enumerate(lines):
        obs = []; 
        for ch in ln:
            c = bpy.data.curves.new(ch, 'FONT'); c.body = ch; c.font = F; c.size = 1; c.extrude = .3; o = bpy.data.objects.new(ch, c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); obs.append(me)
        ws = [max(v.co.x for v in m.vertices) - min(v.co.x for v in m.vertices) for m in obs]; ht = max(v.co.y for v in obs[0].vertices); gap = .07; s = min((TW - .3) / (sum(ws) + gap * (len(ws) - 1)), lh / ht); x = -s * (sum(ws) + gap * (len(ws) - 1)) / 2
        for me, wd in zip(obs, ws):
            o = bpy.data.objects.new('L', me); bpy.context.scene.collection.objects.link(o); x0 = min(v.co.x for v in me.vertices); me.materials.append(mat(cols[q % 5], rough=.35, coat=.3)); me.materials.append(sd)
            for p in me.polygons: p.material_index = 0 if abs(p.normal.z) > .9 else 1
            sy = min(lh / ht * .985, s * 1.75); o.scale = (s, sy, 1.9 if kind != 'icon' else 2.6); o.location = (x - x0 * s, fl + (nl - 1 - j) * (sy * ht * 1.015), 0); x += (wd + gap) * s; q += 1
    f = mesh([(-40, fl, -9), (40, fl, -9), (40, fl, 30), (-40, fl, 30)], [(0, 3, 2, 1)], None, False); f.data.materials.append(check('#101014', '#FFFDF5', 1.25))
    for i in range(-14, 14): box((i * 1.0 + .5, fl + 8, -3.2), (1.0, 16, .1), mat(['#FFC800', '#FF5FB0', '#00B46A', '#FFFDF5', '#0D5BFF', '#FF2A2A'][i % 6], rough=.6))
    if kind == 'hero':
        for x, r, m in ((-5.2, .55, sd), (5.1, .5, mat('#FF2A2A', rough=.2, coat=.6))): ball((x, fl + r, 1.2), r, m)
    sun((-42, 38, 0), 3.4, '#fff1d6', 1.2); cam(11, -17, 10.8)

elif style == 'pixel':
    G = {'Z': '11111,00001,00010,00100,01000,10000,11111', 'A': '01110,10001,10001,11111,10001,10001,10001', 'I': '111,010,010,010,010,010,111', 'K': '10001,10010,10100,11000,10100,10010,10001', 'T': '11111,00100,00100,00100,00100,00100,00100', 'C': '01111,10000,10000,10000,10000,10000,01111', 'O': '01110,10001,10001,10001,10001,10001,01110', 'L': '10000,10000,10000,10000,10000,10000,11111', 'E': '11111,10000,10000,11110,10000,10000,11111', 'V': '10001,10001,10001,10001,10001,01010,00100', 'U': '10001,10001,10001,10001,10001,10001,01110', 'P': '11110,10001,10001,11110,10000,10000,10000', '2': '01110,10001,00001,00110,01000,10000,11111', '!': '1,1,1,1,1,0,1'}
    world('#1a1040', .5); rows = ['#FFE600', '#FFB300', '#FF7A00', '#FF3D3D', '#FF1F8F', '#C026FF', '#6B3BFF']; M = [mat(c, rough=.2, coat=.5, emit=.55, ecol=c) for c in rows]; sm = mat('#1B1464', rough=.3, coat=.5); wid = max(sum(len(G[c].split(',')[0]) + 1 for c in ln) - 1 for ln in lines); u = min(TW * .93 / wid, TH / (len(lines) * 8.4 - 1.4)); tot = len(lines) * 8.4 - 1.4
    for j, ln in enumerate(lines):
        x = -(sum(len(G[c].split(',')[0]) + 1 for c in ln) - 1) / 2
        for ch in ln:
            g = G[ch].split(',')
            for a, rw in enumerate(g):
                for b, v in enumerate(rw):
                    if v == '1':
                        X, Y = (x + b + .5) * u, (tot / 2 - j * 8.4 - a - .5) * u; box((X, Y, 0), (u * .94,) * 3, M[a], u * .1); box((X, Y, -u), (u * .94,) * 3, sm, u * .1); box((X, Y, -2 * u), (u * .94,) * 3, sm, u * .1)
            x += len(g[0]) + 1
    k = .36; led = [mat('#000000', emit=e, ecol=c) for e, c in ((.10, '#4B3BFF'), (.16, '#4B3BFF'), (.5, '#00E5FF'), (1.4, '#FF1F8F'), (1.2, '#00E5FF'))]
    for i in range(-24, 25):
        for j in range(-34, 35):
            if abs(j * k) > FH / 2 + 5: continue
            wv = math.sin(i * .35) * 2.2 + math.sin(i * .13 + 1) * 3; e = 3 if j == round(wv - 7) else 4 if j == round(wv + 8) else 2 if rnd.random() < .02 else rnd.choice((0, 0, 1)); box((i * k, j * k, -3 * u - .5), (k * .72, k * .72, .1), led[e])
    plane(-3 * u - .6, mat('#0A0726', rough=.4)); area((-5, 7, 8), 4, 520); area((6, -3, 6), 3, 200, '#00c8ff'); cam(14, -20, 10.4); POST = 'glow'

elif style == 'jelly':
    world('#ffffff', 1.0); cols = ['#FF0A3C', '#FF7A00', '#FF1F9C', '#0A6BFF', '#9A1BFF']; M = [mat(c, rough=.03, trans=.72, ior=1.38, coat=1, emit=.22, ecol=c) for c in cols]; bub = mat('#ffffff', rough=.0, trans=1, ior=.75); O, s = W('coiny', M, track=-.03, depth=.42, rot=.12, jig=.05, zj=.06, seed=5)
    for o in O:
        zz = [v.co for v in o.data.vertices]
        for _ in range(9):
            c = rnd.choice(zz); ball((o.location.x + c.x * .93, o.location.y + c.y * .93, o.location.z + rnd.uniform(-.1, .25) * s * .5), rnd.uniform(.025, .075), bub)
    plane(-.46 * s, mat('#B4F500', rough=.35)); area((-4, 7, 6), 3, 620); area((6, 5, 3), 2, 300); area((0, -7, 5), 5, 160, '#ffd0f0'); cam(4, 8)

elif style == 'chrome':
    pal = ['#FF4A1C', '#FFF3DC', '#FF9ECF', '#1330FF', '#FFB400', '#00A88F']; A, d = swirl(2400, 2400, pal, 11, 2.4); lin = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4); m = mat('#ffffff', rough=.12, coat=1, coatr=.03); I = imgtex(m, A); B = quad(22, 22, -1.0, m); kit.PAD[:] = [70, 120]; bpy.context.scene.view_settings.view_transform = 'Standard'
    N = m.node_tree.nodes; bi = bpy.data.images.new('b', 2400, 2400, float_buffer=True); hh = np.minimum(np.minimum(d, 1 - d) * 5, 1); hh = nd.gaussian_filter(np.sqrt(hh), 2.5); bi.pixels.foreach_set(np.dstack([hh[::-1]] * 3 + [np.ones_like(hh)]).astype('f').ravel()); bi.colorspace_settings.name = 'Non-Color'; bi.pack(); t = N.new('ShaderNodeTexImage'); t.image = bi; bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .16; bp.inputs['Strength'].default_value = .8; m.node_tree.links.new(t.outputs[0], bp.inputs['Height']); m.node_tree.links.new(bp.outputs[0], bsdf(m).inputs['Normal'])
    world('#ffffff', .9); Wd = bpy.context.scene.world.node_tree; e = Wd.nodes.new('ShaderNodeTexEnvironment'); hz = np.zeros((256, 512, 3)); yy = np.linspace(1, -1, 256)[:, None]; hz[:] = np.where(yy > .35, .95, np.where(yy > -.05, .75, .06))[:, :, None] * np.array([1, .98, .96]); hz[(np.abs(yy - .18) < .07)[:, 0]] = [.05, .06, .3]; ei = bpy.data.images.new('e', 512, 256, float_buffer=True); ei.pixels.foreach_set(np.dstack([hz[::-1], np.ones((256, 512))]).astype('f').ravel()); ei.pack(); e.image = ei; tc = Wd.nodes.new('ShaderNodeTexCoord'); mp = Wd.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (-math.pi / 2, 0, 0); Wd.links.new(tc.outputs['Generated'], mp.inputs[0]); Wd.links.new(mp.outputs[0], e.inputs[0]); Wd.links.new(e.outputs[0], next(n for n in Wd.nodes if n.type == 'BACKGROUND').inputs[0])
    W('caprasimo', [mat('#F6F7FF', metal=1, rough=.03)], track=.03, depth=.3, rot=.03, lead=1.25); area((-5, 7, 7), 5, 900); area((0, 0, 14), 12, 700); area((6, -4, 6), 3, 150, '#ffd0a0'); cam(3, -6)

render(out)
if POST:
    im = np.asarray(Image.open(out).convert('RGB'), float) / 255; k = im.shape[1] / 1600 * (1 if kind == 'hero' else 2); br = np.clip(im - .55, 0, 1) * 1.6
    if POST == 'glow': im = 1 - (1 - im) * (1 - np.clip(.55 * nd.gaussian_filter(br, (9 * k, 9 * k, 0)) + .75 * nd.gaussian_filter(br, (38 * k, 38 * k, 0)), 0, 1))
    if POST == 'star':
        b2 = np.clip(im.min(2) - .9, 0, .1)[:, :, None] * 10; g = nd.gaussian_filter1d(b2, 14 * k, 0) + nd.gaussian_filter1d(b2, 14 * k, 1); im = 1 - (1 - im) * (1 - np.clip(1.1 * g + .28 * nd.gaussian_filter(br, (16 * k, 16 * k, 0)), 0, 1))
    Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8')).save(out)
print('ok', style, kind)

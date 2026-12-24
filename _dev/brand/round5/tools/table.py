"""python table.py <brand> <out.png> [scale] [samples] : cup, bag and menu on a cafe table (units: decimetres)"""
import sys; _a = sys.argv[:]; import os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); K, out = _a[1:3]; SC = float(_a[3]) if len(_a) > 3 else 1; SMP = int(_a[4]) if len(_a) > 4 else 72; TEX = os.environ.get('TEX', '.'); c = json.load(open(H + '/brands.json'))[K]['c']
sc = reset(int(1400 * SC), int(1000 * SC), SMP); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.25; world('#F3EDE4', .45)
def tex(path, rough=.6, coat=0):
    m = mat('#ffffff', rough=rough, coat=coat, coatr=.1); n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.abspath(path)); n.extension = 'EXTEND'; m.node_tree.links.new(n.outputs[0], bsdf(m).inputs['Base Color']); return m
def lathe(prof, m, at=(0, 0, 0), n=128, uv=None):
    V = [(at[0] + r * math.sin(2 * math.pi * i / n), at[1] + y, at[2] + r * math.cos(2 * math.pi * i / n)) for r, y in prof for i in range(n)]; o = mesh(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], m)
    if uv:
        u = o.data.uv_layers.new(); k = 0; y0, y1 = prof[0][1], prof[-1][1]
        for j in range(len(prof) - 1):
            for i in range(n):
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): x = a / n - uv[1]; x = x - 1 if x >= .5 else x; u.data[k].uv = (.5 + x * uv[0], .5 + ((prof[b][1] - y0) / (y1 - y0) - .5) * 1.0); k += 1
    return o
def quad(p, m, back=None):
    o = mesh(p, [(0, 1, 2, 3)], m, False); u = o.data.uv_layers.new()
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = q
    return o
# table and wall
wd = K in ('script', 'block', 'roundel', 'tall')
def surf():
    m = mat('#E9E3D8', rough=.22 if not wd else .4); N, Lk = m.node_tree.nodes, m.node_tree.links; g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, 1, 5) if wd else (.5, .5, .5); mp.inputs['Rotation'].default_value = (0, .1 if wd else .6, 0); Lk.new(g.outputs['Position'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 9; n.inputs['Distortion'].default_value = .2 if wd else 2.2; Lk.new(mp.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    if wd: e[0].position, e[1].position = .3, .7; e[0].color, e[1].color = hexc('#6E4322'), hexc('#B47A45')
    else: e[0].position, e[1].position = .46, .54; e[0].color, e[1].color = hexc('#F1ECE3'), hexc('#EDE7DC'); x = e.new(.5); x.color = hexc('#D6CFC4')
    Lk.new(n.outputs[0], r.inputs[0]); Lk.new(r.outputs[0], bsdf(m).inputs['Base Color']); return m
box((0, -.2, 0), (24, .4, 9), surf(), .06)
wc = {'brasserie': c['bg'], 'script': c['bg'], 'deco': '#EFE3C8', 'wide': '#D9DDEA', 'block': c['bg'], 'bar': '#B91A1A', 'roundel': '#4A3B31', 'bakery': '#E3B07C', 'diner': c['bg'], 'tall': c['paper']}[K]
wall = mat(wc, rough=.6); box((0, 4, -5.5), (40, 14, .4), wall)
if K in ('wide', 'bar', 'diner', 'brasserie', 'deco', 'bakery'):  # tiled wall: real grout lines
    m = mat(wc, rough=.18); t = m.node_tree.nodes.new('ShaderNodeTexBrick'); g = m.node_tree.nodes.new('ShaderNodeNewGeometry'); I = t.inputs; I['Color1'].default_value = hexc(wc); I['Color2'].default_value = hexc(wc); I['Mortar'].default_value = hexc('#CFC8BC' if K != 'brasserie' else '#0B1730'); I['Scale'].default_value = 1; I['Brick Width'].default_value = 1.5; I['Row Height'].default_value = .75; I['Mortar Size'].default_value = .025
    m.node_tree.links.new(g.outputs['Position'], I['Vector']); m.node_tree.links.new(t.outputs[0], bsdf(m).inputs['Base Color']); quad([(-20, 0, -5.29), (20, 0, -5.29), (20, 11, -5.29), (-20, 11, -5.29)], m)
# bag: soft paper with folded sides
BW, BH, BD = 2.7, 3.45, 1.3; bm = tex(f'{TEX}/{K}-bag.png', .75); im = Image.open(f'{TEX}/{K}-bag.png').convert('RGB'); edge = '#%02x%02x%02x' % im.getpixel((8, 300)); sm = mat(edge, rough=.78); a = math.radians(13)
def pt(x, y, z): return (-1.75 + x * math.cos(a) + z * math.sin(a), y, -1.7 - x * math.sin(a) + z * math.cos(a))
nx, ny = 18, 24; V = []; uvs = []; rnd = random.Random(4)
nz = nd.gaussian_filter(np.random.RandomState(5).randn(ny + 1, nx + 1), 2.2) * .22
for j in range(ny + 1):
    for i in range(nx + 1): u, v = i / nx, j / ny; V.append(pt((u - .5) * BW, v * BH, BD / 2 * (1 - .16 * v) + nz[j, i] * .5 * math.sin(math.pi * u))); uvs.append((u, v))
F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; o = mesh(V, F, bm); ul = o.data.uv_layers.new()
for k, l in enumerate(o.data.loops): ul.data[k].uv = uvs[l.vertex_index]
z1 = BD / 2 * .84
for sx in (-1, 1):
    x = sx * BW / 2; inn = x - sx * .28; mesh([pt(x, 0, BD / 2), pt(x, BH, z1), pt(inn, BH, 0), pt(x - sx * .04, 0, 0), pt(x, BH, -z1), pt(x, 0, -BD / 2)], [(0, 1, 2, 3), (3, 2, 4, 5)], sm, False)
quad([pt(-BW / 2, 0, -BD / 2), pt(BW / 2, 0, -BD / 2), pt(BW / 2, BH, -z1), pt(-BW / 2, BH, -z1)], sm)
import mathutils as mu
def tube(P, r, m, n=10):
    for p, q in zip(P, P[1:]):
        p, q = mu.Vector(p), mu.Vector(q); d = (q - p).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); W = [s + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * r for s in (p, q) for i in range(n)]; mesh([tuple(x) for x in W], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
rope = mat('#E8DCC4' if K not in ('deco', 'wide') else ('#16130F' if K == 'deco' else '#1C3FDC'), rough=.9)
for zz in (z1 - .03, -z1 + .03): tube([pt(-.62 * math.cos(math.pi * t / 20), BH - .25 + 1.15 * math.sin(math.pi * t / 20) ** .8, zz) for t in range(21)], .045, rope)
# cup
cx, cz = .72, .9; Q = 1.5; m = tex(f'{TEX}/{K}-wrap.png', .3, .4); lathe([(.31 * Q, 0), (.44 * Q, 1.18 * Q)], m, (cx, 0, cz), uv=(1.9, .012))
bpy.context.scene.collection.objects[-1].name = 'cup'; s = 1.0
L_ = {'brasserie': '#F8F1E6', 'script': '#F8EFE2', 'deco': '#16130F', 'wide': '#FFFFFF', 'block': '#F6EFDF', 'bar': '#C71F1D', 'roundel': '#F4EADB', 'bakery': '#FBF0D9', 'diner': '#F2643D', 'tall': '#3B1028'}[K]
lathe([(x * Q, y * Q) for x, y in ((.44, 1.17), (.468, 1.17), (.472, 1.22), (.45, 1.245), (.425, 1.25), (.40, 1.34), (.385, 1.355), (.35, 1.355), (.338, 1.325), (0, 1.325))], mat(L_, rough=.25, coat=.3), (cx, 0, cz))
# menu card leaning on the wall side, and small cards
mm = tex(f'{TEX}/{K}-menu.png', .45); mw, mh = 2.1, 2.97; b = math.radians(-11); tl = math.radians(10)
def mp(x, y): return (2.75 + x * math.cos(b), y * math.cos(tl) + .02, -1.9 - x * math.sin(b) - y * math.sin(tl))
quad([mp(-mw / 2, 0), mp(mw / 2, 0), mp(mw / 2, mh), mp(-mw / 2, mh)], mm); box((3.05 - .28, 1.35, -2.75), (1.4, 2.7, .5), mat(L_ if K != 'deco' else '#F7C234', rough=.6), .02, (0, b, 0)) if 0 else None
quad([(mp(x, y)[0], mp(x, y)[1], mp(x, y)[2] - .03) for x, y in ((mw / 2, 0), (-mw / 2, 0), (-mw / 2, mh), (mw / 2, mh))], mat(c['bg'], rough=.6)); box((mp(0, 0)[0], .09, mp(0, 0)[2] - .02), (1.3, .18, .34), mat('#8A5A32', rough=.5), .02, (0, b, 0))
LG = json.load(open(H + '/logos.json'))[K]; cc = mat(c['bg'] if K not in ('bar',) else '#FFFCF4', rough=.55); 
for i, (x, z, r) in enumerate(((2.35, 1.25, .32), (2.42, 1.38, .22), (2.38, 1.36, .28))): box((x, .012 + i * .022, z), (.9, .02, .55), cc, .004, (0, r, 0))
k = .3 / LG['word']['h'] if K in ('block', 'tall') else .6 / LG['word']['w']
for p in LG['word']['parts']:
    cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'FRONT'
    for q in p['poly']:
        sp = cu.splines.new('POLY'); sp.points.add(len(q) - 1); sp.use_cyclic_u = True
        for i, (x, y) in enumerate(q): sp.points[i].co = (x * k, y * k, 0, 1)
    o = bpy.data.objects.new('l', cu); sc.collection.objects.link(o); cu.materials.append(mat(c[p['role']], rough=.5)); o.location = (2.38, .068, 1.36); o.rotation_euler = mu.Euler((-math.pi / 2, .28, 0), 'XYZ')
area((-6, 8, 6), 3.2, 950, '#FFF2DF', (0, 1, 0)); area((8, 5, 5), 5, 190, '#E6EEFF', (0, 1, 0)); area((0, 9, -2), 4, 160, '#FFE9CC', (0, 2, -5))
camera(7.6, 30, 10, 3, (.42, 1.84, -.8)); render(out); print('ok table')

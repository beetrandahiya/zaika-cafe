"""3D lettering kit (Blender as a Python module). Letters become volumes, volumes become meshes, Cycles renders them. No generated images."""
import bpy, math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from skimage import measure
FD = os.environ.get('FONTS', '.'); PX = 150  # pixels per cap height
PAD = [60, 60]  # empty margin round a letter: sides and top, bottom

def hexc(h):
    h = h.lstrip('#'); h = ''.join(x * 2 for x in h) if len(h) == 3 else h; c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

def reset(w, h, samples=72, view='Standard', exposure=0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 10; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.view_settings.view_transform = view; s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; return s

def world(col, k=1):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = hexc(col); b.inputs[1].default_value = k

def mat(col='#ffffff', name='m', **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = hexc(col)
    for a, v in k.items():
        a = {'metal': 'Metallic', 'rough': 'Roughness', 'trans': 'Transmission Weight', 'ior': 'IOR', 'coat': 'Coat Weight', 'coatr': 'Coat Roughness', 'sss': 'Subsurface Weight', 'sssr': 'Subsurface Scale', 'emit': 'Emission Strength', 'ecol': 'Emission Color', 'sheen': 'Sheen Weight'}[a]
        b.inputs[a].default_value = hexc(v) if a == 'Emission Color' else v
    m['b'] = b.name; return m
def bsdf(m): return m.node_tree.nodes[m['b']]

def camera(width, fov=28, rx=0, ry=0, at=(0, 0, 0), aspect_h=False):
    s = bpy.context.scene; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o
    c.sensor_fit = 'HORIZONTAL'; c.angle = math.radians(fov); d = width / 2 / math.tan(math.radians(fov / 2)); rx, ry = math.radians(rx), math.radians(ry)
    import mathutils as mu
    v = mu.Vector((math.sin(ry) * math.cos(rx), math.sin(rx), math.cos(ry) * math.cos(rx))) * d; at = mu.Vector(at); o.location = at + v
    z = v.normalized(); x = mu.Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); o.rotation_euler = mu.Matrix((x, y, z)).transposed().to_euler(); return o

def area(loc, size, power, col='#ffffff', at=(0, 0, 0), sy=None):
    import mathutils as mu
    l = bpy.data.lights.new('l', 'AREA'); l.energy = power; l.color = hexc(col)[:3]; l.size = size; l.shape = 'RECTANGLE'; l.size_y = sy or size
    o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (mu.Vector(loc) - mu.Vector(at)).to_track_quat('Z', 'Y').to_euler(); return o
def sun(rot, k, col='#ffffff', ang=2):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = k; l.color = hexc(col)[:3]; l.angle = math.radians(ang); o = bpy.data.objects.new('s', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]; return o

def mesh(v, f, m=None, smooth=True, name='o'):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], f if isinstance(f, list) else f.tolist()); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def box(loc, dim, m, bevel=0, rot=(0, 0, 0)):
    x, y, z = [d / 2 for d in dim]; v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    o = mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False); o.location = loc; o.rotation_euler = rot
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    return o
def plane(z, m, s=60, loc=(0, 0)): o = mesh([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [(0, 1, 2, 3)], m, False); o.location = (*loc, z); return o

def glyph(font, ch, pad, wght=None):
    lo = PAD[1]
    f = ImageFont.truetype(f'{FD}/{font}.ttf', 100)
    b = f.getbbox('H'); f = ImageFont.truetype(f'{FD}/{font}.ttf', int(100 * PX / (b[3] - b[1])))
    if wght: f.set_variation_by_axes(wght)
    bb = f.getbbox(ch); base = f.getbbox('H')[3]; W, H = bb[2] - bb[0] + 2 * pad, int(PX * 1.5) + pad + lo
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).text((pad - bb[0], pad + PX * 1.15 - base), ch, font=f, fill=255)
    return np.asarray(im, float) / 255, f.getlength(ch) / PX, bb[0] / PX

def layout(lines, font, track=0, lead=1.12, wght=None):
    """-> [(char, array, x, y)] where x,y place the array's pad corner / baseline, in cap heights, centred"""
    out = []; pad = PAD[0]
    for j, ln in enumerate(lines):
        x, row = 0, []
        for ch in ln:
            a, adv, lsb = glyph(font, ch, pad, wght); row.append([ch, a, x + lsb, a.shape[1] / PX - 2 * pad / PX]); x += adv + track
        x0 = row[0][2]; x1 = row[-1][2] + row[-1][3]; mid = (x0 + x1) / 2
        out += [(c, a, u + w / 2 - mid, ((len(lines) - 1) / 2 - j) * lead, w) for c, a, u, w in row]
    return out
def span(L): return max(l[2] + l[4] / 2 for l in L) - min(l[2] - l[4] / 2 for l in L)

def poisson(mask, it=900):
    """soap-film height over a letter: what an inflated sheet does"""
    u = nd.distance_transform_edt(mask > .5); u = u * u.max(); m = mask > .5
    for lv in (4, 2, 1):
        ms = m[::lv, ::lv]; w = u[::lv, ::lv].copy() * ms
        for _ in range(it // 2 if lv > 1 else 220):
            w[1:-1, 1:-1] = (w[:-2, 1:-1] + w[2:, 1:-1] + w[1:-1, :-2] + w[1:-1, 2:] + lv * lv * 1.0) / 4 * ms[1:-1, 1:-1]
        u = (nd.zoom(w, lv, order=1)[:m.shape[0], :m.shape[1]] if lv > 1 else w); 
        if u.shape != m.shape: u = np.pad(u, [(0, m.shape[0] - u.shape[0]), (0, m.shape[1] - u.shape[1])])
    return u

def inflate(a, depth=.3, wrinkle=0, seam=0, seed=0, power=.5, flat=None, step=2):
    """letter image -> closed puffy mesh (vertices in cap heights, centred in x, baseline-ish centre in y)"""
    a = nd.gaussian_filter(a, 1.2); m = a > .5; din, idx = nd.distance_transform_edt(m, return_indices=True); dout = nd.distance_transform_edt(~m)
    u = poisson(a); h = (u / u.max()) ** power * depth * PX
    if flat: h = np.minimum(h, flat * PX) if power else h
    if wrinkle:
        r = np.random.default_rng(seed); n = nd.gaussian_filter(r.standard_normal(a.shape), 7); n /= np.abs(n).max(); wn = n[idx[0], idx[1]]
        h *= 1 - wrinkle * np.exp(-din / 22) * (np.abs(wn) * 2.0)
    h = nd.gaussian_filter(np.where(m, h, 0), 1.0)
    f2 = nd.gaussian_filter(np.where(m, h * h, -dout * 30), 1.2)
    zmax = int(h.max()) + 6; zs = np.arange(-zmax, zmax + 1, step); f = f2[::step, ::step, None] - (zs * 1.0)[None, None, :] ** 2; f = f / (30 + 1.2 * np.abs(zs)[None, None, :])
    if seam: rim = np.where(m, 9, seam - dout)[::step, ::step, None]; f = np.maximum(f, np.minimum(rim, 2.2 - np.abs(zs)[None, None, :]))
    v, fc, _, _ = measure.marching_cubes(f, 0); H, W = a.shape
    for _ in range(3): v = smooth(v, fc)
    V = np.c_[(v[:, 1] * step - W / 2) / PX, -(v[:, 0] * step - (PAD[0] + PX * .65)) / PX, (v[:, 2] * step - zmax) / PX]
    return V, fc[:, ::-1]

def slab(a, z0, z1, m, W, H, res, name='slab'):
    """whole-frame picture mask -> thick sheet between z0 and z1"""
    a = nd.gaussian_filter(np.pad(a.astype(float), 3), 1.4)[:, :, None] - .5; n = 5; f = np.repeat(a, n, 2); f[:, :, 0] = -.5; f[:, :, -1] = -.5; f[0], f[-1] = -.5, -.5; f[:, 0], f[:, -1] = -.5, -.5
    v, fc, _, _ = measure.marching_cubes(f, 0); h, w = a.shape[:2]
    return mesh(np.c_[(v[:, 1] - w / 2) / res, -(v[:, 0] - h / 2) / res, z0 + (v[:, 2] - .5) / (n - 2) * (z1 - z0)], fc[:, ::-1], m, name=name)

def smooth(v, f, k=.6):
    n = len(v); a = np.zeros_like(v, dtype=float); c = np.zeros(n)
    for i, j in ((0, 1), (1, 2), (2, 0)):
        np.add.at(a, f[:, i], v[f[:, j]]); np.add.at(c, f[:, i], 1)
    return v * (1 - k) + k * a / np.maximum(c, 1)[:, None]

def word(lines, font, W, H=None, mats=None, fn=None, track=0, lead=1.12, jig=0, zj=0, rot=0, seed=1, **k):
    """build and fit a word into W x H scene units, centred on the origin"""
    L = layout(lines, font, track, lead); w = span(L); h = 1 + (len(lines) - 1) * lead; s = min(W / w, (H or 1e9) / h); R = random.Random(seed); out = []
    for i, (ch, a, x, y, _) in enumerate(L):
        if ch == ' ': continue
        V, F = (fn or inflate)(a, seed=seed * 50 + i, **k); o = mesh(V * s, F, mats[i % len(mats)] if mats else None, name=ch)
        o.location = (x * s, (y + R.uniform(-jig, jig)) * s, R.uniform(-zj, zj) * s + (i % 2) * .001); o.rotation_euler = (R.uniform(-rot, rot) * .6, R.uniform(-rot, rot), R.uniform(-rot, rot)); o['s'] = s; out.append(o)
    return out, s

def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

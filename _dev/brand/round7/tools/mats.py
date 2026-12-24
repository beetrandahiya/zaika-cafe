"""materials and small shapes in metres, used by the scenes"""
from kit import *
rnd = random.Random(3)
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
        o = bpy.data.objects.new('l', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mats[p['role']]); o.rotation_euler = rot; o.location = (at[0], at[1], at[2] + (depth / 2 + bev if not any(rot) else 0)); obs.append(o)
    return obs

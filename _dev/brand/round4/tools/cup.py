"""python cup.py <wrap.png> <out.png> <lid colour> <ground colour> [scale] [samples]: a takeaway cup wearing a wrap picture"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
wrap, out, lid, ground = sys.argv[1:5]; SC = float(sys.argv[5]) if len(sys.argv) > 5 else 1; SMP = int(sys.argv[6]) if len(sys.argv) > 6 else 40
reset(int(760 * SC), int(950 * SC), SMP); world('#ffffff', .8)
def lathe(prof, m, n=128, uv=None):
    V = [(r * math.sin(2 * math.pi * i / n), y, r * math.cos(2 * math.pi * i / n)) for r, y in prof for i in range(n)]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; o = mesh(V, F, m)
    if uv:
        u = o.data.uv_layers.new(); k = 0
        for j in range(len(prof) - 1):
            for i in range(n):
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): x = a / n; x = x - 1 if i >= n / 2 else x; u.data[k].uv = (.5 + x * uv, .5 + ((prof[b][1] - prof[0][1]) / (prof[-1][1] - prof[0][1]) - .5) * uv / 2.05); k += 1
    return o
m = mat('#ffffff', rough=.28, coat=.5, coatr=.1); I = bpy.data.images.load(os.path.abspath(wrap)); n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = I; n.extension = 'MIRROR'; m.node_tree.links.new(n.outputs[0], bsdf(m).inputs['Base Color'])
lathe([(1.55, -3.1), (2.12, 2.6)], m, uv=2.55); lathe([(2.12, 2.6), (2.2, 2.62), (2.22, 2.7), (2.16, 2.78), (2.05, 2.78)], mat('#ffffff', rough=.3))
L = mat(lid, rough=.22, coat=.4); lathe([(2.2, 2.62), (2.32, 2.62), (2.34, 2.86), (2.24, 2.96), (2.1, 2.98), (1.98, 3.42), (1.9, 3.5), (1.74, 3.5), (1.68, 3.36), (0, 3.36)], L)
g = mat(ground, rough=.5); mesh([(-60, -3.1, 60), (60, -3.1, 60), (60, -3.1, -60), (-60, -3.1, -60)], [(0, 1, 2, 3)], g, False); g2 = mesh([(-60, -4, -14), (60, -4, -14), (60, 60, -14), (-60, 60, -14)], [(0, 1, 2, 3)], g, False)
area((-7, 8, 7), 5, 900); area((8, 4, 4), 4, 260); camera(7.2, 28, 13, 0, (0, .15, 0)); render(out); print('ok cup')

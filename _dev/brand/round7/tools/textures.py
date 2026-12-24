"""python textures.py : wood, kota stone, clay and kraft paper surfaces, computed (no photos) -> ../art"""
import numpy as np, os; from PIL import Image; from scipy import ndimage as nd
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../art/'); r = np.random.default_rng(4)
def fb(h, w, sy, sx, o=5):
    t = np.zeros((h, w))
    for i in range(o): n = nd.gaussian_filter(r.standard_normal((h, w)), (max(.4, sy / 2 ** i), max(.4, sx / 2 ** i)), mode='wrap'); t += n / n.std() / 1.7 ** i
    return (t - t.min()) / (t.max() - t.min())
def ram(v, st):
    c = np.array([[int(s[1][i:i+2], 16) for i in (1, 3, 5)] for s in st], float); p = [s[0] for s in st]; return np.stack([np.interp(v, p, c[:, i]) for i in range(3)], -1)
def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(A + n + '.webp', quality=84, method=5)
H, W = 1200, 1600; y = np.zeros((H, W, 3)); ph = 200
for i in range(H // ph):  # planks
    warp = nd.gaussian_filter(r.standard_normal((ph, W)), (30, 220)); warp /= warp.std(); yy = np.arange(ph)[:, None] / ph; g = (np.sin((yy * 5 + warp * .55 + r.random() * 9) * 6.28) + 1) / 2; f = fb(ph, W, 1.4, 90, 3); v = .34 + .15 * g + .5 * f + r.normal(0, .035); p = ram(v, ((.25, '#8A5427'), (.5, '#B87D43'), (.8, '#D9A567'))); p[:2] *= .55; p[2:4] *= .85; y[i*ph:(i+1)*ph] = p
save(y, 'wood')
v = fb(900, 900, 50, 50, 7); s = ram(v, ((.1, '#868A80'), (.5, '#969A8E'), (.9, '#A6A89B'))) + r.normal(0, 3.5, (900, 900, 1)); save(s, 'kota')
v = fb(900, 900, 60, 60, 6); s = ram(v, ((.2, '#CFCABF'), (.5, '#DAD6CC'), (.8, '#E5E2DA'))) + r.normal(0, 2.5, (900, 900, 1)); save(s, 'concrete')
v = fb(900, 900, 2, 8, 4); fl = nd.gaussian_filter((r.random((900, 900)) > .9992).astype(float), (.7, 2.2)) * 5; s = ram(v, ((.2, '#C39A6A'), (.5, '#CDA678'), (.8, '#D8B489'))) - fl[..., None] * 40; save(s, 'kraft')

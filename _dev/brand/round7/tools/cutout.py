"""python cutout.py <renders> : trims the food and leaf renders and saves them to ../art"""
import sys, os; from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../art/')
for f in sorted(os.listdir(sys.argv[1])):
    if f.endswith('.png') and f != 'plant.png': i = Image.open(f'{sys.argv[1]}/{f}'); b = i.getchannel('A').point(lambda v: 255 * (v > 20)).getbbox(); i = i.crop(b); i.save(A + f[:-4] + '.webp', quality=88, method=5); print(f, i.size)

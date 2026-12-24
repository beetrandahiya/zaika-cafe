"""python pack.py <renders folder>: renders -> ../img/*.webp"""
import sys, os; from PIL import Image
src = sys.argv[1]; dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../img'); os.makedirs(dst, exist_ok=True)
S = {'hero': (1600, 640), 'dish': (760, 950), 'offer': (760, 950), 'cup': (760, 950), 'icon': (400, 400)}
for f in sorted(os.listdir(src)):
    k = f[:-4].split('-')
    if f.endswith('.png') and '.tmp' not in f and len(k) == 2 and k[1] in S: Image.open(f'{src}/{f}').convert('RGB').resize(S[k[1]], Image.LANCZOS).save(f'{dst}/{f[:-4]}.webp', quality=84, method=5)

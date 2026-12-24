"""python pack.py <renders folder>: renders -> ../img/*.webp"""
import sys, os; from PIL import Image
src = sys.argv[1]; dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../img'); os.makedirs(dst, exist_ok=True)
for f in sorted(os.listdir(src)):
    if f.endswith('.png') and '.tmp' not in f: Image.open(f'{src}/{f}').convert('RGB').save(f'{dst}/{f[:-4]}.webp', quality=86, method=5)

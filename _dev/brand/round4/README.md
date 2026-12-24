# Round 4: ten loud, modern directions

The lettering is real 3D, built from font outlines by our own scripts and rendered in Blender's Cycles (free). No generated images, no stock, no outside artwork.

- `tools/kit.py`: letters to 3D shapes. `tools/scenes.py`: the ten styles. `tools/cup.py`: takeaway cup. `tools/jobs.txt`: which words get rendered.
- Set up once: Python 3.13 with `pip install bpy scikit-image scipy pillow`, and a folder with the TTF fonts from Google Fonts named as in `scenes.py` (`bagel`, `chango`, `coiny`, `caprasimo`, `dela`, `Kavoon-Regular`, `TitanOne-Regular`, `LilitaOne-Regular`; Arcade draws its own letters).
- `FONTS=<fonts> PY=<python> tools/render-all.sh out`, then `tools/cups.sh out`, `python tools/pack.py out`, `node build.mjs`. About 40 minutes on 4 cores, two renders at a time (four at once runs out of 16 GB).

Page fonts: Google Fonts, SIL Open Font License.

# Round 5: ten professional cafes

- `brands.json`: colours, fonts and shop settings. `tools/logos.py`: draws the logos as outlines (`logos.json`). `art.mjs`: posters, menus, cup and bag artwork. `build.mjs`: the page.
- `tools/shop.py` and `tools/table.py`: 3D shopfront and tabletop (Blender as a Python module, `pip install bpy pillow scipy scikit-image fonttools skia-pathops`). No generated images.
- Order: `FONTS=<ttf folder> python tools/logos.py`, `node tools/art.cjs <tex>`, `PY=<python> TEX=<tex> tools/run.sh table 1 48 <out> <brands>`, the same with `shop 1 44`, `python tools/pack.py <out>`, `node build.mjs`.
- Fonts: Google Fonts, SIL Open Font License.

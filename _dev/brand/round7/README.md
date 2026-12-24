# Round 7: five complete cafes

The ask: like a real fast food chain, a thought-out cafe or a nature cafe; a bit corporate, 2016 feel, no paintings. Each brand has one picture idea used on everything.

1 The Z burger, 2 Leaf and timber (after Back to Source, Chandigarh), 3 The full bowl, 4 The palm house, 5 Block by block.

- `brands.json` colours, `logos.json` outlines (from `tools/logos.py`), `art.mjs` logos, patterns, posters, menus, packaging
- `tools/food.py` food and leaves, then `tools/cutout.py`; `tools/textures.py` wood, stone, concrete, kraft paper
- `tools/art.cjs <out>` saves the artwork as textures; `tools/room.py` (inside and street), `tools/kitset.py` (tray); all finals: `tools/render.sh`, then `tools/pack.py <renders>`
- `node build.mjs` writes `index.html`

Food and rooms are 3D stand-ins until the real photos arrive.

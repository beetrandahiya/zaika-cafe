# Round 6: ten designs where the picture does the work

Why: "it's only text over plain color" (feedback on round 5). Like round 2, real artwork carries each brand, but nothing here is Indian.

| Design | Artwork | Source and licence |
|---|---|---|
| 1 cats | Steinlen, À la Bodinière (1894) and Summer: Cat on a Balustrade (1909) | Art Institute of Chicago 16858, 51724, public domain |
| 2 ape | WPA poster, Who's who in the zoo (1930s) | Library of Congress 98514973, no known restrictions |
| 3 panda | WPA poster by Charles Raymond Long, Brookfield Zoo (1930s) | Library of Congress 98513301, no known restrictions |
| 4 market | WPA poster, Fruit store (1930s) | Library of Congress 96525164, no known restrictions |
| 5 thief | William Morris, Strawberry Thief | Cleveland Museum of Art 1937.696, CC0 |
| 6 jungle | Henri Rousseau, Fight Between a Tiger and a Buffalo (1908), the leaves only | Cleveland Museum of Art 1949.186, CC0 |
| 7 mount | Hokusai, South Wind, Clear Sky (early 1830s) | Cleveland Museum of Art 1930.189, CC0 |
| 8 feast | Severin Roesen, An Abundance of Fruit (about 1860) | Art Institute of Chicago 182381, public domain |
| 9 quilt | Louisa Joiner, Crazy Quilt (about 1887-1900) | Cleveland Museum of Art 2000.63, CC0 |
| 10 flower | The Circuit Rider's Quilt (about 1868) | Art Institute of Chicago 76021, public domain |

Cut out and recoloured by `tools/cut.py`; the original lettering was removed from the posters, nothing was redrawn or generated.

- `brands.json`: colours, fonts, where each word and picture sits in the logo and on the sign (units: 1/100 of the width)
- `art.mjs`: logos, posters, menus, cup, bag, shop surfaces; `tools/art.cjs <out>` saves them as textures
- `tools/shop.py`, `tools/table.py`: the 3D scenes (Blender's Python module), run with `tools/run.sh`, then `tools/pack.py <renders>`
- `node build.mjs` writes `index.html`

// Round 3: six modern, warm directions. node _dev/brand/round3/build.mjs -> index.html (view through a local server)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const R = path.dirname(fileURLToPath(import.meta.url));
const MENU = JSON.parse(fs.readFileSync(R + '/../../data/menu.json', 'utf8')).sections;
const price = (n) => { for (const s of MENU) for (const i of s.items) if (i.name === n) return i.price; throw Error('not on the menu: ' + n); };
let uid = 0; const N = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('');
const esc = (s) => String(s).replace(/&/g, '&amp;'), f1 = (n) => +n.toFixed(1);
const t = (x, y, s, f, fill, str, o = {}) => `<text x="${f1(x)}" y="${f1(y)}" font-size="${s}" font-family="${f}" fill="${fill}" text-anchor="${o.a ?? 'middle'}"${o.w ? ` font-weight="${o.w}"` : ''}${o.ls ? ` letter-spacing="${o.ls}"` : ''}${o.tr ? ` transform="${o.tr}"` : ''}>${esc(str)}</text>`;
const r = (x, y, w, h, f, o = '') => `<rect x="${f1(x)}" y="${f1(y)}" width="${f1(w)}" height="${f1(h)}" fill="${f}" ${o}/>`;
const c = (x, y, q, f, o = '') => `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(q)}" fill="${f}" ${o}/>`;
const p = (d, f, o = '') => `<path d="${d}" fill="${f}" ${o}/>`;
const g = (x, y, s, body, rot = 0) => `<g transform="translate(${f1(x)} ${f1(y)}) rotate(${rot}) scale(${s})">${body}</g>`;
const svg = (w, h, body, label) => `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(label)}">${body}</svg>`;
const clip = (shape, body) => { const id = 'k' + ++uid; return `<clipPath id="${id}">${shape}</clipPath><g clip-path="url(#${id})">${body}</g>`; };
const HI = 'ज़ायका कैफ़े', K = 'anek', ADDR = 'SD Market Complex, Kalka', L = { a: 'start' }, E = { a: 'end' };
const rs = (x, y, s, f, fill, n, o = {}) => t(x, y, s, K, fill, '₹' + price(n), { w: 800, ...o });
const photo = (x, y, q, bg, ink) => c(x, y, q, bg) + t(x, y - 2, 17, K, ink, 'Your dish', { w: 700 }) + t(x, y + 18, 17, K, ink, 'photo here', { w: 700 });
const rows = (list, y, ink, pr, line) => list.map((n, i) => t(28, y + i * 30, 19, K, ink, n, { ...L, w: 600 }) + t(372, y + i * 30, 19, K, pr, price(n), { ...E, w: 800 }) + r(28, y + i * 30 + 9, 344, 1, line)).join('');
const DOSA = ['Plain Dosa', 'Masala Dosa', 'Mysore Masala Dosa', 'Ghee Roast Dosa'], STREET = ['Mumbai Vada Pav', 'Aloo Patty Burger', 'Hakka Noodles', 'Special Chai'];
const card = (y, f, w, head, ink, pr, line) => t(28, y, 34, f, head, 'Dosa', { ...L, w }) + rows(DOSA, y + 32, ink, pr, line) + t(28, y + 184, 34, f, head, 'Street food', { ...L, w }) + rows(STREET, y + 216, ink, pr, line);
const bag = (wall, paper, handle, body) => r(0, 0, 400, 500, wall) + p('M150 130V92Q150 62 180 62H220Q250 62 250 92V130', 'none', `stroke="${handle}" stroke-width="9"`) + r(0, 440, 400, 60, '#000', 'opacity=".07"') + `<g transform="translate(80 128)">${clip(r(0, 0, 240, 330, '#000'), r(0, 0, 240, 330, paper) + body)}${r(0, 0, 240, 14, '#000', 'opacity=".1"')}</g>`;

/* 1 Tablecloth */
const T = { r: '#E03A26', m: '#F18C78', c: '#FFF3DE', y: '#FFCB4D', k: '#4A130D' }, C1 = 'caprasimo';
const ging = (x, y, w, h, s) => { let a = '', b = ''; for (let i = 0; i * s < w; i++) for (let j = 0; j * s < h; j++) { const d = `M${f1(x + i * s)} ${f1(y + j * s)}h${s}v${s}h-${s}z`; if (i % 2 === 0 && j % 2 === 0) a += d; else if (i % 2 === 0 || j % 2 === 0) b += d; } return clip(r(x, y, w, h, '#000'), r(x, y, w, h, T.c) + p(b, T.m) + p(a, T.r)); };
const o1 = { name: 'Tablecloth', hero: ging(0, 0, 1200, 480, 48) + g(600, 240, 1, r(-370, -150, 740, 300, T.y) + t(0, 46, 222, C1, T.r, 'Zaika') + t(0, 118, 44, K, T.k, HI, { w: 700 }), -4),
  a: ging(0, 0, 400, 500, 40) + c(200, 196, 160, T.c) + c(200, 196, 146, 'none', `stroke="${T.r}" stroke-width="3"`) + photo(200, 196, 122, '#F6DDB8', T.k) + g(200, 408, 1, r(-170, -56, 340, 112, T.y) + t(-150, -8, 40, C1, T.r, 'Ghee roast', L) + t(-150, 32, 17, K, T.k, 'Zaika Cafe, Kalka', { ...L, w: 700 }) + rs(152, 40, 44, K, T.k, 'Ghee Roast Dosa', E), -4),
  b: r(0, 0, 400, 500, T.r) + t(30, 104, 62, C1, T.c, 'Come', L) + t(30, 166, 62, C1, T.c, 'hungry.', L) + t(30, 228, 62, C1, T.y, 'Bring', L) + t(30, 290, 62, C1, T.y, 'Dadi.', L) + ging(0, 340, 400, 160, 40) + g(200, 420, 1, r(-130, -38, 260, 76, T.y) + t(0, 14, 46, C1, T.r, 'Zaika'), -4),
  m: r(0, 0, 400, 500, T.c) + ging(0, 0, 400, 72, 24) + ging(0, 476, 400, 24, 24) + card(120, C1, 0, T.r, T.k, T.r, '#F1CBB0'),
  d: bag('#FFCB4D', T.c, T.k, ging(0, 0, 240, 330, 30) + g(120, 165, 1, r(-104, -48, 208, 96, T.y) + t(0, 12, 58, C1, T.r, 'Zaika') + t(0, 37, 17, K, T.k, HI, { w: 700 }), -4)),
  s: ging(0, 0, 200, 200, 25) + g(100, 100, 1, r(-68, -68, 136, 136, T.y) + t(0, 48, 138, C1, T.r, 'Z'), -4),
  idea: 'The red check cloth says “sit down and eat” before anyone reads a word. The name sits on it like a folded yellow napkin.', poster: 'Cloth, plate, napkin. Change the photo, the dish and the price, and it’s done.', risk: 'Check cloth can feel Italian, so the Hindi and the food have to say Kalka.',
  refs: [['Praline: check pattern with a big retro name', 'https://packagingoftheworld.com/2026/12/praline-bakery-branding-packaging-design.html'], ['Baek: checks on wrapping paper', 'https://packagingoftheworld.com/2026/12/baek-bakery-branding-packaging-design.html']] };

/* 2 Mouthful */
const M = { g: '#0E5A3C', o: '#FF6B2C', c: '#FFF0D4', p: '#FFB9C6' }, C2 = 'bagel';
const o2 = { name: 'Mouthful', hero: r(0, 0, 1200, 480, M.g) + t(596, 428, 500, C2, M.o, 'Zaika', { ls: -13 }) + t(404, 96, 50, K, M.c, 'ज़ायका', { w: 700 }) + t(404, 146, 50, K, M.c, 'कैफ़े', { w: 700 }),
  a: r(0, 0, 400, 500, M.o) + t(200, 220, 262, C2, M.g, 'Do', { ls: -6 }) + t(200, 408, 262, C2, M.g, 'sa', { ls: -6 }) + r(0, 430, 400, 70, M.c) + t(24, 473, 22, K, M.g, 'Paper masala, Zaika Cafe', { ...L, w: 700 }) + rs(376, 478, 36, K, M.g, 'Paper Masala Dosa', E),
  b: r(0, 0, 400, 500, M.p) + t(200, 180, 180, C2, M.g, 'Aao', { ls: -4 }) + t(200, 330, 180, C2, M.o, 'na!', { ls: -4 }) + t(200, 402, 25, K, M.g, 'Fresh dosa. Hot chai. Free gossip.', { w: 700 }) + t(200, 460, 36, C2, M.g, 'Zaika'),
  m: r(0, 0, 400, 500, M.c) + clip(r(0, 0, 400, 84, '#000'), r(0, 0, 400, 84, M.g) + t(200, 92, 136, C2, M.o, 'Zaika', { ls: -3 })) + card(132, C2, 0, M.g, M.g, '#C8430F', '#E6D3AE'),
  d: bag(M.p, M.g, M.o, `<g transform="rotate(-90 120 165)">${t(120, 212, 146, C2, M.o, 'Zaika', { ls: -4 })}</g>`),
  s: r(0, 0, 200, 200, M.g) + t(100, 178, 232, C2, M.o, 'Z'),
  idea: 'Fat, soft letters so big they almost don’t fit, like a first bite. The name is the picture, so it reads from across the road.', poster: 'One short word, as big as it goes, in two colours. It works without any photo.', risk: 'Long dish names need splitting, and chunky type is popular right now.',
  refs: [['Breako: green, orange and huge letters', 'https://packagingoftheworld.com/2026/07/breako.html'], ['Lindz Bakers: chunky name on one strong colour', 'https://packagingoftheworld.com/2026/05/lindz-bakers.html']] };

/* 3 Awning */
const W = { p: '#EE4B75', c: '#FFF1DC', w: '#5B0F2D', y: '#FFB52E' }, C3 = 'dela';
const awn = (x, y, w, h, n, cols, word, fs, inks) => { const s = w / n, q = s * .28; return N(n, (i) => p(`M${f1(x + i * s)} ${y}h${f1(s)}v${f1(h)}a${f1(s / 2)} ${f1(q)} 0 0 1 -${f1(s)} 0z`, cols[i % cols.length]) + (word ? t(x + (i + .5) * s, y + h * .5 + fs * .42, fs, C3, inks[i % inks.length], word[i]) : '')); };
const AW = [W.p, W.c], AI = [W.c, W.p];
const o3 = { name: 'Awning', hero: r(0, 0, 1200, 480, W.w) + awn(0, 0, 1200, 316, 5, AW, 'ZAIKA', 236, AI) + t(240, 440, 48, K, W.y, 'ज़ायका', { w: 700 }) + t(600, 440, 40, K, W.c, 'North meets South', { w: 700 }) + t(960, 440, 48, K, W.y, 'कैफ़े', { w: 700 }),
  a: r(0, 0, 400, 500, W.w) + awn(0, 0, 400, 100, 5, AW, 'ZAIKA', 74, AI) + photo(200, 262, 112, W.y, W.w) + t(24, 428, 34, C3, W.c, 'Jumbo', L) + t(24, 466, 34, C3, W.c, 'burger', L) + rs(376, 466, 64, K, W.y, 'Jumbo Burger', E),
  b: r(0, 0, 400, 500, W.y) + awn(0, 0, 400, 100, 5, AW, 'ZAIKA', 74, AI) + t(200, 236, 54, C3, W.w, 'Shutter’s') + t(200, 306, 72, C3, W.p, 'up!') + t(200, 366, 25, K, W.w, 'Open every day, 10 am to 10 pm', { w: 700 }) + r(0, 420, 400, 80, W.w) + t(200, 468, 21, K, W.c, 'Zaika Cafe, ' + ADDR, { w: 600 }),
  m: r(0, 0, 400, 500, W.c) + r(0, 0, 400, 60, W.w) + awn(0, 0, 400, 50, 10, [W.p, W.y]) + card(118, C3, 0, '#CF2A57', W.w, '#CF2A57', '#EBCFC0'),
  d: bag(W.y, W.c, W.w, N(4, (i) => r(24 + i * 48, 0, 24, 330, W.p)) + r(28, 104, 184, 122, W.w) + t(120, 168, 40, C3, W.c, 'ZAIKA') + t(120, 204, 24, K, W.y, HI, { w: 700 })),
  s: r(0, 0, 200, 200, W.w) + awn(20, 0, 160, 150, 1, [W.p], 'Z', 140, [W.c]),
  idea: 'The stripes over a shop door, with one letter on each. It can be a real awning above your counter, and the same strip tops every poster.', poster: 'Awning on top, one dish below. Swap the colour under it for every new offer.', risk: 'Works best if the actual shopfront gets the stripes.',
  refs: [['Cinnella: shop stripes on bags and boards', 'https://packagingoftheworld.com/2026/12/cinnella-bakery-branding-packaging-design.html'], ['Lindz Bakers: awning as part of the brand', 'https://packagingoftheworld.com/2026/05/lindz-bakers.html']] };

/* 4 Two plates: the two a's are two plates */
const P = { t: '#C24A24', y: '#F4AE3D', c: '#FBE9CC', b: '#3A1A10', g: '#7C8F3A', l: '#C5CF74' }, C4 = 'gabarito';
const plate = (x, y, q, ring, A, B, dot) => c(x, y, q, ring) + c(x, y, q * .6, A) + c(x, y, q * .42, B);
const aa = (x, col, A, B) => plate(x + 100, -100, 100, col, A, B) + r(x + 156, -200, 44, 200, col);
const word4 = (col, bg, A1, A2) => p('M0 -300H215V-240L85 -56H215V0H0V-60L130 -244H0Z', col) + aa(237, col, bg, A1, bg) + r(465, -200, 44, 200, col) + c(487, -256, 30, A1) + p('M537 -300H581V-118L664 -200H722L626 -106L730 0H672L581 -92V0H537Z', col) + aa(738, col, bg, A2, bg);
const o4 = { name: 'Two plates', hero: r(0, 0, 1200, 480, P.t) + g(131, 352, 1, word4(P.c, P.t, P.y, P.l)) + t(600, 430, 42, K, P.y, HI, { w: 700 }),
  a: r(0, 0, 400, 500, P.y) + c(180, 210, 190, P.t) + r(316, 20, 54, 380, P.t) + c(180, 210, 134, P.c) + photo(180, 210, 118, '#EBCB98', P.b) + t(24, 446, 30, C4, P.b, 'Mix veg uttapam', { ...L, w: 800 }) + t(24, 474, 17, K, P.b, 'Zaika Cafe, Kalka', { ...L, w: 600 }) + rs(376, 472, 48, K, P.t, 'Mix Veg Uttapam', E),
  b: r(0, 0, 400, 500, P.b) + clip(r(0, 0, 400, 500, '#000'), plate(96, 122, 158, P.t, P.c, P.y) + plate(322, 214, 104, P.g, P.c, P.l)) + t(24, 356, 41, C4, P.c, 'North on one plate.', { ...L, w: 800 }) + t(24, 402, 41, C4, P.y, 'South on the other.', { ...L, w: 800 }) + g(24, 474, .11, word4(P.c, P.b, P.y, P.l)) + t(376, 474, 17, K, P.c, ADDR, { ...E, w: 600 }),
  m: r(0, 0, 400, 500, P.c) + r(0, 0, 400, 78, P.t) + g(28, 60, .15, word4(P.c, P.t, P.y, P.l)) + t(372, 54, 26, K, P.y, HI, { ...E, w: 700 }) + card(128, C4, 800, P.t, P.b, P.t, '#E5CBA0'),
  d: bag('#7C8F3A', P.c, P.b, plate(120, 118, 96, P.t, P.c, P.y) + g(41, 292, .168, word4(P.t, P.c, P.y, P.g))),
  s: r(0, 0, 200, 200, P.t) + c(100, 100, 82, P.c) + g(100, 150, .33, p('M-108 -300H107V-240L-23 -56H107V0H-108V-60L22 -244H-108Z', P.t)),
  idea: 'Zaika has two a’s, so they become two round plates: one for the north, one for the south. That’s the “North meets South” line on your menu, inside the name.', poster: 'The “a” grows until it holds the dish. Any round photo of a plate fits.', risk: 'Quieter than the others, so it leans on good food photos.',
  refs: [['Tender Greens by Pentagram: a letter that is a plate', 'https://www.pentagram.com/work/tender-greens'], ['Bengaluru Cafe: earthy circles', 'https://nowmedia.in/work/bengaluru-cafe']] };

/* 5 Ten to ten: haldi, orange, mirchi, imli */
const D = { h: '#FFC933', o: '#FF8126', m: '#D7301F', i: '#45132B', c: '#FFF2DB' }, C5 = 'bric', BA = [D.h, D.o, D.m, D.i], IN = [D.i, D.i, D.h, D.h];
const bands = (w, h, body) => N(4, (i) => r(0, i * h / 4, w, h - i * h / 4, BA[i])) + N(4, (i) => clip(r(0, i * h / 4, w, h / 4 + .5, '#000'), r(0, i * h / 4, w, h / 4 + .5, BA[i]) + body(IN[i])));
const o5 = { name: 'Ten to ten', hero: bands(1200, 480, (k) => t(690, 392, 420, C5, k, 'Zaika', { w: 800, ls: -16 })) + [['10 am', 'chai'], ['1 pm', 'dosa'], ['5 pm', 'vada pav'], ['9 pm', 'pizza']].map(([a, b], i) => t(36, i * 120 + 56, 30, C5, IN[i], a, { ...L, w: 800 }) + t(36, i * 120 + 90, 28, K, IN[i], b, { ...L, w: 600 })).join(''),
  a: r(0, 0, 400, 500, D.m) + t(24, 128, 128, C5, D.h, '5 pm', { ...L, w: 800, ls: -6 }) + t(24, 190, 46, C5, D.c, 'is vada pav', { ...L, w: 800 }) + t(24, 238, 46, C5, D.c, 'time.', { ...L, w: 800 }) + rs(24, 384, 130, K, D.h, 'Mumbai Vada Pav', { ...L, ls: -4 }) + N(4, (i) => r(i * 100, 430, 100, 70, BA[i])) + t(350, 474, 28, C5, D.h, 'Zaika', { w: 800 }),
  b: bands(400, 500, (k) => t(200, 226, 250, C5, k, '10', { w: 800, ls: -10 }) + t(200, 456, 250, C5, k, '10', { w: 800, ls: -10 })) + t(344, 226, 46, K, D.i, 'से', { w: 800 }),
  m: r(0, 0, 400, 500, D.c) + N(4, (i) => r(0, i * 18, 400, 18, BA[i])) + card(122, C5, 800, D.m, D.i, D.m, '#EED6B4'),
  d: bag('#FFF2DB', D.h, D.i, `${bands(240, 330, (k) => t(120, 198, 92, C5, k, 'Zaika', { w: 800, ls: -4 }))}`),
  s: bands(200, 200, (k) => t(100, 172, 208, C5, k, 'Z', { w: 800 })),
  idea: 'You’re open 10 to 10, so the day is the brand. Four kitchen colours run from morning to night: haldi, orange, red chilli and imli.', poster: 'Pick the time, and the colour is chosen for you. Morning offers are yellow, dinner is dark.', risk: 'The colours matter more than any symbol, so they must stay exact in print.',
  refs: [['The Breakfast Club: colours named after its food', 'https://www.designweek.co.uk/issues/22-28-june-2020/breakfast-club-rebrand/'], ['Nothing Before Coffee, Jaipur: a named colour set', 'https://bwretailworld.com/fmcg/nothing-before-coffee-revamps-jaipur-flagship-for-gen-z']] };

/* 6 Long table: the foot of the Z runs on and everyone sits at it */
const B = { b: '#2139C4', c: '#FFF2DA', r: '#FF5A36', y: '#FFC93D' }, C6 = 'gabarito';
const zt = (x, y, h, len, col) => { const k = h * .2, w = h * .74; return p(`M${f1(x)} ${f1(y - h)}h${f1(w)}v${f1(k * 1.06)}L${f1(x + w * .42)} ${f1(y - k)}H${f1(x + len)}v${f1(k)}H${f1(x)}v${f1(-k * 1.06)}L${f1(x + w * .58)} ${f1(y - h + k)}H${f1(x)}Z`, col); };
const table = (x, y, h, len, col, leg = 0) => zt(x, y, h, len, col) + t(x + h * .8, y - h * .2 - h * .015, f1(h * .98), C6, col, 'aika', { ...L, w: 900, ls: f1(-h * .015) }) + (leg ? r(x + len - h * .32, y, h * .17, leg, col) + r(x + h * .15, y, h * .17, leg, col) : '');
const o6 = { name: 'Long table', hero: r(0, 0, 1200, 480, B.c) + table(90, 340, 270, 1020, B.b, 140) + t(600, 416, 48, K, B.r, HI, { w: 700 }) + t(1096, 276, 46, C6, B.r, 'aap?', { ...E, w: 800 }),
  a: r(0, 0, 400, 500, B.b) + t(24, 84, 54, C6, B.c, 'Garlic bread.', { ...L, w: 900 }) + t(24, 138, 54, C6, B.y, 'Pass it on.', { ...L, w: 900 }) + photo(200, 268, 100, B.y, B.b) + r(0, 370, 400, 26, B.c) + rs(376, 462, 58, K, B.y, 'Stuffed Garlic Bread', E) + table(24, 462, 48, 150, B.c),
  b: r(0, 0, 400, 500, B.r) + [['Dadi', 24, 'start', 46], ['Bunty', 150, 'start', 34], ['Papa', 252, 'start', 52]].map(([n, x, a, s]) => t(x, 206, s, C6, B.c, n, { a, w: 900 })).join('') + r(0, 218, 400, 34, B.y) + [['Simran', 24, 36], ['Chachu', 166, 46]].map(([n, x, s]) => t(x, 256 + s * .82, s, C6, B.c, n, { ...L, w: 900 })).join('') + t(24, 92, 38, C6, B.y, 'Room for all of you.', { ...L, w: 900 }) + t(24, 360, 24, K, B.c, 'Birthdays, kitty parties, whole families.', { ...L, w: 600 }).replace('font-size="24"', 'font-size="20"') + t(24, 392, 26, K, B.y, 'Book: 00000 00000', { ...L, w: 800 }) + table(24, 470, 48, 352, B.c),
  m: r(0, 0, 400, 500, B.c) + table(28, 76, 56, 372, B.b) + card(126, C6, 900, B.b, '#17226B', B.r, '#E3D5B8'),
  d: bag(B.r, B.b, B.c, table(22, 196, 76, 230, B.c) + t(22, 232, 24, K, B.y, HI, { ...L, w: 700 })),
  s: r(0, 0, 200, 200, B.b) + zt(38, 152, 108, 162, B.c),
  idea: 'The foot of the Z runs on and becomes a table, and the other letters sit at it. There’s always one more seat.', poster: 'The table line runs across every poster. Put a dish on it, or the names of the people coming.', risk: 'Blue with cream is popular for cafes now, so the table idea has to carry it.',
  refs: [['Byron: letters seated around a table', 'https://www.itsnicethat.com/news/byron-logo-rebrand-graphic-design-080819'], ['The Dough Duke: blue and warm cream', 'https://packagingoftheworld.com/2026/10/the-dough-duke-the-modern-neighbourhood-bakery-branding.html']] };

const O = [o1, o2, o3, o4, o5, o6];
const vf = { gabarito: '400 900', bric: '200 800', anek: '100 800' };
const fonts = fs.readdirSync(R + '/fonts').filter((f) => f.endsWith('.woff2')).map((f) => `@font-face{font-family:${f.slice(0, -6)};src:url(fonts/${f});font-weight:${vf[f.slice(0, -6)] ?? '400'};font-display:swap}`).join('');
const css = fonts + `:root{color-scheme:light}*{box-sizing:border-box;min-width:0}html{scroll-behavior:smooth;scroll-padding-top:8px}body{margin:0;background:#fff;color:#1b1b1b;font:500 17px/1.5 anek,system-ui,sans-serif;overflow-x:clip}svg{display:block;width:100%;height:auto;font-synthesis:none}h1,h2,p,figure,ul{margin:0;padding:0}
header,.txt,.set{max-width:1240px;margin-inline:auto;padding-inline:16px}header{padding-block:26px 20px}h1{font-size:clamp(32px,5vw,50px);line-height:1.05;font-weight:800}header p{max-width:68ch;margin-top:8px}
nav{display:grid;grid-template-columns:repeat(3,1fr)}nav a{color:inherit;text-decoration:none;font-weight:700;line-height:1.2}nav span{display:block;padding:8px 12px 14px}a:focus-visible{outline:3px solid #1b1b1b;outline-offset:2px}
section{margin-top:64px;overflow-x:clip}i{font-style:normal}.txt{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,5fr) minmax(0,5fr);gap:28px;padding-block:22px}h2{font-size:clamp(28px,3vw,40px);line-height:1.05;font-weight:800}.txt a{color:inherit;text-underline-offset:3px}.txt ul{list-style:none;font-size:15px;margin-top:8px}.txt p+p{margin-top:8px}
.set{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.set svg{box-shadow:0 0 0 1px #0001}figcaption{font-size:14px;color:#555;margin-top:6px}.dp{display:flex;gap:14px;align-items:center;grid-column:1/-1}.dp i{display:block;flex:none;overflow:hidden}.dp i:nth-child(1){width:88px}.dp i:nth-child(2){width:52px;border-radius:50%}.dp i:nth-child(3){width:26px}
@media(max-width:820px){nav{grid-template-columns:1fr 1fr}.txt{grid-template-columns:minmax(0,1fr);gap:12px}.set{grid-template-columns:1fr 1fr;gap:12px}section{margin-top:44px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}`;
const fig = (o, k, cap) => `<figure>${svg(400, 500, o[k], `${cap}, ${o.name}`)}<figcaption>${cap}</figcaption></figure>`;
fs.writeFileSync(R + '/index.html', `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Zaika Cafe six modern designs</title>
<meta name="claude:search" content="Six modern, warm brand directions for Zaika Cafe, an all-vegetarian cafe in Kalka. Each shows a signboard, two posters, a menu card, a takeaway bag and a badge at small sizes, with the real cafe brands it learns from. Also called logo options, round three.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>${css}</style></head><body>
<header><h1>Zaika Cafe: six modern designs</h1><p>Dishes and prices are from your menu. Phone numbers are placeholders, and the plain circles are where your own food photos go.</p></header>
<nav aria-label="All six">${O.map((o, i) => `<a href="#design-${i + 1}">${svg(1200, 480, o.hero, o.name)}<span>${i + 1}. ${o.name}</span></a>`).join('')}</nav>
${O.map((o, i) => `<section id="design-${i + 1}">${svg(1200, 480, o.hero, `Zaika Cafe signboard, ${o.name}`)}
<div class="txt"><h2>${i + 1}. ${o.name}</h2><div><p>${o.idea}</p></div><div><p>${o.poster}</p><p>${o.risk}</p><ul>${o.refs.map((q) => `<li><a href="${q[1]}">${q[0]}</a></li>`).join('')}</ul></div></div>
<div class="set">${fig(o, 'a', 'Dish poster')}${fig(o, 'b', 'Greeting or offer')}${fig(o, 'm', 'Menu card')}${fig(o, 'd', 'Takeaway bag')}<div class="dp"><i>${svg(200, 200, o.s, 'Badge')}</i><i>${svg(200, 200, o.s, 'Badge as a profile picture')}</i><i>${svg(200, 200, o.s, 'Badge at tiny size')}</i><figcaption>Icon, profile picture and tiny size</figcaption></div></div></section>`).join('\n')}
</body></html>`);
console.log('built', (fs.statSync(R + '/index.html').size / 1e3).toFixed(0) + ' KB');

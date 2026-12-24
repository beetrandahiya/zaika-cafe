// Brand options page. node _dev/brand/tools/build.mjs  ->  _dev/brand/index.html (open it through any local server)
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const R = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const svg = (n) => fs.readFileSync(`${R}/svg/${n}.svg`, 'utf8').trim();
const O = [
 { n: 1, name: 'The dot', bg: '#F99A1C', a: '#5E2028', b: '#C1121C', on: '#5E2028',
   light: ['#F4F8F4', '#5E2028', '#C1121C'], dark: ['#5E2028', '#F99A1C', '#F4F8F4'],
   idea: 'In Hindi, ज़ायका needs the dot under ज़. Without it the word is misspelt. So the dot becomes the logo: it sits on the i in English, under the ज़ in Hindi, and under the Z in the symbol. On posters it grows into a plate, and the food photo goes inside it.',
   refs: [['Handmade Café by Rare Ideas', 'https://www.creativeboom.com/inspiration/what-the-rebrand-of-an-indian-caf-can-teach-us-about-the-power-of-one-idea/', 'one idea carried through everything'], ['Caprasimo', 'https://fonts.google.com/specimen/Caprasimo', 'the lettering'], ['Baloo 2 by Ek Type', 'https://fonts.google.com/specimen/Baloo+2', 'Hindi and small text']],
   cols: [['Dahlia yellow', 'RAL 1033', '#F99A1C'], ['Wine red', 'RAL 3005', '#5E2028'], ['Traffic red', 'RAL 3020', '#C1121C'], ['Signal white', 'RAL 9003', '#F4F8F4']],
   good: 'The warmest of the four. One simple rule makes posters match: one big dot, one photo in it.', risk: 'Soft, heavy lettering like this is popular with food brands right now. The dot is what makes it yours.' },
 { n: 2, name: 'The enamel plate', bg: '#0F4336', a: '#F7F9EF', b: '#F6B600', on: '#F7F9EF',
   light: ['#F7F9EF', '#0F4336', '#C63927'], dark: ['#0F4336', '#F7F9EF', '#F6B600'],
   idea: 'A family restaurant that looks as if it has been trusted for years. Large, sharp capitals with Hindi and “Cafe” on one small line beneath. The symbol is an oval nameplate, the kind screwed to an old door, and every poster and menu gets the same double border.',
   refs: [['Subko, Mumbai, by Aniruddh Mehta', 'https://thehardcopy.co/branding-case-study-subko/', 'big English name, small scripts beneath'], ['Dishoom King’s Cross by & Smith', 'https://identitydesigned.com/dishoom-kx-godown/', 'oval enamel plate, green walls, plain menus'], ['Rozha One by Indian Type Foundry', 'https://github.com/itfoundry/rozhaone', 'the lettering, both scripts']],
   cols: [['Moss green', 'RAL 6005', '#0F4336'], ['Pure white', 'RAL 9010', '#F7F9EF'], ['Colza yellow', 'RAL 1021', '#F6B600'], ['Vermilion', 'RAL 2002', '#C63927']],
   good: 'Makes the cafe look established, and suits printed menus best.', risk: 'The thin strokes fade when tiny or badly printed. It is closest to Subko, so it would need more of its own character. It could also look expensive for Kalka.' },
 { n: 3, name: 'The painted sign', bg: '#13447C', a: '#F6B600', b: '#AB2524', on: '#F4F8F4',
   light: ['#F4F8F4', '#13447C', '#F6B600'], dark: ['#13447C', '#F6B600', '#AB2524'],
   idea: 'The look of a good hand-painted shop board: fat slanted letters, one solid block shadow, strong enamel colours. The Hindi comes from a typeface based on hand-painted signs on Mumbai’s local railway. Headlines on posters get the same block shadow.',
   refs: [['Yatra One by Catherine Leigh Schmidt', 'https://fontsource.org/fonts/yatra-one/about', 'painted railway signs, Mumbai'], ['Shrikhand', 'https://fonts.google.com/specimen/Shrikhand', 'the English lettering, drawn alongside Gujarati']],
   cols: [['Gentian blue', 'RAL 5010', '#13447C'], ['Colza yellow', 'RAL 1021', '#F6B600'], ['Flame red', 'RAL 3000', '#AB2524'], ['Signal white', 'RAL 9003', '#F4F8F4']],
   good: 'The easiest to notice from the road, and a local sign painter could paint it.', risk: 'More fun than family. Shrikhand is a well-known free font, so other shops may use it too.' },
 { n: 4, name: 'One line', bg: '#F4F8F4', a: '#C1121C', b: '#C1121C', on: '#111111',
   light: ['#F4F8F4', '#C1121C', '#C1121C'], dark: ['#C1121C', '#F4F8F4', '#F4F8F4'],
   idea: 'Kalka station’s own board says कालका KALKA in red, side by side. Here the top bar of the Z runs straight on into the top line of ज़, so two scripts become one letter. The typeface can be squeezed or widened, so short poster headlines can always fill the full width.',
   refs: [['Bombay Brasserie by Design Stack', 'https://designstack.com/?p=2316', 'Hindi and English letters joined as a symbol'], ['Kalka station board', 'https://en.wikipedia.org/wiki/Kalka_railway_station', 'red letters, both scripts'], ['Anek by Ek Type', 'https://design.google/library/anek-multiscript', 'the stretching typeface']],
   cols: [['Traffic red', 'RAL 3020', '#C1121C'], ['Signal white', 'RAL 9003', '#F4F8F4'], ['Melon yellow', 'RAL 1028', '#FF9B00'], ['Black', 'ink', '#111111']],
   good: 'The symbol is the most original of the four, and the posters are the hardest to get wrong.', risk: 'The name on its own is the plainest, and the least warm. People who don’t read Hindi may see only a shape.' },
];
const slot = '<div class="slot"><span>Real photo<br>goes here</span></div>';
const sym = (o) => svg(`${o.n}-symbol`), word = (o) => svg(`${o.n}-word`), lock = (o) => svg(`${o.n}-lockup`);
const v = ([bg, a, b]) => `background:${bg};--a:${a};--b:${b};--c:${bg}`;
const foot = '<p class="pf"><span>Kalka</span><span>WhatsApp 00000 00000</span></p>';
const offer = {
 1: (o) => `<div class="po p1">${slot}<h4>Aloo<br>paratha</h4><b class="pr">₹00</b><i class="lg">${word(o)}</i>${foot}</div>`,
 2: (o) => `<div class="po p2"><div class="in"><i class="lg">${sym(o)}</i>${slot}<h4>Aloo paratha</h4><p class="hi">आलू पराठा</p><b class="pr">₹00</b>${foot}</div></div>`,
 3: (o) => `<div class="po p3"><h4>Aloo<br>paratha</h4>${slot}<b class="pr">₹00</b><i class="lg">${word(o)}</i>${foot}</div>`,
 4: (o) => `<div class="po p4"><h4><span class="fit">ALOO</span><span class="fit">PARATHA</span></h4>${slot}<div class="r"><b class="pr">₹00</b><i class="lg">${sym(o)}</i></div>${foot}</div>`,
};
const fest = {
 1: (o) => `<div class="po p1 f"><h4>Happy<br>Lohri</h4><i class="dot"></i><p class="hi">लोहड़ी मुबारक</p><i class="lg">${word(o)}</i></div>`,
 2: (o) => `<div class="po p2 f"><div class="in"><p class="hi">लोहड़ी मुबारक</p><h4>Happy<br>Lohri</h4><p class="sm">13 January. Come and eat with us.</p><i class="lg">${lock(o)}</i></div></div>`,
 3: (o) => `<div class="po p3 f"><h4>Happy<br>Lohri</h4><p class="hi">लोहड़ी मुबारक</p><i class="lg">${word(o)}</i></div>`,
 4: (o) => `<div class="po p4 f"><h4><span class="fit">HAPPY</span><span class="fit">LOHRI</span><span class="fit">लोहड़ी</span><span class="fit">मुबारक</span></h4><div class="r"><p class="sm">13 January</p><i class="lg">${word(o)}</i></div></div>`,
};
const menu = (o) => `<div class="menu m${o.n}"><i class="lg">${word(o)}</i>${[['Parathas', ['Aloo paratha', 'Paneer paratha', 'Gobhi paratha']], ['Meals', ['Dal makhani', 'Shahi paneer', 'Veg thali']], ['Drinks', ['Masala chai', 'Cold coffee']]].map(([h, l]) => `<h5>${h}</h5>${l.map((x) => `<p><span>${x}</span><b>00</b></p>`).join('')}`).join('')}</div>`;
const sheet = (o) => `<section id="option-${o.n}" class="opt o${o.n}">
<div class="hero" style="${v([o.bg, o.a, o.b])};color:${o.on}"><div class="ht"><h2>${o.n}. ${o.name}</h2><p>${o.idea}</p></div><div class="hl">${lock(o)}</div></div>
<div class="g4"><div class="cell sq" style="${v([o.bg, o.a, o.b])}">${sym(o)}</div><div class="cell" style="${v(o.light)}">${lock(o)}</div><div class="cell" style="${v(o.dark)}">${lock(o)}</div><div class="cell" style="${v(['#fff', '#000', o.n === 3 ? '#9a9a9a' : '#000'])}">${lock(o)}</div></div>
<div class="wrap"><div class="small"><div class="sizes" style="${v(o.light)}">${[88, 48, 28, 16].map((s) => `<i style="height:${s}px">${sym(o)}</i>`).join('')}${[120, 64].map((s) => `<i style="width:${s}px">${word(o)}</i>`).join('')}</div>
<div class="chat"><span class="dp" style="${v(o.n === 4 ? o.dark : [o.bg, o.a, o.b])}">${sym(o)}</span><div><b>Zaika Cafe</b><p>Your order is ready.</p></div></div></div>
<div class="g3"><figure>${offer[o.n](o)}<figcaption>Dish poster</figcaption></figure><figure>${fest[o.n](o)}<figcaption>Festival poster, no photo needed</figcaption></figure><figure>${menu(o)}<figcaption>Menu card</figcaption></figure></div>
<div class="board" style="${v([o.bg, o.a, o.b])};color:${o.on}">${word(o)}<span class="hi">${o.n === 4 ? 'ज़ायका' : 'ज़ायका कैफ़े'}</span></div><p class="cap">Signboard over the door</p>
<div class="info"><div><h3>Colours</h3><ul class="cols">${o.cols.map((c) => `<li><i style="background:${c[2]}"></i><span>${c[0]}<br><small>${c[1]} ${c[2]}</small></span></li>`).join('')}</ul></div>
<div><h3>Follows this real work</h3><ul>${o.refs.map((r) => `<li><a href="${r[1]}">${r[0]}</a>: ${r[2]}</li>`).join('')}</ul></div>
<div><h3>For and against</h3><p>${o.good}</p><p>${o.risk}</p></div></div></div></section>`;
const css = fs.readFileSync(`${R}/tools/page.css`, 'utf8');
fs.writeFileSync(`${R}/index.html`, `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Zaika Cafe logo options</title>
<meta name="claude:search" content="Four logo and brand directions for Zaika Cafe, compared side by side. Each shows the logo on light, dark and one colour, small sizes, posters, a menu card, a signboard and its colours. Also called a brand sheet or logo presentation.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>${css}</style></head><body>
<header><h1>Zaika Cafe: pick a logo</h1><p>Four directions, with English leading and Hindi as the accent. Dishes are examples, prices and phone numbers are blanks, and grey striped areas are waiting for real photos.</p></header>
<nav class="pick">${O.map((o) => `<a href="#option-${o.n}" style="${v([o.bg, o.a, o.b])};color:${o.on}">${word(o)}<span>${o.n}. ${o.name}</span></a>`).join('')}</nav>
${O.map(sheet).join('\n')}
<script>{const fit=()=>{for(const e of document.querySelectorAll('.fit')){const W=e.parentElement.clientWidth;const max=W*(e.closest('.f')?.3:.34);let lo=75,hi=125;e.style.fontSize=max+'px';const w=(x)=>{e.style.fontVariationSettings='"wdth" '+x+',"wght" 800';return e.offsetWidth};
if(w(75)>W){e.style.fontSize=max*W/e.offsetWidth+'px'}else if(w(125)<W){e.style.fontSize=max*W/e.offsetWidth+'px'}else{for(let i=0;i<9;i++){const m=(lo+hi)/2;w(m)>W?hi=m:lo=m}w(lo)}}};document.fonts.ready.then(fit);const ro=new ResizeObserver(fit);document.querySelectorAll('.p4').forEach(e=>ro.observe(e))}</script></body></html>`);
console.log('built');

# Logo options, round 1

Open `index.html` through a local server. Four directions, waiting for the user's pick.

- `tools/marks.py` draws the logos as outlines from the open fonts (needs fonttools, uharfbuzz, skia-pathops, brotli) and writes `svg/` and the `.woff2` files.
- `tools/build.mjs` + `tools/page.css` build `index.html`.
- `fonts/`: all SIL Open Font License, licences alongside.
- Colours are RAL Classic; hex values from Wikipedia's list of RAL colours. Check against a real paint card before painting anything.

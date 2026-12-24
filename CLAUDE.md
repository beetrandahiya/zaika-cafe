# Zaika Cafe, Kalka

## What this is
The user's brother runs **Zaika Cafe** in **Kalka** (Panchkula district, Haryana; the town at the foot of the hills where the Shimla highway and the Kalka–Shimla toy train start). This repo is the cafe's whole visual world:

1. **A brand.** The cafe has **no logo**. Name, mark, wordmark, colours, type, photo style, voice.
2. **A design system** that the brother can use on his own. The user's words: "have a good design language so he can make coherent posters instead of making ugly ai posters". Posters, offers, festival specials, Instagram and WhatsApp posts, printed menus, table cards: everything he makes should come out looking like the same cafe, without a designer.
3. **A website** that shows the menu, lets people order or reserve on WhatsApp or by phone, and shows how to find the cafe and when it's open.
4. **Editing without us.** The brother changes menu items, prices, photos and hours himself, from his phone, without touching code.

Go as far as these deserve: everything is on the table, beyond anything this file names. The list above is the outcome, not a ceiling.

## What exists already
- **The same brother's other site: Dream Heights Infratech** (repo `beetrandahiya/dhinfratech`, live at dhinfratech.in). It is the **mood for how to build**, not something to copy visually (a cafe is not a builder):
  - plain HTML/CSS/JS, no framework; the content lives in JSON (`_dev/data/`) and a dependency-free Node generator (`_dev/tools/build.mjs` + `render.mjs`) writes the pages;
  - real photos only, made into WebP at a few sizes; 1200×630 share images for WhatsApp previews;
  - free commercial fonts (Fontshare / Indian Type Foundry);
  - the design was chosen from **several working options** shown side by side (`_dev/heroes/`), and the user picked;
  - a local admin and an online admin (a free Cloudflare Worker behind Cloudflare Access) that save edits as commits to `main`; a GitHub Action rebuilds the pages as a safety net;
  - everything private sits under `_dev/`, which GitHub Pages never publishes.
  Read that repo before starting. Build this one **from scratch**: take the approach, not the code.
- **From the owner** (arriving in `_dev/inbox/`): the menu with prices, real photos, and the Google Maps / Zomato pages (links in `_dev/inbox/links.md`). Use Google Maps and Zomato for the address, hours, ratings, reviews and what people actually order there.

## How we build (the user's method, from the projects they love)
- **Copy real, invent nothing.** Every design decision is grounded in real, current work by real designers: real restaurant and cafe brands, real Indian food brands, real poster and menu systems, real type foundries, colours from named real systems. Study widely and say which real reference each option follows. Invented "themes" and anything that looks AI-made have been rejected every time: reflexive gradients, glowing blobs, uniform rounded cards everywhere, emoji as icons, hand-drawn SVG clip art, generic stock-icon logos. The personal skill `no-ai-slop` lists the tells.
- **Options, then the user picks.** Show a few genuinely different, fully working directions (brand sheets for the logo: symbol big, lockups on light, dark and one colour, small sizes; real pages with real menu items and photos). The user chooses. Ask the user every taste question; they love being asked.
- **Prove the risky parts small first** (for example: can the poster tool export a print-sharp file on an old Android phone?).
- **Judge on the real device.** Most customers in Kalka will open this on a phone, often on mobile data, often from a WhatsApp link or Google Maps. The brother will edit from a phone.
- **Make it run without us.** Free, simple, nothing to renew or babysit; it keeps working if nobody touches the code for a year.
- **Boring tech, few dependencies.**
- Write decisions, rejected ideas and lessons in this file as you go.

## Hard rules
- **Free only.** No paid services, subscriptions, API keys or paid ordering systems. Ordering and reservations go through WhatsApp and phone calls.
- **No AI-generated images** for the brand, the site or the posters. Real photos of the real cafe and food; placeholders until they arrive, clearly marked.
- Hosting: public repo `beetrandahiya/zaika-cafe`, GitHub Pages from `main` (free). A domain may come later.
- Don't edit the dhinfratech repo.

## Open questions for the user (ask, don't guess)
- Languages on the site and posters: English, Hindi, both?
- The brother's own taste and the feel he wants for the cafe.
- Domain name, if he wants one.
- Anything the inbox doesn't answer.

## Decisions and log
- **2026-12-24, answers from the user:** English leads in the logo, Hindi (ज़ायका) is a small accent. Feel: warm and family. The food is broad: fast food, North Indian meals, chai/coffee/shakes, parathas and snacks; the menu is coming. Nothing at the cafe has to stay, so sign, colours and menu are all free to change.
- **Inbox was empty on 2026-12-24.** Web search found no listing for a Zaika Cafe in Kalka. Zaika listings in Panchkula (Sectors 5, 9, 16), Panipat, Ranchi and Harda are **not known to be this cafe**: never take facts from them.
- **Logo round 1** is in `_dev/brand/` (4 options: the dot, the enamel plate, the painted sign, one line). Waiting for the user's pick. Recommended: 1, the dot.
- Kalka station's board reads कालका KALKA in red (photo on Wikipedia, 2023).
- **2026-12-24, feedback on round 1:** "good", but wanted more **non-minimal**, more **welcoming**, about 10 truly non-generic, special designs grounded in Dribbble/Behance and similar. Go rich, not restrained.
- **Logo round 2** is in `_dev/brand/round2/` (10 options: phulkari, kolam, Ramkali the elephant, parrot matchbox, truck art, marigold garden, lotus canopy, railway ticket, stickers, tiles). Richness comes from real CC0 museum art and real Indian pattern traditions, never from generated images. Waiting for the user's pick. Recommended: 3, Ramkali.
- **Behance and Dribbble block automated page loads** (403 / challenge): only search descriptions are readable. For images use thehardcopy.co, fontsinuse.com, packagingoftheworld.com, homegrown.co.in, itsnicethat.com. Check that `worldbranddesign.com/?p=` links match the project before citing them.
- **Facts from the user (2026-12-24):** opened about a week earlier; no founding story, so one can be built (the printed menu already says "North meets South"). Delivery is through Zomato only, not direct. Takes table bookings and parties. Posters needed: offers, festivals, daily specials, mainly for Instagram, Facebook and WhatsApp; he now asks ChatGPT for posters and that must be replaced by a simple system. The brother is a printing engineer and handles printing. English with Hindi, probably; not final. Start on the free GitHub address; a domain comes next.
- **From Google Maps (2026-12-24):** Shop no. 34, SD Market Complex, Housing Board Colony, Kalka, Haryana 133302. Rated 4.9. Opens 10 AM; closing time not visible. No phone or website listed. Maps shows the Hindi name wrongly as "जैक कैफे"; the owner should correct it to ज़ायका कैफ़े.
- **Menu** is in `_dev/data/menu.json` (25 sections, 140 items, all vegetarian by name), typed from the photos in `_dev/inbox/menu/`. Page numbers 3 and 5 are visible, so check whether a page is missing.
- **2026-12-24, feedback on round 2:** "designs are really good"; no pick yet. Asked for 6 more: **modern and warm**, based on cafes that sell.
- **Logo round 3** is in `_dev/brand/round3/` (tablecloth, mouthful, awning, two plates, ten to ten, long table), each with a takeaway bag. 20 options exist across the three rounds. Waiting for the user's pick. Recommended from round 3: 3, the awning.
- **Facts from the user (2026-12-24):** open 10 am to 10 pm. Assume 100% vegetarian for now. Phone, WhatsApp and seating numbers come later: use clear placeholders. The missing menu page comes later. The brother has both Android and iPhone; whatever we build is a **web app**. No opening offer. First real posters later: Christmas and New Year (not now).
- **Food photos:** Unsplash, StockSnap, Burst, Openverse and Wikimedia refused automated requests, so posters use marked photo slots until the real photos arrive.
- **2026-12-24, feedback on round 3:** too papery, minimal and "designy". **Modern does not mean minimal.** Wanted: modern **loud**, truly special, not Indian-themed, ten different styles that suit a cafe. Flat shapes on flat colour read as paper: use depth, light, texture and strong colour.
- **Logo round 4** is in `_dev/brand/round4/` (balloon, neon, melt, fuzz, disco, shockwave, toy box, arcade, jelly, liquid chrome), all real 3D lettering rendered with Blender from our own scripts. No Hindi. 30 options exist across four rounds; the user picks later. Recommended from round 4: 3, Melt; then 6, Shockwave.
- **Lesson:** check that the K in "Zaika" never reads as an H; joined scripts and chunky faces (Lobster, Shrikhand, Gasoek, Bowlby) failed this.
- **For the poster tool:** once a style is picked, render its whole alphabet, digits and ₹ as cut-out pictures so the brother can type any word on his phone.
- The brother owns the cafe and does not cook. The front board is designed later. No star dish is known.
- **2026-12-24, feedback on round 4:** "very loud, weird designs. These are good. Keep them." Then asked for 10 **professional looking cafe designs**.
- **Logo round 5** is in `_dev/brand/round5/` (brasserie, signature, deco house, day cafe, letter block, corner bar, seal, bakehouse, diner, big sign). Each is a full cafe: 3D shopfront, logo, bag, cup, menu, two posters, and follows a named real cafe brand. 40 options exist across five rounds. Waiting for the user's pick. Recommended from round 5: 8, the bakehouse; then 5, the letter block (easiest posters).
- **What reads as professional to show:** one wordmark, two or three colours, applied to a believable shopfront and objects, not a logo on a flat square.
- **Asked, not answered yet:** premium or everyday; colours the brother loves or refuses; which real cafe he'd be proud to look like.
- **2026-12-24, feedback on round 5:** "some of them are good, some of them are horrible" (not said which). Main fault of all the brandings: **"it's only text over plain color"**. A brand here needs a picture or pattern system that carries it, like round 2, but not Indian.
- **Logo round 6** is in `_dev/brand/round6/` (cats, hanging ape, panda, fruit market, strawberry thief, jungle, red mountain, fruit table, patchwork, flower tiles). Real public domain and CC0 art, credited in its README. The user saw the direction in progress and said "whatever you're doing is good". Recommended from round 6: 1, the cats.
- **Next ask, same day:** 5 designs like an actual fast food chain, a thought-out cafe or a nature cafe; a bit corporate, "new soul", 2016 feel, no paintings or old ideas. The user finds **Back to Source** (Sector 17, Chandigarh) interesting: raw wood, beige clay tiles, Kota stone, stone planters full of palms, cane lamps, leather, art printed on stone, black ceiling. This is the closest thing we have to "a cafe he'd be proud to look like".
- **Logo round 7** is in `_dev/brand/round7/` (Z burger, leaf and timber, full bowl, palm house, block by block). Each has one picture idea used on the room, the front, the tray, the packs and the posters. 55 options exist across seven rounds. Waiting for the user's pick. Recommended from round 7: 1, the Z burger, then 2, leaf and timber.
- **Lesson:** show the **inside of the cafe** and a tray of food, not only a logo and a shopfront. Food and plants can be modelled in 3D (`round7/tools/food.py`, `plants.py`) as stand-ins until the real photos arrive; always say they are stand-ins.

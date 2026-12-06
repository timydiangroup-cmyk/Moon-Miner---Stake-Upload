---
tags: [moon-miner, art]
---
# Art Pipeline

Back to [[Moon Miner]]

The game is **2D only**.

## Tools
- **FLUX** (via the user's Cloudflare worker, `gen.py`, max 2048 px) makes the art. Prompts use a Blender rough as the skeleton and *Ganja Snail* style references.
- **Blender** is the skeleton: `mmrig.py` builds a 2D mesh-deform rig with sequence tracks, shakes and smoke for character animation renders.
- **Remotion** (`C:/Users/werty/moon-miner-anim`) composites motion.
- **GSAP** animates everything in the game itself.
- **OpenArt** upscaler was tried for 4K art; blocked until more OpenArt credits are added.

## Post-processing tools (`v12/tools`)
- `mute_assets.py`: muted moon-mining palette by hue class. Applied to every image at build time except symbols, symbol animations, tier frames, lettering, digits, the wheel pointer and the studio intro.
- `stamp_metal.py`: stamped-metal recolour for lettering, digits and the wheel arrow (charcoal outline; mustard, off-white and rust in three flat tones).
- `break_sheet.py`: cuts sprite sheets into frames.

## Art locations (`Moon Miner V11/art/flux`)
- `symbols_v2/art`: symbols `l1–l5`, `h1–h5`, `w`, `s`, `k`, and `frame_low/high/special`. See [[Symbols]].
- `letters`: `ttl_*` titles (including `ttl_nowin`) and `dig_0–9`, `dig_dot`, `dig_comma`.
- `ui`: `logo_1.png` (moon removed; the old one is `logo_1_with_moon.png`), buttons, plaque, wheel.
- `sheets`: captain sheets and `symbol_break_8f.png`.
- `symanim`: symbol animation strips.
- `studio`: [[Lifted Games Intro]] layers.

## Rules from the user
- No neon. Muted and gritty everywhere, including the Vault Wheel arrow and the "TOTAL HAUL" text.
- First and last frames of looping sprite sheets are identical.
- Transparent backgrounds for sprite sheets.

Related: [[Animations]], [[Build and Upload]]

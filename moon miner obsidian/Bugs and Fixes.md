---
tags: [moon-miner, bugs]
---
# Bugs and Fixes

Back to [[Moon Miner]]

| Problem | Cause | Fix |
|---|---|---|
| Neon colours still showing after recolouring | Browser cached same-named assets | Asset folder named by content hash (`assets_<hash>`) and `?v=` on scripts |
| Yellow came out black in stamped lettering | `~gem_red` on a Python bool gave -1 in `stamp_metal.py` | `gem = bool(gem_red)` and `(red & (not gem))` |
| Win showed "57328" instead of "573.28" | Digit class `.p` clashed with the particle class (opacity 0) | Renamed digit classes to `gd`/`gp`/`gt` |
| Win numbers jumped | A new count started while the old tween ran | `setWin` kills the previous tween |
| Portrait HUD overflowed | One row too wide | Flex-wrap into three rows in the portrait media query |
| White patch and lavender shadow between the captain's legs in the drill pose | Leftover background in the sheet | Flood fill and colour-based removal |
| Deep Core intro too slow | Tunnel fade waited on other steps | Tunnel fade runs independently |
| Builds stopped when OneDrive locked files | OneDrive sync | `exist_ok=True` and retrying |
| File Explorer froze opening the upload folder | OneDrive syncing many files | Package first kept outside OneDrive |
| Black screen in the Stake Engine demo | Intro waited on animation frames that a hidden or embedded page doesn't get | Hard 6 s limit, timer-based fade (see [[Stake Engine#Black screen in the Stake demo]]) |
| Giant wing flashed on the first intro frame | Stage drawn before it was scaled | Stage hidden until its first frame is placed |
| Shell commands broke on paths with colons | Shell escaping | Used Python or `\|` separators |

Related: [[Development History]]

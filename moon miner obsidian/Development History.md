---
tags: [moon-miner, history]
---
# Development History

Back to [[Moon Miner]]

What the user asked for and what was done, roughly in order. Versions before V12: V8 and V9 front ends (`moon_miner_frontend_v8/9`), V11 (`Moon Miner V11/front`, Svelte/Pixi build with the Lifted Games intro).

## Building V12
- Full V12 built as a 7×6 cluster game with craters, modelled on *Ganja Snail*.
- The user wanted the Ganja-style modes. Crater Bonus, Deep Core Bonus, Core Chance ante, Overdrive Spin, Vault Wheel and All or Nothing were all built, with books and lookup tables for each.
- Win reactions, a music slider, and the modes restored after the user said they'd been removed.
- Spins not working: fixed. Craters overlapping symbols: fixed.

## Art and characters
- Many quality passes on the background, idle animations, reel animations and smooth rolling, comparing against Ganja Snail.
- Character work in Blender (2D rig) and then Remotion after the user felt the Blender results looked bad.
- A sidekick woman was added (fully clothed curvy adult, the wrench version) and later **removed**; the captain moved to the right.
- Captain idle with a cigar; sprite sheets with identical first and last frames (mentor rule).
- **Muted palette for the whole game** (no neon) and recoloured sprite sheets.
- New 10-frame drill sheet, symbol break sheet, and the **symbol redesign** (stone lows, brass highs, hazard specials).

## Captain drills the board
- The user asked how the reel works when the drill comes in, then asked for the captain to drill the board himself with a handheld earth-auger drill (reference image of an earth auger). The big drill machine was removed. Covers Wild and Core drills, anticipation, Deep Core and All or Nothing.

## Polish and fixes
- OpenArt upscaler tried for 4K: blocked by credits.
- Crescent moon removed from the logo.
- Vault Wheel arrow and "TOTAL HAUL" text de-neoned (stamped metal).
- Big checklist pass: known issues, neon sweep, bug check, then report back before uploading.
- Win numbers count flawlessly (decimal point bug fixed).
- "SO CLOSE" screen explained, then replaced by an animated **NO WIN** screen with more animated lettering.
- **Wild burst** animation (visual only, no math change).
- Rover Sweep replaced Sprocket Sweep. Flickering lamp added.

## Upload
- Upload package prepared in the regular format (front, math, art) and the user was told it was ready; nothing uploaded by Claude ("Don't upload yet").
- File Explorer froze opening the folder: caused by OneDrive syncing; the package was put outside OneDrive, then moved to Documents (`Moon Miner Stake Upload`).
- **Lifted Games intro** brought back from V11.
- **Black screen in the Stake demo** fixed (intro hard limit). See [[Stake Engine#Black screen in the Stake demo]].
- 4 December 2026: everything documented in this Obsidian vault, with the game files copied in.

## Standing rules from the user
- Don't upload to Stake until the user says so.
- Visual changes never change the math.
- Ask before deleting `math-build` (645 MB, can be regenerated).
- Muted, gritty palette; no neon.

Related: [[Bugs and Fixes]], [[Known Issues and Next Steps]]

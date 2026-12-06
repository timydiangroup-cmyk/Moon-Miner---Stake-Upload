---
tags: [moon-miner, build]
---
# Build and Upload

Back to [[Moon Miner]]

## Building the front end
```
python build_front.py <flux work dir>
```
Run in `Moon Miner V11/v12`. The work dir holds `pc_drill2.png` and the `v12/anim_*` frames; it was in Claude's temporary scratchpad, which can be cleared on reboot. A build takes a few minutes and writes `v12/front/` (about 20 MB, 141 files).

Steps:
1. Symbols, tier frames, symbol animation strips, lettering and digits.
2. `ui_capdrill` (buy card for All or Nothing), `sprocket_roll` (rover), studio intro layers.
3. Captain sheets (with box, resolution and feet data) into `sheets.js`.
4. Mute pass, then stamp pass (see [[Art Pipeline]]).
5. Code, GSAP, sound (`front/assets3/snd` MP3s), `stake-engine-loader.gif`.
6. Cache busting: the asset folder is renamed `assets_<content hash>` and script URLs get `?v=<hash>`, so Stake never serves old files.

## The upload package
In `Documents/Moon Miner Stake Upload` (kept outside OneDrive at first because OneDrive sync froze File Explorer, then moved into Documents at the user's request). A copy is in this vault under `Game Files/Stake Upload`.

| Stake approval item | What to upload | Folder |
|---|---|---|
| Game tile (3:4) | `moon-miner-tile-3x4.jpg` (768×1024) | `art/` |
| Cover art (16:9) | `moon-miner-cover-16x9.jpg` (1920×1080) | `art/` |
| Front version | every file in `front/`, keeping the `assets_<hash>` folder and its `snd` subfolder | `front/` |
| Math version | every file in `math/` (15 files) | `math/` |
| Bet levels | set in the Stake Engine dashboard | — |

## Updating the package after a change
1. Patch `v12/src` (one-off `tools/patch_*.py` scripts keep a record of each change).
2. Run the build.
3. Test in the browser (launch config `v12` serves `v12/front` on port 8812).
4. Replace `front/` in the upload folder and in `v12/stake/front`.

Related: [[Stake Engine]], [[Math and RTP]], [[File Map]]

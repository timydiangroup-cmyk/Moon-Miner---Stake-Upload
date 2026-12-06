---
tags: [moon-miner, animation, branding]
---
# Lifted Games Intro

Back to [[Moon Miner]]

![[lifted-games-logo.png|300]]

The studio intro from V11 was brought back in V12 (December 2026). It plays over the game while the game loads behind it.

## Layers
Taken from the V11 build (`front/game-v11-r4.js`, where they were embedded as WebP data). Now in `art/flux/studio/`:
`studio_wing_l`, `studio_wing_r`, `studio_die_small`, `studio_die_big`, `studio_sparks`, `studio_lifted`, `studio_games`. They keep their brand gold, so the build's mute pass skips files starting with `studio_`.

## Sequence (same curves as V11, about 2.9 s)
1. The two dice drop in and spin into place.
2. At 0.62 s the wings snap open with a wobble, a warm flash and an expanding ring; an amber halo glows behind.
3. Sparks burst under the dice.
4. "LIFTED" rises in, then "GAMES".
5. A shine sweeps across "LIFTED" (masked to the letters).
6. Everything fades out into the game.

## Code
`studioIntro()` in `game.js`, CSS under `#studio` in `index.html`, preload links for the seven images in `<head>`. Added by `tools/patch_studio_intro.py`.
- Tap skips it. Replay links skip it.
- It runs on real time, so a slow device doesn't stretch it.
- **Hard limit:** it's always removed after about 6 s, and the fade uses plain timers. This fixed the black screen in the Stake demo (see [[Stake Engine#Black screen in the Stake demo]]).

Related: [[Animations]], [[Development History]]

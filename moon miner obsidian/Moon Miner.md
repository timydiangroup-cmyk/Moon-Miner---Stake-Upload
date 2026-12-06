---
tags: [moon-miner, home]
---
# Moon Miner

![[mm-logo.png|260]]

Moon Miner is a 7×6 cluster-pays slot game built for **Stake Engine** by Lifted Games. The current version is **V12**: a gritty moon-mining game with craters, a captain who drills the board himself, and bonus modes modelled on the quality bar of *Ganja Snail*.

> [!info] Status (December 2026)
> - The upload package is ready (front, math, art). It has **not** been uploaded to Stake by Claude; the user uploads it.
> - The math is verified: seven bet modes at 96.10% RTP, 10,000× max win.
> - The Stake Engine demo showed a black screen. That was fixed (see [[Stake Engine#Black screen in the Stake demo]]); a re-test in Stake is pending.

## Notes
- [[Game Overview]]: what the game is and how it looks
- [[Rules and Features]]: how wins, craters, specials and bonuses work
- [[Symbols]]: the symbol set and paytable
- [[Math and RTP]]: bet modes, books, lookup tables, verification
- [[Front End]]: how `game.js` plays back a round
- [[Animations]]: captain drilling, Wild burst, NO WIN screen, win counters
- [[Lifted Games Intro]]: the studio intro at start-up
- [[Art Pipeline]]: FLUX, Blender, Remotion, mute and stamp tools
- [[Build and Upload]]: building the front end and the Stake upload kit
- [[Stake Engine]]: RGS calls, replays, social casino, testing
- [[Development History]]: everything that was asked for and done, in order
- [[Bugs and Fixes]]: problems found and how they were solved
- [[Known Issues and Next Steps]]
- [[File Map]]: where every file lives

## Game files in this vault
- `Game Files/Stake Upload/`: the exact package for Stake Engine (`front/`, `math/`, `art/`, `README.md`)
- `Game Files/Source/`: the source the front end is built from (`src/`, `math/`, `tools/`, `build_front.py`)

The working project stays in `Documents/Moon Miner V11/v12` (see [[File Map]]). The copies here are a snapshot from 4 December 2026.

---
tags: [moon-miner, animation]
---
# Animations

Back to [[Moon Miner]]

## The captain drills the board
The big drill machine was removed. The captain now does all drilling himself with a handheld **earth-auger drill**:
- He hops from his spot on the right to the target cell (`capHop`), drills (`capDrill` → `bore`), and hops home (`capSnapHome`/`capHomeLater`). Requests queue up in `capQueue` so he never does two things at once.
- Used for Wild drills, Core drills, anticipation (`grind`), Deep Core column drilling, and All or Nothing.
- Sprite sheets: `captain_drill_*`, `captain_puff_8f*`, `captain_drill_10f*` in `art/flux/sheets`. Sheet rule from the user's mentor: **the first and last frames of a looping sheet must be identical** so loops are seamless.
- Frames are drawn on a canvas with `ImageBitmap` decoding for smooth playback.

## Wild burst
Visual only, no math change. When the captain drills a Wild (`patch_wildburst.py`):
1. Cracks spread from the drill tip while the shake builds harder (`wildCracks`).
2. The shell splits into seven chunky wedges of the Wild's own art that fly out with Physics2D, plus rock chips and moon dust (`wildBurst`).
3. A dark rock core with faded-mustard ore veins flashes inside.
4. The Wild settles back into its clean cell (it still counts for wins).
Cores keep their own burst.

## All or Nothing
`giantDrill`: the captain drills each column down to its depth row. If every column goes through all 6 rows, the round pays 10,000×. Otherwise an animated **NO WIN** screen shows: "NO WIN", "Bedrock reached · drill all 6 rows to win 10,000×", and the depth counting up to n/6.

## Deep Core
Seven drills bore one column each before the first free spin. The tunnel fade runs independently so the intro isn't slow.

## Win counters
- Win numbers count up flawlessly: `setWin` kills the previous tween before starting a new one.
- Digits are stamped-metal images placed in fixed slots (`glyphs`), so the number doesn't jitter as it counts.
- `celebrate()` shows tiered titles (nice, big, mega, epic, legendary, max) with stamped lettering; tap once to jump to the total, again to collect.

## Other
- **Rover Sweep:** the Mining Rover (`sprocket_roll.webp`, made from the h2 symbol) rolls across a row.
- **Symbol breaks:** `symbol_break_8f.png` sheet for blasting symbols.
- **Lamp flicker:** an IIFE flickers the workshop bulb.
- **Studio intro:** see [[Lifted Games Intro]].

Related: [[Front End]], [[Art Pipeline]]

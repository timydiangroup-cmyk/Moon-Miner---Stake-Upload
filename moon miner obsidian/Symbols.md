---
tags: [moon-miner, art, math]
---
# Symbols

Back to [[Moon Miner]]

The V12 symbol set was redesigned: 5 tinted stone lows, 5 brass-framed highs, and specials in hazard-striped frames. Tier frames: thin stone (low), riveted brass (high), hazard-striped iron (special). Art lives in `art/flux/symbols_v2/art` (already muted, so the build's mute pass skips it).

| Code | File | Name | Tier | Image |
|---|---|---|---|---|
| a | l1 | Navy Shard | low | ![[sym-l1.png\|60]] |
| b | l2 | Olive Pebble | low | ![[sym-l2.png\|60]] |
| c | l3 | Rust Block | low | ![[sym-l3.png\|60]] |
| d | l4 | Brass Slab | low | ![[sym-l4.png\|60]] |
| e | l5 | Bone Diamond | low | ![[sym-l5.png\|60]] |
| E | h5 | Oxygen Tank | high | ![[sym-h5.png\|60]] |
| D | h4 | Crystal Geode | high | ![[sym-h4.png\|60]] |
| C | h3 | Gold Nugget | high | ![[sym-h3.png\|60]] |
| B | h2 | Mining Rover | high | ![[sym-h2.png\|60]] |
| A | h1 | The Captain | high | ![[sym-h1.png\|60]] |
| W | w | Jackhammer Wild | special | ![[sym-w.png\|60]] |
| S | s | Vault | special | ![[sym-s.png\|60]] |
| K | k | Core | special | ![[sym-k.png\|60]] |

## Paytable
Payouts by cluster size band (5, 6, 7, 8, 9, 10, 11, 12, 15+), in hundredths of the bet before the tuning scale (`TUNE.payScale` 3.25 in the base game, `freePayScale` 0.63 in free spins). Source: `mm12-math.js`.

| Code | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 15+ |
|---|---|---|---|---|---|---|---|---|---|
| a | 10 | 15 | 20 | 30 | 40 | 60 | 80 | 150 | 300 |
| b | 10 | 15 | 20 | 30 | 50 | 70 | 100 | 200 | 400 |
| c | 15 | 20 | 30 | 40 | 60 | 80 | 120 | 250 | 500 |
| d | 20 | 30 | 40 | 50 | 80 | 100 | 150 | 300 | 600 |
| e | 25 | 35 | 50 | 70 | 100 | 150 | 200 | 400 | 800 |
| E | 30 | 50 | 70 | 100 | 150 | 200 | 300 | 600 | 1200 |
| D | 40 | 60 | 100 | 150 | 200 | 300 | 500 | 1000 | 2000 |
| C | 50 | 80 | 120 | 200 | 300 | 500 | 800 | 1500 | 3000 |
| B | 80 | 120 | 200 | 300 | 500 | 800 | 1200 | 2500 | 5000 |
| A | 100 | 200 | 300 | 500 | 800 | 1200 | 2000 | 5000 | 10000 |

The symbol redesign changed names and art only; the math was not changed.

Related: [[Rules and Features]], [[Art Pipeline]]

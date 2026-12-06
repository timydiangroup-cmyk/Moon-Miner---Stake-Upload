---
tags: [moon-miner, math]
---
# Math and RTP

Back to [[Moon Miner]]

## How Stake math works
Stake Engine plays pre-generated rounds. For each bet mode there is:
- a **book file** (`books_<mode>.jsonl.zst`): every possible round as a list of events, zstd-compressed;
- a **lookup table** (`lookUpTable_<mode>_0.csv`): `id, weight, payoutMultiplier`, which sets how often each round is picked;
- `index.json`: lists the modes with their cost and file names.

Payouts are in hundredths of the bet (`1150` = 11.5×).

## Modes
| Mode | Cost | Rounds | RTP | 10,000× hit rate |
|---|---|---|---|---|
| `base` | 1× | 100,003 | 96.10% | about 1 in 1,099,000 |
| `core_chance` | 1.25× | 100,002 | 96.10% | about 1 in 649,000 |
| `crater` | 125× | 20,004 | 96.10% | about 1 in 46,300 |
| `core` | 790× | 20,004 | 96.10% | about 1 in 684 |
| `overdrive` | 65× | 20,004 | 96.10% | about 1 in 486 |
| `wheel` | 100× | 20,004 | 96.10% | about 1 in 10,300 |
| `allornothing` | 2,000× | 20,004 | 96.10% | about 1 in 5 |

In `core_chance` and `wheel` the raw simulated return was further from 96.1% than in the other modes, so the lookup weights do more of the work there. The RTP is exact either way.

## Files
- `math/mm12-math.js`: the math engine (symbols, paytable, `MODES`, `playBook`). The front end also uses it for demo rounds.
- `math/gen-books12.js`: generates the books. Run `node math/gen-books12.js 0.961` (writes `math-build/`, about 645 MB).
- `math/sim12.js`: simulator.
- `tools/pack_math12.py`: packs and verifies `math-upload/` from `math-build/`. Run `python -I tools/pack_math12.py <v12 folder>`.

## Verification (done before packing)
- Every lookup-table row matches its book (id and payout): 0 mismatches in every mode.
- Every `.zst` file was decompressed and read back in full; the largest round is 35 KB (Stake's limit is 1 MiB).
- `index.json` costs match the costs the game uses, and every file it names is present.
- Every event type in the books is handled by the front end: `reveal, tumble, win, wildSmash, drills, overdrive, sweep, wheel, giantDrill, freeSpinTrigger, freeSpinStart, freeSpin, retrigger, freeSpinWin, freeSpinEnd, setTotalWin, maxHit, maxWin, finalWin`.
- Win and balance were checked to the cent across all modes in the browser.

## Rule
Visual changes never touch the math. When the symbols were renamed, only `NAMES` changed.

Related: [[Build and Upload]], [[Stake Engine]]

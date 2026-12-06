# Moon Miner V12: Stake Engine upload kit

| Approval item | What to upload | Where it is |
|---|---|---|
| Game tile (3:4) | `moon-miner-tile-3x4.jpg` (768×1024) | `art/` |
| Cover art (16:9) | `moon-miner-cover-16x9.jpg` (1920×1080) | `art/` |
| Front version | every file in `front/` (keep the `assets_<hash>` folder and its `snd` subfolder) | `front/` |
| Math version | every file in `math/` | `math/` |
| Bet levels | set in the Stake Engine dashboard, not a file | see below |

## Math (`math/`)

`index.json` lists seven bet modes. Each has a lookup table (`id, weight, payoutMultiplier`) and a zstd-compressed book file. Payouts are in hundredths of the bet (`1150` = 11.5×). Max win is 10,000× in every mode.

| Mode | Cost | Rounds | RTP | Max win (10,000×) |
|---|---|---|---|---|
| `base` | 1× | 100,003 | 96.10% | about 1 in 1,099,000 |
| `core_chance` | 1.25× | 100,002 | 96.10% | about 1 in 649,000 |
| `crater` (Buy Crater Bonus) | 125× | 20,004 | 96.10% | about 1 in 46,300 |
| `core` (Buy Deep Core Bonus) | 790× | 20,004 | 96.10% | about 1 in 684 |
| `overdrive` (Buy Overdrive Spin) | 65× | 20,004 | 96.10% | about 1 in 486 |
| `wheel` (Buy Vault Wheel) | 100× | 20,004 | 96.10% | about 1 in 10,300 |
| `allornothing` (Buy All or Nothing) | 2,000× | 20,004 | 96.10% | about 1 in 5 |

Checked before packing:
- Every lookup-table row matches its book (id and payout): 0 mismatches in every mode.
- Every `.zst` file was decompressed and read back in full; the largest round is 35 KB (limit 1 MiB).
- `index.json` costs match the costs the game uses for each mode, and every file it names is present.
- Every event type in the books is handled by the front end.

Note: in `core_chance` and `wheel` the raw simulated return was further from 96.1% than in the other modes, so the lookup weights do more of the work there (they shift hit rates a little). The RTP is exact either way.

To regenerate: `node math/gen-books12.js 0.961` (writes `math-build/`), then `python -I tools/pack_math12.py <v12 folder>` (writes and verifies `math-upload/`).

## Front end (`front/`)

- Static files only: `index.html`, `game.js`, `game-math.js`, `sheets.js` and one `assets_<hash>/` folder (art, animation sheets, GSAP, sound). The folder name is a hash of its contents, so a new upload never shows cached old art. No outside network requests; nothing loads from another site.
- Launched with `?sessionID=…&rgs_url=…` it calls `/wallet/authenticate`, `/wallet/play` (amount in RGS units, `mode` = the `index.json` mode name) and `/wallet/end-round`, and plays back each book's events.
- Uses the bet levels and default bet from authenticate, finishes an unfinished round on load, supports replay links (`?replay=true&game=…&version=…&mode=…&event=…&rgs_url=…`), respects `jurisdiction.socialCasino` (says "Play"/"Get" instead of "Bet"/"Buy") and `disabledTurbo`.
- Without a session it runs as a demo with free credits.
- Opens with the Lifted Games studio intro (about 3 seconds, tap to skip) while the game loads behind it; replay links skip it.
- Script URLs in `index.html` carry a content hash, so a re-upload never runs against a cached old script.

## Bet levels

The front end takes whatever bet levels the RGS sends, so any bet level template works. If authenticate sends no levels it builds a list from `minBet`, `maxBet` and `stepBet`.

## Not verified here

- The live RGS path (authenticate, play, end-round, replay) has not been run against a real Stake session from this build; only the demo mode was played. Test it in the Stake Engine dashboard's test environment before submitting.
- The game was play-tested in a desktop browser and in a phone-sized browser window (375×812 portrait); it has not been tried on a real phone.

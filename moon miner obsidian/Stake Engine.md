---
tags: [moon-miner, stake]
---
# Stake Engine

Back to [[Moon Miner]]

## RGS calls
Launched with `?sessionID=…&rgs_url=…` (the URL may come without `https://`; the game adds it):
- `POST /wallet/authenticate` with `language`: balance, bet levels, default bet, jurisdiction, and any unfinished round.
- `POST /wallet/play` with `amount` (RGS units, 1,000,000 = 1.00), `currency`, `mode` (the `index.json` mode name): balance and the round's book.
- `POST /wallet/end-round`: only when the round paid.
- Replay: `GET /bet/replay/<game>/<version>/<mode>/<event>`.

## Behaviour
- Uses the bet levels and default bet from authenticate. If none are sent, it builds a list from `minBet`, `maxBet`, `stepBet`.
- Finishes an unfinished round on load ("Finishing your last round").
- `jurisdiction.socialCasino` switches words ("Play"/"Get" instead of "Bet"/"Buy", "coins" instead of "money"). `disabledTurbo` hides turbo.
- Error codes get plain messages: `ERR_IPB` not enough balance, `ERR_IS`/`ERR_ATE` session expired, `ERR_GLE` gambling limit, `ERR_LOC` location, `ERR_MAINTENANCE`.
- If authenticate fails: "CAN'T CONNECT" overlay with Reload.

## Black screen in the Stake demo
**Problem (December 2026):** the user tried the demo in Stake Engine and it stayed on a black screen.

**Cause:** the [[Lifted Games Intro]] draws a black cover and only advanced on animation frames. When a page isn't counted as visible (an embedded or background frame), the browser stops sending frames, so the intro never finished. The game itself had loaded underneath.

**Fix:** the intro now has a hard ~6 s limit and fades on plain timers.

**Tested:** a local fake RGS (`rgs.py`, authenticate only) with a Stake-style launch link and frames stopped: the intro cleared after ~7 s and the game showed with the $1,000 balance and bet levels from the fake RGS.

**Still to do:** re-upload `front/` and try the demo in Stake again. If it's still black, check whether the uploaded build was the one from before the intro, and look at the browser console.

## Not verified
- The live RGS path (play, end-round, replay) against a real Stake session.
- A real phone (only a 375×812 browser window was tested).

Related: [[Build and Upload]], [[Known Issues and Next Steps]]

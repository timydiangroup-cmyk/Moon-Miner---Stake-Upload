---
tags: [moon-miner, code]
---
# Front End

Back to [[Moon Miner]]

Plain HTML, CSS and JavaScript with **GSAP 3.15.1** (CustomEase, CustomWiggle, Physics2D) for animation. No framework, no bundler, no outside network requests.

## Files (`v12/src`)
- `index.html` (~316 lines): layout, all CSS, HUD, buy cards, autoplay, rules screen, celebration overlay `#cel`.
- `game.js` (~1,100 lines): the whole game in one IIFE.
- At build time `sheets.js` (animation sheet index and RTP per mode) and `game-math.js` (copy of `mm12-math.js`) are added.

## Three ways to run
- **Live** (Stake): launched with `?sessionID=…&rgs_url=…`; every result comes from the RGS. See [[Stake Engine]].
- **Demo** (no session): rounds come from `game-math.js` in the browser, with free credits.
- **Replay**: `?replay=true&game=…&version=…&mode=…&event=…&rgs_url=…` plays one stored round.

## How a round plays
`playRound(events)` walks the book's events one by one and animates each: `reveal` drops the board in (`dropIn`), `win` blasts clusters and grows craters (`setCraters`), `tumble` refills, `wildSmash` and `drills` call the captain (`capDrill`, `bore`), `sweep` rolls the rover, `wheel` spins the Vault Wheel (`wheelSpin`), `giantDrill` runs All or Nothing (`giantDrill`), and free-spin events run the bonus. Wins count up with `setWin`/`countUp`; big wins open `celebrate()`.

## Main functions
- **Captain:** `player()` (canvas sprite player with `loopOn/home/play({fade})`), `capQueue`, `capHop`, `capDrill`, `capSnapHome`, `capHomeLater`, `capTarget`.
- **Drilling:** `bore(c,row,{big,full,label,onHold,onOut,wild})`, `drillInto`, `makeDrill`, `makeBore`, `grind`/`grindFx` (anticipation), `wildCracks`, `wildBurst`.
- **Board:** `makeSym`, `setSymImg`, `setMask`, `tint`, `setCraters`, `shatter`, `crack`, `rubble`, `clearBoard`, `spinReels`.
- **Effects:** `burst`, `floatText`, `outline`, `shake`, `flash`, `callout`.
- **Wins:** `setWin` (kills the previous tween so numbers never jump), `countUp`, `glyphs(el,str)` (stamped digits in fixed slots, classes `gd`/`gp`/`gt`), `winTitle`, `bigWin`, `celebrate({title,amount,sub,icon,btn,tiers,auto,rain,rows})`.
- **UI:** `updateUI`, `applyWording` (social-casino words), `buildInfo`, `overlay`, `toast`, `openModal`/`closeModals`, `setVol`, `setBg`.
- **Start:** `studioIntro()` (see [[Lifted Games Intro]]), `start()`, `startReplay()`.
- **Backends:** `demo` and `live` objects with `init/play/end`; `errorText()` maps RGS error codes to messages.

## Other details
- Assets are referenced as `assets/…` in source; the build renames the folder to `assets_<hash>` and rewrites the paths (cache busting).
- Settings (bet, turbo, sound, volumes; balance in demo only) are saved in `localStorage` under `moonminer12:v1`, wrapped in try/catch.
- Turbo multiplies animation times by 0.45; skip sets them to 0.
- Portrait layout: the HUD wraps into three rows.

Related: [[Animations]], [[Build and Upload]]

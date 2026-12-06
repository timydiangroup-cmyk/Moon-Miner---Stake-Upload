# One-off: restyles v12/src/index.html with the FLUX UI art, the Ganja-style buys, the rules and volume sliders.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)

rep('#logo{font-size:calc(var(--cell) * .62);letter-spacing:.02em;color:var(--gold);text-shadow:0 4px 0 var(--ink),0 0 18px rgba(255,180,60,.5);-webkit-text-stroke:3px var(--ink);paint-order:stroke fill;margin-bottom:6px;white-space:nowrap}\n#logo span{color:var(--cyan)}',
    '#logo{height:calc(var(--cell) * 1.25);margin-bottom:calc(var(--cell) * -.18);position:relative;z-index:3;filter:drop-shadow(0 6px 0 rgba(0,0,0,.35))}')
rep('#frame{position:relative;padding:calc(var(--cell) * .14);border-radius:calc(var(--cell) * .3);background:linear-gradient(#5b4b82,#2d1f55);border:4px solid var(--ink);box-shadow:0 0 0 4px #7c6aa8 inset,0 10px 0 rgba(0,0,0,.35)}',
    '#frame{position:relative;width:calc(var(--cell) * 7 / .504);height:calc(var(--cell) * 6 / .581);background:url(assets/frame.webp) center/100% 100% no-repeat}\n#frame #board{position:absolute;left:23.8%;top:19.9%}')
rep('.tile i{position:absolute;inset:3px;border-radius:calc(var(--cell) * .18);background:var(--tile);box-shadow:inset 0 -4px 0 rgba(0,0,0,.25)}',
    '.tile i{position:absolute;inset:2px;background:center/100% 100% no-repeat;opacity:.92}')
rep('#spin{width:78px;height:78px;border-radius:50%;font-size:17px;background:radial-gradient(circle at 40% 35%,#ffe58a,#f5a524);box-shadow:0 6px 0 var(--ink)}\n#spin.go{background:radial-gradient(circle at 40% 35%,#c8f6ff,#4cc3e8)}',
    '#spin{width:92px;height:92px;border:0;border-radius:50%;background:url(assets/ui_spin.webp) center/contain no-repeat;box-shadow:none;color:transparent;font-size:0;transition:transform .15s}\n'
    '#spin:hover{transform:rotate(25deg) scale(1.05)}\n'
    '#spin.go{background-image:url(assets/ui_spin_alt.webp);color:#fff;font-size:15px;-webkit-text-stroke:3px var(--ink);paint-order:stroke fill}')
rep('button.ic{width:42px;height:42px;padding:0;border-radius:50%;background:#efe7ff;display:grid;place-items:center;font-size:17px}\nbutton.ic.on{background:var(--cyan)}',
    'button.ic{width:46px;height:46px;padding:0;border:0;border-radius:50%;background:center/contain no-repeat;box-shadow:none;color:transparent;font-size:0}\n'
    'button.ic.on{filter:drop-shadow(0 0 6px var(--cyan)) brightness(1.15)}\n'
    '#info{background-image:url(assets/ui_btn_info.webp)}#sound{background-image:url(assets/ui_btn_sound.webp)}#betDown{background-image:url(assets/ui_btn_minus.webp)}'
    '#betUp{background-image:url(assets/ui_btn_plus.webp)}#turbo{background-image:url(assets/ui_btn_turbo.webp)}\n'
    '#auto{width:46px;height:46px;padding:0;border:0;border-radius:50%;background:url(assets/ui_btn_auto.webp) center/contain no-repeat;box-shadow:none;color:#fff;font-size:11px;-webkit-text-stroke:2px var(--ink);paint-order:stroke fill}\n'
    '#buyOpen{border:0;background:url(assets/ui_btn_buy.webp) center/100% 100% no-repeat;box-shadow:none;width:130px;height:58px;padding-left:44px;color:#fff;font-size:18px;-webkit-text-stroke:3px var(--ink);paint-order:stroke fill}\n'
    '.plaque{background:url(assets/ui_plaque.webp) center/100% 100% no-repeat;padding:10px 26px 12px;text-align:center;min-width:150px}\n'
    '.plaque .lbl{color:#ffe7b0}.plaque .val{color:#fff;-webkit-text-stroke:3px var(--ink);paint-order:stroke fill}\n'
    '#volume{position:fixed;bottom:calc(84px + env(safe-area-inset-bottom));left:max(12px,env(safe-area-inset-left));z-index:20;background:var(--panel);border:3px solid var(--ink);border-radius:16px;padding:12px 14px;display:grid;gap:8px;font-size:14px;min-width:230px}\n'
    '#volume label{display:grid;grid-template-columns:62px 1fr 34px;align-items:center;gap:8px}\n#volume input{accent-color:var(--gold);width:100%}')
rep('#maxmode input{accent-color:#ff5a76;width:18px;height:18px}',
    '#maxmode input{accent-color:#ff7a2a;width:18px;height:18px}\n#maxmode img{width:26px;height:26px}\n.fx{position:absolute;pointer-events:none;z-index:7}\n'
    '#wheelBox{position:relative;width:min(70vw,420px);aspect-ratio:1}\n#wheelBox img{position:absolute;left:0;top:0;width:100%}\n#wheelBox img.ptr{width:16%;left:42%;top:-8%;z-index:2}')
rep('<div id="logo">MOON <span>MINER</span></div>', '<img id="logo" src="assets/ui_logo.webp" alt="Moon Miner">')
rep('<label id="maxmode" title="MAX symbols land more often (1.25× bet)"><input type="checkbox" id="ante"> MAX MODE</label>',
    '<label id="maxmode" title="Core symbols land more often (1.25× bet)"><input type="checkbox" id="ante"><img src="assets/sym_k.webp" alt=""> CORE CHANCE</label>')
rep('<div class="box"><span class="lbl">Balance</span><span class="val" id="balance">0</span></div>',
    '<div class="box plaque"><span class="lbl">Balance</span><span class="val" id="balance">0</span></div>')
rep('<div class="grp r"><div class="box" style="align-items:flex-end"><span class="lbl">Win</span><span class="val" id="win">0</span></div></div>',
    '<div class="grp r"><div class="box plaque"><span class="lbl">Win</span><span class="val" id="win">0</span></div></div>')
rep('<div id="overlay" hidden>',
    '<div id="volume" hidden><label for="volMusic">Music <input type="range" id="volMusic" min="0" max="100" value="60"><span id="volMusicV">60</span></label>'
    '<label for="volSfx">Sound <input type="range" id="volSfx" min="0" max="100" value="80"><span id="volSfxV">80</span></label></div>\n<div id="overlay" hidden>')
a = s.index('<div class="buys">'); b = s.index('<div id="buyConfirm"')
s = s[:a] + '''<div class="buys">
    <div class="buy"><img src="assets/sym_s.webp" alt=""><span>Crater Bonus</span><small>10 free spins, craters stay all bonus</small><b id="priceCrater"></b><button type="button" data-buy="crater">Buy</button></div>
    <div class="buy"><img src="assets/sym_k.webp" alt=""><span>Deep Core Bonus</span><small>10 free spins, 7 drills bore a multiplier into every column first</small><b id="priceCore"></b><button type="button" data-buy="core">Buy</button></div>
    <div class="buy"><img src="assets/sym_w.webp" alt=""><span>Overdrive Spin</span><small>One spin where every cell starts with a multiplier</small><b id="priceOverdrive"></b><button type="button" data-buy="overdrive">Buy</button></div>
    <div class="buy"><img src="assets/ui_wheel.webp" alt=""><span>Vault Wheel</span><small>Spins for Crater Bonus, Deep Core Bonus or nothing</small><b id="priceWheel"></b><button type="button" data-buy="wheel">Buy</button></div>
    <div class="buy"><img src="assets/ui_giantdrill.webp" alt=""><span>All or Nothing</span><small>One giant drill: 10,000× or nothing</small><b id="priceAll"></b><button type="button" data-buy="allornothing">Buy</button></div>
  </div>
  ''' + s[b:]
a = s.index('<h3>Special symbols</h3>'); b = s.index('<h3>Paytable (cluster size)</h3>')
s = s[:a] + '''<h3>Special symbols</h3>
  <ul>
    <li><b>Jackhammer Wild</b> stands in for every paying symbol. When it lands, its cell and the 4 cells next to it each gain one crater step.</li>
    <li><b>Vault</b>: 4 or more vaults in the base game start the Crater Bonus. 3 or more during free spins add 5 spins.</li>
    <li><b>Core</b>: 3 or more Core symbols in the base game start the Deep Core Bonus. Core symbols only land in the base game.</li>
    <li><b>MAX vein</b>: a crater marked MAX makes any cluster touching it pay the maximum win of 10,000× the bet.</li>
    <li><b>Sprocket Sweep</b>: after a base-game spin that lands with no win, Sprocket can roll across one row and turn every crystal in it into the same high symbol.</li>
  </ul>
  <h3>Bonuses</h3>
  <ul>
    <li><b>Crater Bonus</b>: 10 free spins. Craters stay on the board for the whole bonus.</li>
    <li><b>Deep Core Bonus</b>: 10 free spins with craters that stay. Before the first spin, 7 drills bore one column each and give every cell in it a crater multiplier. Rarely a drill strikes a MAX vein instead.</li>
    <li><b>Core Chance</b>: bet 1.25× for Core symbols to land more often. Bonus buys are off while it is on.</li>
    <li><b>Overdrive Spin</b> (buy): one base-game spin where every cell starts with a crater multiplier, with a rare MAX vein. No bonus can start from it.</li>
    <li><b>Vault Wheel</b> (buy): the wheel lands on the Crater Bonus (3 in 10), the Deep Core Bonus (1 in 10) or no win (6 in 10).</li>
    <li><b>All or Nothing</b> (buy): a giant drill slides down the board. If it stops covering the whole board the round pays 10,000× the bet, otherwise it pays nothing.</li>
  </ul>
  ''' + s[b:]
rep('BUY opens the bonus buys. MAX MODE raises the bet to 1.25× and makes MAX symbols land more often.',
    'BUY opens the bonus buys. CORE CHANCE raises the bet to 1.25× and makes Core symbols land more often. ♪ opens the music and sound volume sliders.')
open(p, 'w', encoding='utf-8').write(s)
print('restyled')

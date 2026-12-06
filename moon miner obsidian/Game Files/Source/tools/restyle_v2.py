# One-off: Ganja-style layout pass. Big board in a slim 9-slice frame that matches the scene,
# neutral see-through cells instead of candy tiles, logo across the top bar, big characters on the corners.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)

rep("--cell:min(calc((100vw - 24px) / 21.5), calc((100vh - 112px) / 10.6));",
    "--cell:min(calc((100vw - 24px) / 12.4), calc((100vh - 112px) / 7.7));")
rep("#game{position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:max(8px,env(safe-area-inset-top))",
    "#game{position:fixed;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:calc(max(8px,env(safe-area-inset-top)) + var(--cell) * 1.05)")
rep("#logo{position:absolute;left:50%;top:calc(var(--cell) * -.55);transform:translateX(-50%);height:calc(var(--cell) * 2.5);",
    "#logo{position:absolute;left:50%;top:calc(var(--cell) * -1.62);transform:translateX(-50%);height:calc(var(--cell) * 1.85);")
rep("#frame{position:relative;width:calc(var(--cell) * 7 / .504);height:calc(var(--cell) * 6 / .581);background:url(assets/frame.webp) center/100% 100% no-repeat}\n#frame #board{position:absolute;left:23.8%;top:19.9%}",
    "#frame{position:relative;border-style:solid;border-width:calc(var(--cell) * .5) calc(var(--cell) * .4) calc(var(--cell) * .38);"
    "border-image:url(assets/frame_base.webp) 177 116 115 116 stretch;filter:drop-shadow(0 10px 18px rgba(0,0,0,.55))}\n"
    "body.bonus #frame{border-width:calc(var(--cell) * .46) calc(var(--cell) * .42) calc(var(--cell) * .42);border-image:url(assets/frame_bonus.webp) 181 133 160 141 stretch}")
rep("#board{position:relative;width:calc(var(--cell) * 7);height:calc(var(--cell) * 6);border-radius:calc(var(--cell) * .2);background:rgba(10,6,28,.55);overflow:hidden;cursor:pointer}",
    "#board{position:relative;width:calc(var(--cell) * 7);height:calc(var(--cell) * 6);background:linear-gradient(rgba(24,10,52,.72),rgba(12,6,30,.8));"
    "-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);overflow:hidden;cursor:pointer}\n"
    "body.bonus #board{background:linear-gradient(rgba(10,34,44,.66),rgba(18,10,40,.78))}")
rep(".tile{position:absolute;width:var(--cell);height:var(--cell);padding:3px}\n.tile i{position:absolute;inset:2px;background:center/100% 100% no-repeat;opacity:.92}",
    ".tile{position:absolute;width:var(--cell);height:var(--cell)}\n"
    ".tile i{position:absolute;inset:3px;border-radius:calc(var(--cell) * .16);background:rgba(255,255,255,.045)!important;"
    "box-shadow:inset 0 0 0 1px rgba(255,255,255,.07),inset 0 -4px 0 rgba(0,0,0,.22)}")
rep(".sym img{width:100%;height:100%;object-fit:contain;pointer-events:none;filter:drop-shadow(0 3px 0 rgba(0,0,0,.35))}",
    ".sym img{width:100%;height:100%;object-fit:contain;pointer-events:none;filter:drop-shadow(0 4px 2px rgba(0,0,0,.45))}")
rep("canvas.ch{position:absolute;bottom:calc(var(--cell) * -.2);pointer-events:none;height:calc(var(--cell) * 6.6);aspect-ratio:1;z-index:3}\n#cap{right:calc(100% - var(--cell) * 2.2)}\n#side{left:calc(100% - var(--cell) * 1.6);height:calc(var(--cell) * 5)}",
    "canvas.ch{position:absolute;bottom:calc(var(--cell) * -.55);pointer-events:none;height:calc(var(--cell) * 7);aspect-ratio:1;z-index:3}\n"
    "#cap{right:calc(100% - var(--cell) * 1.5)}\n#side{left:calc(100% - var(--cell) * 1.3);height:calc(var(--cell) * 5.4)}")
rep(":root{--cell:min(calc((100vw - 16px) / 13.9), calc((100vh - 300px) / 10.4))}",
    ":root{--cell:min(calc((100vw - 16px) / 8.1), calc((100vh - 300px) / 8.6))}")
open(p, 'w', encoding='utf-8').write(s)
print('ok')

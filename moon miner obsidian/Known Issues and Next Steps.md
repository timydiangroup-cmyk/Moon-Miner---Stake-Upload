---
tags: [moon-miner, todo]
---
# Known Issues and Next Steps

Back to [[Moon Miner]]

## Next steps
- [ ] Re-upload `front/` to Stake Engine and try the demo again (black-screen fix). See [[Stake Engine#Black screen in the Stake demo]].
- [ ] Test the live RGS path in Stake's test environment: spins, end-round, replay links, an interrupted round.
- [ ] Test on a real phone.
- [ ] 4K art upscale once OpenArt credits are added.
- [ ] Decide whether to delete `v12/math-build` (645 MB; can be regenerated).

## Known issues
- The captain overlaps the logo when drilling the middle columns.
- In portrait the HUD slightly overlaps his boots.
- On a slow load the studio intro can take up to about 5 s instead of 3 s.
- The build's work dir (`pc_drill2.png`, `v12/anim_*` frames) was in a temporary folder; if it's gone, the build needs those files recreated or moved into the project.

Related: [[Development History]], [[Bugs and Fixes]]

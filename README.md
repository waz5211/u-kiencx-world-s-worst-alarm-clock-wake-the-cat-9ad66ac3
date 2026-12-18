# The Ear Is Folded Shut

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/waz5211/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/waz5211/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

Entry for the make.fun bounty
[World's Worst Alarm Clock: Wake the Cat](https://make.fun/c/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3).

A frantic little red alarm clock — bells ringing, sweat flying, one foot
kicking, fist shaking — screams through a megaphone pressed right against
the ear of an enormous orange cat sprawled belly-up on a rug. The cat,
tongue lolling out and sleep bubbles drifting up, has simply folded that
ear shut over the megaphone and kept on sleeping. No text anywhere in the
picture; the clock face has tick marks only.

`main.py` is pure Python 3 standard library (no Pillow): a small
supersampling rasterizer (ellipses, polygons, capsules, arcs) that renders
the scene at 2048x2048, downsamples to 1024x1024, and writes the PNG by
hand with `zlib` + `struct` to `/output/entry.png` (falling back to
`./entry.png`). Deterministic, ~10 seconds.

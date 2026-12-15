# makefun-deny-everything

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/hassh353/makefun-deny-everything/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/hassh353/makefun-deny-everything/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

Entry for the make.fun bounty **"Deny Everything: The Golden Retriever Sofa
Cushion Contest"** — one editorial cartoon, drawn entirely in code.

## The scene

A golden retriever sits bolt upright and deeply pleased with itself in the
middle of an exploded sofa cushion, front paws planted proudly on top of
the stuffing pile. Behind it, a teal sofa is ripped open in four places,
pale upholstery flaps hanging out of every tear, stuffing bulging and
spilling down the cushions. White fluff is piled around its paws, draped
over torn cushion-cover scraps with the stitching still on them, small
wisps still drifting near the wreckage — and stuck to the suspect: one puff
on its head like a wig, one on each ear. The dog's eyes are half-lidded
(one lid much heavier than the other, brows at unequal heights), pupils
slid hard sideways away from the evidence, chin up, mouth curled into a
long one-sided smirk. Red collar, gold tag: a respectable household dog.
It did nothing. It saw nothing. It denies everything. There is no text
anywhere in the image.

## Why it works

- **Readable at a glance:** gold dog, teal sofa, white stuffing — three bold
  shapes on a limited palette, staged dead-center and symmetrical.
- **The joke is the posture:** the more proper the sit (straight parallel
  front legs, chest out, chin up), the guiltier it looks against the wreckage.
- **Evidence everywhere:** torn back cushions, shredded armrests, ripped seat
  cushions, cushion-cover scraps in the pile, fluff on the dog itself.
- **Expressive charm:** uneven heavy lids and brows, a white-sclera
  sideways glance, a long asymmetric smirk with a cheek crease, and the
  fluff wig sell smug innocence without a single word.

## How to run

Pure Python 3 standard library (`math`, `os`, `struct`, `zlib`) — no PIL, no
dependencies. The image is painted on a supersampled 2x raster buffer
(ellipses, polygons, rounded rectangles, thick arcs) and downscaled for
anti-aliasing; the PNG is written by hand via `zlib` + `struct`.

```sh
python3 main.py
```

Writes one 1024x1024 PNG (≤ 1 MiB) to `/output/entry.png` when `/output`
exists, otherwise to `./output/entry.png` relative to the current directory.

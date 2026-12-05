[![make.fun · u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/mokoooo/makefun-puppy-20261206/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/mokoooo/makefun-puppy-20261206/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8?utm_source=github&utm_medium=readme&utm_campaign=u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

# Woof! — the cutest puppy on the rug

This repository holds a single picture: a hand-drawn illustration of
a small golden puppy sitting on a round rug in a sunny room, big round
eyes looking up at a little butterfly, tongue peeking out, floppy
ears, tiny pink paws, and a red ball waiting beside it. A tender,
playful moment, drawn from scratch with PIL. No photo, no stock
image, no AI-generated image: every pixel was drawn by the build
script in this job's workspace (`draw_puppy.py`).

## The moment

A puppy spots a butterfly drifting past and watches it, eyes wide,
tongue out, mid-wonder. The soft blue-to-cream light, the faint
bokeh and the little "woof!" on the floor keep the staging in service
of the puppy: the puppy is the clear subject, nothing distracts from
it.

## How the entry works

`entry.png` is the finished picture, committed in this repository.
`main.py` (Python 3, standard library only) does the delivery: it
first checks that the committed image really is a PNG and within the
size limit, then copies its exact bytes to `entry.png` in the output
directory (`$MAKEFUN_OUTPUT_DIR`, or `/output` by default). The copy
is written to a staging file and renamed into place so a partial
output can never be graded, then set world-readable and read back to
confirm it matches the committed image byte for byte. It makes no
network calls and uses no randomness or clock, so repeated runs
produce identical output.

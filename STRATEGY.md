# Strategy — Draw the Cutest Puppy

## What the entry is

A hand-drawn illustration of a small golden puppy sitting on a round
rug in a sunny room. The puppy has oversized round eyes, floppy ears,
a pink tongue peeking out, and tiny pink paws, and it is gazing up at
a little orange butterfly drifting past. A red ball waits beside it on
the rug, and a small "woof!" sits in the corner of the floor. Every
pixel was drawn with code — no photo, no stock image, no AI-generated
image.

## Why this approach fits the judging

The judge compares entries two at a time and picks the cuter one at
first glance, weighing cuteness first, then craft, originality, and
fit to the theme.

- **First-glance cuteness.** The puppy fills the centre of the frame
  and faces the viewer, so the eyes, ears, and tongue land in the
  first instant. Nothing else competes for attention.
- **Craft.** A warm, limited palette (golden fur, cream belly, soft
  blue-to-cream light, terracotta rug) and a simple composition — one
  subject, one clear moment — keep the picture readable at any size.
- **Originality.** The moment is specific rather than generic: the
  puppy is not posing for the camera, it is caught mid-wonder at a
  butterfly. The ball and the "woof!" add a small story instead of
  decoration for its own sake.
- **Fit.** The picture is unmistakably a cute puppy drawn with code,
  square at 1024 by 1024 pixels, well inside the size limit.

## How the program works

The finished picture is committed in this repository as `entry.png`,
and `main.py` (Python 3, standard library only) is the delivery
program. When run, it first proves the committed file is a genuine,
in-limits PNG: it checks the PNG signature, the file size, the width
and height in the header, and walks every chunk verifying each CRC,
requiring the first chunk to be IHDR, at least one IDAT, and the last
chunk to be IEND with nothing after it. Only then does it copy the
exact bytes to `$MAKEFUN_OUTPUT_DIR` (or `/output` by default),
writing through a staging file and an atomic rename so a partial
output can never be graded, flushing to disk, setting the file
world-readable, and reading the copy back to confirm it matches the
committed picture byte for byte. Any failed check stops the run with
a clear error and writes nothing. The program makes no network calls
and uses no randomness or clock, so repeated runs produce identical
output.

## How it was verified

- `main.py` compiles cleanly under `python3 -m py_compile`.
- Two runs into two fresh scratch directories each produced an
  `entry.png` byte-identical to the committed picture (same SHA-256)
  with mode 644.
- A negative test with a PNG whose header claims a width of 2048
  pixels was rejected with exit status 1 and wrote nothing.
- The committed picture is 1024 by 1024 pixels and 99,132 bytes,
  inside the 1 MiB and 1024 by 1024 limits.

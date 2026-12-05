"""Deliver the finished puppy picture to the grader's output directory.

The picture itself -- a hand-drawn illustration of a golden puppy
sitting on a rug, watching a butterfly with its tongue peeking out --
is already finished and committed in this repository as ``entry.png``.
This program draws nothing and changes nothing: it only checks that
the committed picture is a whole, genuine PNG inside the size limit,
then lays its exact bytes down as ``entry.png`` in the grader's
output directory and reads the copy back to prove it matches the
original byte for byte.

Standard library only. No network, no randomness, no clock: repeated
runs produce identical output.
"""

import os
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
PICTURE_NAME = "entry.png"
OUTPUT_MODE = 0o644


def fail(message):
    """Report a clean, named failure and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_png_structure(blob):
    """Walk the PNG chunk structure and confirm the picture is whole.

    Every chunk's CRC is checked against its type and data, the chunk
    sequence must be well-formed (IHDR first, at least one IDAT, IEND
    last), and the file must end exactly at the end of the IEND chunk
    with no trailing bytes.
    """
    offset = len(PNG_SIGNATURE)
    first_chunk = True
    saw_idat = False
    saw_iend = False
    while offset < len(blob):
        if offset + 8 > len(blob):
            fail("committed picture is truncated inside a chunk header")
        size = struct.unpack(">I", blob[offset:offset + 4])[0]
        kind = blob[offset + 4:offset + 8]
        payload_start = offset + 8
        payload_end = payload_start + size
        if payload_end + 4 > len(blob):
            fail(
                "committed picture is truncated inside a "
                f"{kind.decode('latin-1')} chunk"
            )
        recorded_crc = struct.unpack(">I", blob[payload_end:payload_end + 4])[0]
        computed_crc = zlib.crc32(blob[offset + 4:payload_end]) & 0xFFFFFFFF
        if recorded_crc != computed_crc:
            fail(
                "committed picture has a bad CRC in its "
                f"{kind.decode('latin-1')} chunk"
            )
        if first_chunk and kind != b"IHDR":
            fail("committed picture does not start with an IHDR chunk")
        first_chunk = False
        if kind == b"IHDR":
            if size < 8:
                fail("committed picture has a malformed IHDR chunk")
            width, height = struct.unpack(
                ">II", blob[payload_start:payload_start + 8]
            )
            if width > 1024 or height > 1024:
                fail(
                    f"committed picture is {width}x{height}, "
                    "over the 1024x1024 dimension limit"
                )
        if kind == b"IDAT":
            saw_idat = True
        if kind == b"IEND":
            saw_iend = True
            if payload_end + 4 != len(blob):
                fail("committed picture has trailing bytes after IEND")
            break
        offset = payload_end + 4
    if not saw_iend:
        fail("committed picture has no IEND chunk")
    if not saw_idat:
        fail("committed picture has no IDAT chunk")


def load_committed_picture(repo_dir):
    """Read the picture shipped in this repository and sanity-check it."""
    picture = repo_dir / PICTURE_NAME
    try:
        blob = picture.read_bytes()
    except FileNotFoundError:
        fail(f"committed picture {picture} is missing from the repository")
    except OSError as exc:
        fail(f"could not read committed picture {picture}: {exc}")
    if not blob.startswith(PNG_SIGNATURE):
        fail("committed picture is not a PNG file (bad signature)")
    if len(blob) > MAX_BYTES:
        fail(
            f"committed picture is {len(blob)} bytes, "
            f"over the {MAX_BYTES}-byte limit"
        )
    check_png_structure(blob)
    return blob


def find_output_dir():
    """Find the grader's output directory and make sure it exists."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    folder = Path(chosen)
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        fail(f"could not create output directory {folder}: {exc}")
    return folder


def deliver_picture(blob, folder):
    """Write the picture atomically, then make it world-readable."""
    target = folder / PICTURE_NAME
    staging = folder / (PICTURE_NAME + ".staging")
    try:
        with open(staging, "wb") as handle:
            handle.write(blob)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(staging, target)
    except OSError as exc:
        try:
            staging.unlink(missing_ok=True)
        except OSError:
            pass
        fail(f"could not write output picture {target}: {exc}")
    try:
        os.chmod(target, OUTPUT_MODE)
    except OSError as exc:
        fail(f"could not set permissions on output picture {target}: {exc}")
    return target


def verify_copy(blob, target):
    """Read the delivered picture back and compare it with the original."""
    try:
        delivered = target.read_bytes()
    except OSError as exc:
        fail(f"could not read back output picture {target}: {exc}")
    if delivered != blob:
        fail("output picture does not match the committed picture")


def main():
    repo_dir = Path(__file__).resolve().parent
    blob = load_committed_picture(repo_dir)
    folder = find_output_dir()
    target = deliver_picture(blob, folder)
    verify_copy(blob, target)
    print(f"wrote {target} ({len(blob)} bytes)")


if __name__ == "__main__":
    main()

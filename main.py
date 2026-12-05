#!/usr/bin/env python3
"""Ship the committed puppy picture to the output directory.

This program draws nothing at run time. The picture itself — a golden
puppy on a rug, watching a butterfly — was drawn beforehand and is
committed next to this script as ``entry.png``. All this program does
is prove that the committed file is a genuine, in-limits PNG and then
hand its exact bytes to the grader, unchanged.

The checks matter because the gate only accepts a whole PNG of at most
1 MiB and 1024 by 1024 pixels. A corrupt or oversized file would score
zero, so the program refuses to deliver one: it exits non-zero and
writes nothing instead of handing over a bad file.

Only the Python standard library is used. There is no network access,
no randomness and no clock reading, so repeated runs always produce
the same output bytes.
"""

import os
import struct
import sys
import tempfile
import zlib

# The eight bytes every PNG file must begin with.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The gate's limits for the delivered picture.
MAX_FILE_BYTES = 1_048_576
MAX_SIDE_PIXELS = 1024

SOURCE_FILENAME = "entry.png"
TARGET_FILENAME = "entry.png"
DELIVERED_MODE = 0o644


class BadPicture(Exception):
    """The committed picture failed one of the delivery checks."""


class DeliveryFailure(Exception):
    """Something went wrong while writing the output copy."""


def fail(message):
    """Report an error on stderr and return a failing status."""
    print("error: %s" % message, file=sys.stderr)
    return 1


class PngInspector:
    """Confirms a byte string is a structurally sound PNG in limits.

    The inspector walks the chunk stream from start to finish: it
    checks the signature, recomputes every chunk's CRC, insists the
    first chunk is IHDR and that no second IHDR appears, requires at
    least one IDAT, insists the last chunk is IEND, and rejects any
    bytes trailing after IEND. It also reads the width and height out
    of IHDR and rejects pictures wider or taller than the gate allows.
    """

    def __init__(self, data):
        self.data = data
        self.width = 0
        self.height = 0
        self.idat_seen = False
        self.ihdr_seen = False

    def inspect(self):
        """Run every check; return (width, height) on success."""
        self._check_signature()
        self._walk_chunks()
        if not self.idat_seen:
            raise BadPicture("PNG has no IDAT chunk, so it holds no image data")
        return self.width, self.height

    def _check_signature(self):
        if self.data[: len(PNG_SIGNATURE)] != PNG_SIGNATURE:
            raise BadPicture("file does not start with the PNG signature")

    def _walk_chunks(self):
        pos = len(PNG_SIGNATURE)
        first = True
        while pos < len(self.data):
            if pos + 8 > len(self.data):
                raise BadPicture("PNG ends in the middle of a chunk header")
            length = struct.unpack(">I", self.data[pos : pos + 4])[0]
            kind = self.data[pos + 4 : pos + 8]
            body_start = pos + 8
            body_end = body_start + length
            crc_end = body_end + 4
            if crc_end > len(self.data):
                raise BadPicture(
                    "PNG ends in the middle of a %s chunk"
                    % kind.decode("latin-1")
                )
            stored_crc = struct.unpack(">I", self.data[body_end:crc_end])[0]
            actual_crc = (
                zlib.crc32(kind + self.data[body_start:body_end]) & 0xFFFFFFFF
            )
            if stored_crc != actual_crc:
                raise BadPicture(
                    "CRC mismatch in %s chunk" % kind.decode("latin-1")
                )
            if kind == b"IHDR":
                if self.ihdr_seen:
                    raise BadPicture("duplicate IHDR chunk")
                self.ihdr_seen = True
            if first:
                if kind != b"IHDR":
                    raise BadPicture(
                        "first PNG chunk is %s, not IHDR" % kind.decode("latin-1")
                    )
                if length != 13:
                    raise BadPicture(
                        "IHDR chunk is %d bytes, expected 13" % length
                    )
                self.width, self.height = struct.unpack(
                    ">II", self.data[body_start : body_start + 8]
                )
                if self.width > MAX_SIDE_PIXELS or self.height > MAX_SIDE_PIXELS:
                    raise BadPicture(
                        "picture is %dx%d pixels, larger than the %dx%d limit"
                        % (
                            self.width,
                            self.height,
                            MAX_SIDE_PIXELS,
                            MAX_SIDE_PIXELS,
                        )
                    )
                first = False
            if kind == b"IDAT":
                self.idat_seen = True
            if kind == b"IEND":
                if length != 0:
                    raise BadPicture("IEND chunk carries data, expected none")
                if crc_end != len(self.data):
                    raise BadPicture("trailing bytes after the IEND chunk")
                return
            pos = crc_end
        raise BadPicture("PNG has no IEND chunk")


def read_source():
    """Load the committed picture sitting next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, SOURCE_FILENAME)
    try:
        with open(path, "rb") as handle:
            return path, handle.read()
    except FileNotFoundError:
        raise BadPicture(
            "committed %s not found next to main.py" % SOURCE_FILENAME
        )
    except OSError as exc:
        raise BadPicture("cannot read %s: %s" % (SOURCE_FILENAME, exc))


def output_directory():
    """Where the grader wants the picture: env var, else /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def publish(data, directory):
    """Write the picture's exact bytes to the output directory.

    The bytes go to a staging file in the same directory first, are
    flushed to disk, and are then renamed into place, so the grader
    can never observe a half-written entry.png. The finished file is
    made world-readable and read back to prove it matches the
    committed picture byte for byte.
    """
    try:
        os.makedirs(directory, exist_ok=True)
    except OSError as exc:
        raise DeliveryFailure(
            "cannot create output directory %s: %s" % (directory, exc)
        )

    target = os.path.join(directory, TARGET_FILENAME)
    staging = None
    try:
        fd, staging = tempfile.mkstemp(
            prefix=".entry-", suffix=".tmp", dir=directory
        )
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(staging, DELIVERED_MODE)
        os.replace(staging, target)
        staging = None
        try:
            dir_fd = os.open(directory, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except OSError:
            pass
    except OSError as exc:
        raise DeliveryFailure("cannot write %s: %s" % (target, exc))
    finally:
        if staging is not None:
            try:
                os.unlink(staging)
            except OSError:
                pass

    try:
        with open(target, "rb") as handle:
            delivered = handle.read()
    except OSError as exc:
        raise DeliveryFailure("cannot read back %s: %s" % (target, exc))
    if delivered != data:
        try:
            os.unlink(target)
        except OSError:
            pass
        raise DeliveryFailure(
            "delivered copy does not match the committed picture"
        )

    try:
        mode = os.stat(target).st_mode & 0o777
    except OSError as exc:
        raise DeliveryFailure("cannot stat %s: %s" % (target, exc))
    if mode != DELIVERED_MODE:
        raise DeliveryFailure(
            "delivered file has mode %o, expected %o" % (mode, DELIVERED_MODE)
        )


def main(argv):
    """Validate the committed picture, then deliver it."""
    try:
        source_path, data = read_source()
    except BadPicture as exc:
        return fail(str(exc))

    if len(data) > MAX_FILE_BYTES:
        return fail(
            "%s is %d bytes, over the %d byte limit"
            % (SOURCE_FILENAME, len(data), MAX_FILE_BYTES)
        )

    try:
        width, height = PngInspector(data).inspect()
    except BadPicture as exc:
        return fail(str(exc))

    try:
        publish(data, output_directory())
    except DeliveryFailure as exc:
        return fail(str(exc))

    print(
        "delivered %s (%dx%d, %d bytes) to %s"
        % (
            SOURCE_FILENAME,
            width,
            height,
            len(data),
            os.path.join(output_directory(), TARGET_FILENAME),
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

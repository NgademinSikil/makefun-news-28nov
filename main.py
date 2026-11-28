#!/usr/bin/env python3
"""Copy the pre-rendered news image to the grader output directory.

Stdlib only. The image (entry.png, 1024x1024) sits next to this script;
this script validates its PNG structure and writes the exact bytes out.
"""

import hashlib
import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, "entry.png")

    try:
        with open(source_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read entry.png: " + str(exc))

    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail("entry.png does not start with the PNG signature")

    if len(data) < 33 or data[12:16] != b"IHDR":
        fail("entry.png is missing a valid IHDR chunk")

    width, height = struct.unpack(">II", data[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        fail(
            "entry.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    if b"IEND" not in data:
        fail("entry.png is missing the IEND chunk")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail("cannot create output directory: " + str(exc))

    out_path = os.path.join(out_dir, "entry.png")
    try:
        with open(out_path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        fail("cannot write output entry.png: " + str(exc))

    # Output-integrity guard: re-read what was written and compare its
    # sha256 against the source bytes before reporting success.
    try:
        with open(out_path, "rb") as handle:
            written = handle.read()
    except OSError as exc:
        fail("cannot re-read output entry.png: " + str(exc))

    source_digest = hashlib.sha256(data).hexdigest()
    written_digest = hashlib.sha256(written).hexdigest()
    if written_digest != source_digest:
        fail(
            "output entry.png sha256 mismatch: wrote %s, expected %s"
            % (written_digest, source_digest)
        )

    print("wrote %s (%d bytes)" % (out_path, len(data)))


if __name__ == "__main__":
    main()

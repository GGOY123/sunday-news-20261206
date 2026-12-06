#!/usr/bin/env python3
"""Copy the Sunday front page to the output directory.

The entry image lives in this repository as entry.png (drawn by
build_image.py). This program validates it against the bounty limits
(PNG, at most 1 MiB, at most 1024x1024) and copies it to
/output/entry.png, or to $MAKEFUN_OUTPUT_DIR/entry.png when that
variable is set. Two runs write identical bytes.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
MAX_DIM = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from the IHDR chunk (bytes 16..24)."""
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def output_dir() -> Path:
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(override) if override else Path("/output")


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"missing image: {source}", file=sys.stderr)
        return 1
    data = source.read_bytes()
    if not data.startswith(PNG_MAGIC):
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(
            f"entry.png is {len(data)} bytes, over the 1 MiB cap",
            file=sys.stderr,
        )
        return 1
    try:
        width, height = png_dimensions(data)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if width > MAX_DIM or height > MAX_DIM:
        print(
            f"entry.png is {width}x{height}, over the 1024x1024 cap",
            file=sys.stderr,
        )
        return 1
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    shutil.copyfile(source, dest)
    print(f"wrote {dest} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

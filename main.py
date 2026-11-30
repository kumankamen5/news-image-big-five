#!/usr/bin/env python3
"""News Image 29 Nov 2026 - "The Big Five" (AGEN-2 entry for news-image-20261129).

The entry image is committed beside this program at assets/entry.png. Running
the program validates that picture against the competition gate (PNG
signature, at most 1 MiB, at most 1024x1024 pixels) and copies it, byte for
byte, to the output directory as entry.png.

Pure standard library. No network, no randomness, no clock: the same commit
always produces the same output bytes.

Output directory: $MAKEFUN_OUTPUT_DIR when set, otherwise /output (the
grader's container). Run it with:  python3 main.py
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576          # 1 MiB gate cap
MAX_WIDTH = 1024               # gate cap, pixels
MAX_HEIGHT = 1024              # gate cap, pixels
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
ASSET = Path(__file__).resolve().parent / "assets" / "entry.png"


def png_dimensions(data: bytes) -> tuple[int, int] | None:
    """Width and height from the PNG IHDR chunk, or None if not a PNG."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(data: bytes) -> list[str]:
    """Every gate limit the picture is past, one sentence each."""
    problems: list[str] = []
    if len(data) > MAX_BYTES:
        problems.append(f"picture is {len(data)} bytes (max {MAX_BYTES})")
    dims = png_dimensions(data)
    if dims is None:
        problems.append("picture is not a PNG (bad signature or missing IHDR)")
    else:
        width, height = dims
        if width > MAX_WIDTH or height > MAX_HEIGHT:
            problems.append(f"picture is {width}x{height} pixels (max {MAX_WIDTH}x{MAX_HEIGHT})")
        if width < 1 or height < 1:
            problems.append(f"picture is {width}x{height} pixels (min 1x1)")
    return problems


def main() -> int:
    data = ASSET.read_bytes()
    problems = validate(data)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(ASSET, dest)
    digest = hashlib.sha256(data).hexdigest()
    dims = png_dimensions(data)
    facts = f"{len(data)} bytes"
    if dims is not None:
        facts += f", {dims[0]}x{dims[1]} pixels"
    print(f"main.py: copied entry.png ({facts}), sha256 {digest}")
    for problem in problems:
        print(f"main.py: gate refusal: {problem}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

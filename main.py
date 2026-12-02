#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown - entry 1.

Writes the AI-generated kitten picture (kitten.png, shipped in this repo)
to /output/entry.png after verifying it is a whole PNG inside the gate:
at most 1 MiB and at most 1024x1024 pixels.
"""

import hashlib
import struct
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_DIM = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    if data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk")
    if not data.rstrip(b"\x00").endswith(b"IEND\xaeB`\x82"):
        raise ValueError("PNG is truncated: no IEND trailer")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> None:
    source = Path(__file__).resolve().parent / "kitten.png"
    data = source.read_bytes()
    width, height = png_dimensions(data)
    if len(data) > MAX_BYTES:
        raise ValueError(f"image too large: {len(data)} bytes > {MAX_BYTES}")
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"image too big: {width}x{height} > {MAX_DIM}x{MAX_DIM}")
    sha = hashlib.sha256(data).hexdigest()
    out_dir = Path("/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    out_path.write_bytes(data)
    check = out_path.read_bytes()
    if check != data:
        raise ValueError("written file does not match source")
    print(f"kitten.png: {width}x{height}, {len(data)} bytes, sha256 {sha}")
    print(f"wrote {out_path} ({len(check)} bytes) - verified identical")


if __name__ == "__main__":
    main()

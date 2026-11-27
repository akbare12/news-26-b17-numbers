#!/usr/bin/env python3
"""news-image-20261126 entry program (b17, numbers, layout V15).

Copies the pre-rendered entry.png (built at build time by gen.py with
Pillow) into MAKEFUN_OUTPUT_DIR. Standard library only: the grader runs
with nothing installed, so this file must never import Pillow, numpy or
any third-party package. The program is deterministic: it copies bytes,
so both grader runs produce identical output.
"""
import hashlib
import os
import shutil
import sys


ENTRY_NAME = "entry.png"
MAX_BYTES = 1048576  # 1 MiB cap from the bounty gate
MAX_SIDE = 1024  # 1024x1024 cap from the bounty gate


def _repo_root():
    """Directory holding this file; the repo root at grade time."""
    return os.path.dirname(os.path.abspath(__file__))


def _output_dir():
    """Grader output dir, or a local 'out' fallback for manual runs."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "out")


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _png_dimensions(path):
    """Read width/height from the PNG IHDR chunk (no image library)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    return width, height


def _check_source(src):
    """Gate the source image the same way the bounty gate does."""
    if not os.path.isfile(src):
        raise FileNotFoundError("missing entry image next to main.py: " + src)
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        raise ValueError("entry.png exceeds 1 MiB: %d bytes" % size)
    if size <= 0:
        raise ValueError("entry.png is empty")
    width, height = _png_dimensions(src)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("entry.png exceeds 1024x1024: %dx%d" % (width, height))
    if width <= 0 or height <= 0:
        raise ValueError("entry.png has invalid dimensions")
    return size, width, height


def main(argv):
    """Copy entry.png to the output dir and verify the copy byte for byte.

    No rendering happens here: the image is fixed at build time, so the
    two grader runs can only ever produce the same bytes.
    """
    src = os.path.join(_repo_root(), ENTRY_NAME)
    out_dir = _output_dir()
    dst = os.path.join(out_dir, ENTRY_NAME)
    size, width, height = _check_source(src)
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != size:
        raise ValueError("copied entry.png has the wrong size")
    if _sha256(src) != _sha256(dst):
        raise ValueError("copied entry.png does not match the source bytes")
    sys.stdout.write(
        "copied %s (%d bytes, %dx%d) to %s\n" % (ENTRY_NAME, size, width, height, dst)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

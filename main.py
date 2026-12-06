#!/usr/bin/env python3
"""Entry for make.fun news-image-20261206.

Copies the pre-drawn front page (entry.png, built at build time by
draw.py from the verified news of Sunday 6 December 2026) to the
output directory as entry.png. Standard library only; no network.
"""
import os
import shutil
import sys


PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as fh:
        head = fh.read(len(PNG_MAGIC))
    if head != PNG_MAGIC:
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    size = os.path.getsize(target)
    if size > MAX_BYTES:
        print(f"entry.png is {size} bytes, over the 1 MiB cap",
              file=sys.stderr)
        return 1
    print(f"wrote {target} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

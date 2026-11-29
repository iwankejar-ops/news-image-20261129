"""News-image entry: copy the entry image to the output directory.

The image is entry.png beside this file: a one-page newspaper front page
summing up Sunday 29 November 2026 in six verified stories, drawn by
draw_image.py (pure Pillow, no network, no downloaded images).

The grader runs this program twice; both runs must write the same bytes,
so this is a plain copy. Standard library only.
"""

import hashlib
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def _md5(path):
    with open(path, "rb") as fh:
        return hashlib.md5(fh.read()).hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        raise FileNotFoundError("entry.png is missing next to main.py")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        raise IOError("copied entry.png differs in size from the source")
    if _md5(dst) != _md5(src):
        raise IOError("copied entry.png differs in bytes from the source")


if __name__ == "__main__":
    main()

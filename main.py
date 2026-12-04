#!/usr/bin/env python3
"""news-image-20261204, akun 3 (fansevanoo): copies entry.png to /output.

Stdlib only, no network. The image is drawn by build.py; this program
just places the committed bytes at /output/entry.png.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    dst = "/output/entry.png"
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(src, dst)
    print("wrote", dst)


if __name__ == "__main__":
    main()

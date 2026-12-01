#!/usr/bin/env python3
"""Write a manifest (filename, path, bytes, sha256, mtime) for every file under a folder.

Usage: python3 inventory.py FOLDER --out MANIFEST.csv [--set LABEL] [--ext .jpg,.png,...] [--append]
Prints only a count. Never prints the listing (protects agent context).
"""
import argparse, csv, hashlib, os, sys
from datetime import datetime, timezone

IMAGE_EXT = ".jpg,.jpeg,.png,.tif,.tiff,.heic,.webp,.gif,.bmp,.pdf"


def sha256(path, buf=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(buf):
            h.update(chunk)
    return h.hexdigest()


def walk(folder, exts, skip_dirs=("_duplicates_to_review",)):
    for dp, dns, fns in os.walk(folder):
        dns[:] = sorted(d for d in dns if d not in skip_dirs and not d.startswith("."))
        for fn in sorted(fns):
            if fn.startswith("."):
                continue
            if exts and os.path.splitext(fn)[1].lower() not in exts:
                continue
            yield os.path.join(dp, fn)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--out", required=True)
    ap.add_argument("--set", default="", help="label for this source set, e.g. orig, folderA")
    ap.add_argument("--ext", default=IMAGE_EXT, help="comma list of extensions; empty for all files")
    ap.add_argument("--append", action="store_true")
    a = ap.parse_args()
    exts = {e.strip().lower() for e in a.ext.split(",") if e.strip()}
    new = not (a.append and os.path.exists(a.out))
    n = 0
    with open(a.out, "a" if not new else "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["source_set", "filename", "path", "bytes", "sha256", "mtime"])
        for p in walk(a.folder, exts):
            st = os.stat(p)
            w.writerow([a.set, os.path.basename(p), os.path.abspath(p), st.st_size, sha256(p),
                        datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(timespec="seconds")])
            n += 1
    print(f"inventoried {n} files -> {a.out}")


if __name__ == "__main__":
    main()

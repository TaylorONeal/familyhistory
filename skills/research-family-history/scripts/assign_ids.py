#!/usr/bin/env python3
"""Assign stable catalog IDs in capture order and write the ID map.

Usage: python3 assign_ids.py FOLDER --prefix SB1 --out ID_MAP.csv [--start 1]

Order: EXIF DateTimeOriginal if Pillow is available, else a timestamp in the filename
(IMG_20240102_130405, PXL_20240102_130405123, 2024-01-02 13.04.05), else file mtime.
Refuses to overwrite an existing map (IDs must never change). To add late images,
use --append: existing IDs are kept and new files continue the sequence.
"""
import argparse, csv, hashlib, os, re, sys
from datetime import datetime

EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".heic", ".webp", ".gif", ".bmp"}
TS = re.compile(r"(20\d{2}|19\d{2})[-_.]?(\d{2})[-_.]?(\d{2})[ _T-]?(\d{2})[-_.:]?(\d{2})[-_.:]?(\d{2})")


def capture_time(p):
    try:
        from PIL import Image
        with Image.open(p) as im:
            exif = im.getexif()
            v = exif.get_ifd(0x8769).get(36867) or exif.get(306)
            if v:
                return datetime.strptime(str(v)[:19], "%Y:%m:%d %H:%M:%S"), "exif"
    except Exception:
        pass
    m = TS.search(os.path.basename(p))
    if m:
        try:
            return datetime(*map(int, m.groups())), "filename"
        except ValueError:
            pass
    return datetime.fromtimestamp(os.path.getmtime(p)), "mtime"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder"); ap.add_argument("--prefix", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--start", type=int, default=1); ap.add_argument("--append", action="store_true")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Z][A-Z0-9]{1,7}", a.prefix):
        sys.exit("prefix must be 2-8 uppercase letters/digits starting with a letter, e.g. SB1")
    existing = {}
    if os.path.exists(a.out):
        if not a.append:
            sys.exit(f"{a.out} exists. IDs must never change. Use --append to add new files.")
        with open(a.out, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                existing[os.path.abspath(r["original_path"])] = r
    paths = []
    for dp, dns, fns in os.walk(a.folder):
        dns[:] = sorted(d for d in dns if not d.startswith((".", "_")))
        paths += [os.path.join(dp, fn) for fn in fns if not fn.startswith(".") and os.path.splitext(fn)[1].lower() in EXT]
    new = [p for p in paths if os.path.abspath(p) not in existing]
    timed = sorted(((capture_time(p), p) for p in new), key=lambda t: (t[0][0], os.path.basename(t[1])))
    nums = [int(r["image_id"].split("-")[1]) for r in existing.values()] or [a.start - 1]
    n = max(nums) + 1
    mode = "a" if existing else "w"
    with open(a.out, mode, newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if mode == "w":
            w.writerow(["image_id", "original_filename", "original_path", "capture_time", "capture_basis", "sha256"])
        for (ts, basis), p in timed:
            w.writerow([f"{a.prefix}-{n:04d}", os.path.basename(p), os.path.abspath(p), ts.isoformat(), basis, sha256(p)])
            n += 1
    print(f"assigned {len(timed)} new IDs ({len(existing)} kept) -> {a.out}")


if __name__ == "__main__":
    main()

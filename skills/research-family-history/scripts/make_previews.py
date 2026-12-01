#!/usr/bin/env python3
"""Make downscaled, orientation-corrected previews named by catalog ID, for agents to view.

Usage: python3 make_previews.py --map ID_MAP.csv --out PREVIEW_DIR [--max 1000] [--quality 80]
       python3 make_previews.py --crop ORIGINAL --box L,T,R,B [--rotate 90] --out CROP.jpg [--max 1600]

Originals are opened read-only and never modified. Requires Pillow (pip install Pillow).
On macOS without Pillow:  sips -Z 1000 in.jpg --out out.jpg
With ImageMagick:          magick in.jpg -auto-orient -resize 1000x1000\\> out.jpg
"""
import argparse, csv, os, sys

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is required: pip install Pillow (or use sips / ImageMagick, see --help)")


def shrink(im, maxpx):
    im = ImageOps.exif_transpose(im)
    im.thumbnail((maxpx, maxpx))
    return im.convert("RGB") if im.mode not in ("RGB", "L") else im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map"); ap.add_argument("--out", required=True)
    ap.add_argument("--max", type=int, default=1000); ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--crop"); ap.add_argument("--box"); ap.add_argument("--rotate", type=int, default=0)
    ap.add_argument("--force", action="store_true", help="rebuild previews that already exist")
    a = ap.parse_args()
    if a.crop:
        l, t, r, b = map(int, a.box.split(","))
        with Image.open(a.crop) as im:
            c = ImageOps.exif_transpose(im).crop((l, t, r, b))
            if a.rotate:
                c = c.rotate(a.rotate, expand=True)
            c = shrink(c, max(a.max, 1)); c.save(a.out, quality=90)
        print(f"crop -> {a.out} {c.size[0]}x{c.size[1]}"); return
    if not a.map:
        sys.exit("--map is required unless --crop is used")
    os.makedirs(a.out, exist_ok=True)
    made = skipped = failed = 0
    with open(a.map, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            dest = os.path.join(a.out, f"{r['image_id']}.jpg")
            if os.path.exists(dest) and not a.force:
                skipped += 1; continue
            try:
                with Image.open(r["original_path"]) as im:
                    shrink(im, a.max).save(dest, quality=a.quality)
                made += 1
            except Exception as e:  # keep going; report count only
                failed += 1
                with open(os.path.join(a.out, "_failures.txt"), "a") as log:
                    log.write(f"{r['image_id']}\t{r['original_path']}\t{e}\n")
    print(f"previews made {made}, skipped {skipped}, failed {failed} -> {a.out}")


if __name__ == "__main__":
    main()

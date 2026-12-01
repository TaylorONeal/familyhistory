#!/usr/bin/env python3
"""Split an ID map into small CATALOG batches with CONTEXT neighbors for subagents.

Usage: python3 make_batches.py --map ID_MAP.csv --previews PREVIEW_DIR --out BATCH_DIR
                               [--size 8] [--context 2] [--only ID,ID,...] [--skip-cataloged CATALOG.csv]

Each batch_NN.txt:
  CATALOG
  SB1-0009 | /full/size/original.jpg | /previews/SB1-0009.jpg
  ...
  CONTEXT
  SB1-0007 | ...      (view only: decide whether a group crosses the edge; never write rows)
"""
import argparse, csv, os


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", required=True); ap.add_argument("--previews", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int, default=8); ap.add_argument("--context", type=int, default=2)
    ap.add_argument("--only"); ap.add_argument("--skip-cataloged")
    a = ap.parse_args()
    with open(a.map, newline="", encoding="utf-8") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: r["image_id"])
    ids = [r["image_id"] for r in rows]
    by = {r["image_id"]: r for r in rows}
    todo = ids
    if a.only:
        want = {x.strip() for x in a.only.split(",")}
        todo = [i for i in ids if i in want]
    if a.skip_cataloged and os.path.exists(a.skip_cataloged):
        with open(a.skip_cataloged, newline="", encoding="utf-8") as f:
            done = {r["image_id"] for r in csv.DictReader(f)}
        todo = [i for i in todo if i not in done]
    os.makedirs(a.out, exist_ok=True)
    existing = [fn for fn in os.listdir(a.out) if fn.startswith("batch_") and fn.endswith(".txt")]
    start = len(existing) + 1
    line = lambda i: f"{i} | {by[i]['original_path']} | {os.path.join(a.previews, i + '.jpg')}"
    n = 0
    for k in range(0, len(todo), a.size):
        chunk = todo[k:k + a.size]
        lo, hi = ids.index(chunk[0]), ids.index(chunk[-1])
        ctx = [i for i in ids[max(0, lo - a.context):lo] + ids[hi + 1:hi + 1 + a.context] if i not in chunk]
        name = f"batch_{start + n:02d}.txt"
        with open(os.path.join(a.out, name), "w", encoding="utf-8") as f:
            f.write("CATALOG\n" + "\n".join(line(i) for i in chunk) + "\nCONTEXT\n" + "\n".join(line(i) for i in ctx) + "\n")
        n += 1
    print(f"wrote {n} batches covering {len(todo)} images -> {a.out}")


if __name__ == "__main__":
    main()

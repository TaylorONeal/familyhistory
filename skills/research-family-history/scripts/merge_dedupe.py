#!/usr/bin/env python3
"""Merge several image folders into one, setting duplicates aside. Never deletes.

Usage:
  python3 merge_dedupe.py --into MERGED FOLDER_A FOLDER_B [...] --by name|hash
                          [--review MERGED/_duplicates_to_review] [--log DUPLICATES_LOG.csv]
                          [--move] [--dry-run]

Default copies files (sources stay intact). --move moves them instead.
--by name : same filename = duplicate. If the bytes differ, BOTH are kept and the
            second is flagged 'same-name-different-hash' in the review folder for a person to compare.
--by hash : identical bytes = duplicate, whatever the name.
First folder listed wins ties. Prints counts only.
"""
import argparse, csv, hashlib, os, shutil, sys
from datetime import datetime, timezone

EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".heic", ".webp", ".gif", ".bmp", ".pdf"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def files(folder):
    for dp, dns, fns in os.walk(folder):
        dns[:] = sorted(d for d in dns if not d.startswith(".") and not d.startswith("_"))
        for fn in sorted(fns):
            if not fn.startswith(".") and os.path.splitext(fn)[1].lower() in EXT:
                yield os.path.join(dp, fn)


def unique_dest(folder, name):
    base, ext = os.path.splitext(name)
    dest, i = os.path.join(folder, name), 2
    while os.path.exists(dest):
        dest = os.path.join(folder, f"{base}__{i}{ext}")
        i += 1
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--into", required=True)
    ap.add_argument("--by", choices=["name", "hash"], default="name")
    ap.add_argument("--review")
    ap.add_argument("--log")
    ap.add_argument("--move", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    review = a.review or os.path.join(a.into, "_duplicates_to_review")
    log = a.log or os.path.join(a.into, "DUPLICATES_LOG.csv")
    op = shutil.move if a.move else shutil.copy2
    kept_by_name, kept_by_hash = {}, {}
    rows, kept, dup, conflict = [], 0, 0, 0
    if not a.dry_run:
        os.makedirs(a.into, exist_ok=True); os.makedirs(review, exist_ok=True)
    # Pre-index anything already in the merged folder
    if os.path.isdir(a.into):
        for p in files(a.into):
            h = sha256(p); kept_by_name.setdefault(os.path.basename(p), (p, h)); kept_by_hash.setdefault(h, p)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for folder in a.folders:
        for src in files(folder):
            name, h = os.path.basename(src), sha256(src)
            basis = None
            if a.by == "hash" and h in kept_by_hash:
                basis, kept_path = ("same-hash-same-name" if os.path.basename(kept_by_hash[h]) == name else "same-hash-different-name"), kept_by_hash[h]
            elif a.by == "name" and name in kept_by_name:
                kept_path, kh = kept_by_name[name]
                basis = "same-name-same-hash" if kh == h else "same-name-different-hash"
            if basis is None:
                dest = unique_dest(a.into, name)
                if not a.dry_run:
                    op(src, dest)
                kept_by_name[name] = (dest, h); kept_by_hash[h] = dest; kept += 1
                continue
            if basis == "same-name-different-hash":
                conflict += 1
            dest = unique_dest(review, name)
            if not a.dry_run:
                op(src, dest)
            dup += 1
            rows.append([src, kept_path, basis, h, sha256(kept_path) if os.path.exists(kept_path) else "", dest, now, ""])
    if not a.dry_run:
        new = not os.path.exists(log)
        with open(log, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["duplicate_path", "kept_path", "match_basis", "sha256_duplicate", "sha256_kept", "moved_to", "moved_at", "reviewer_decision"])
            w.writerows(rows)
    print(f"{'DRY RUN: ' if a.dry_run else ''}kept {kept}, set aside {dup} "
          f"({conflict} same-name-different-hash need a human look); log -> {log}")


if __name__ == "__main__":
    main()

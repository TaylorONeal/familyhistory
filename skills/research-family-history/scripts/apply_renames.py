#!/usr/bin/env python3
"""Build a filename map from the catalog, then copy or move files into sorted, renamed folders.

Step 1 (build the map, saves nothing else):
  python3 apply_renames.py build --catalog catalog.csv --dest SORTED_ROOT --out FILENAME_MAP.csv
Step 2 (dry run, then apply):
  python3 apply_renames.py apply --map FILENAME_MAP.csv            # dry run: prints counts only
  python3 apply_renames.py apply --map FILENAME_MAP.csv --apply    # copies (default)
  python3 apply_renames.py apply --map FILENAME_MAP.csv --apply --move
Step 3 (update catalog current_path from the map):
  python3 apply_renames.py update-catalog --map FILENAME_MAP.csv --catalog catalog.csv

New filename: <image_id>_<new_name>.<ext>. Groups stay in the folder of their first image.
Never overwrites. Re-hashes every copied or moved file against the map.
"""
import argparse, csv, hashlib, os, shutil, sys, tempfile
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_schema import CATALOG_COLUMNS, file_lock

FOLDERS = {
    "military_doc": "01_military-documents", "certificate": "01_military-documents", "pass_or_id": "05_tickets-programs-passes",
    "letter": "02_letters-telegrams-mail", "envelope": "02_letters-telegrams-mail", "telegram": "02_letters-telegrams-mail", "vmail": "02_letters-telegrams-mail",
    "photo": "03_photographs", "photo_page": "03_photographs", "album_page_mixed": "03_photographs",
    "postcard": "04_postcards", "ticket": "05_tickets-programs-passes", "program": "05_tickets-programs-passes",
    "map": "06_maps", "clipping": "07_clippings", "patch_insignia": "08_insignia-medals-objects", "medal": "08_insignia-medals-objects",
    "object_photo": "08_insignia-medals-objects", "currency_coupon": "09_menus-cards-ephemera", "menu_or_card": "09_menus-cards-ephemera",
    "booklet_page": "09_menus-cards-ephemera", "poem": "10_family-writing-poems-art", "drawing_or_art": "10_family-writing-poems-art",
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def build(a):
    if os.path.exists(a.out):
        sys.exit(f"{a.out} exists; refusing to overwrite a saved map")
    with open(a.catalog, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    first_type = {}
    for r in sorted(rows, key=lambda r: (r.get("group_id") or r["image_id"], int(r.get("group_seq") or 0))):
        if r.get("group_id") and r["group_id"] not in first_type:
            first_type[r["group_id"]] = r["type"]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["image_id", "original_filename", "original_path", "new_filename", "new_path", "sha256", "renamed_at"])
        for r in rows:
            src = r.get("current_path") or r["original_path"]
            ext = os.path.splitext(src)[1].lower()
            t = first_type.get(r.get("group_id"), r["type"])
            new = f"{r['image_id']}_{r['new_name']}{ext}"
            w.writerow([r["image_id"], r["original_filename"], src, new,
                        os.path.join(a.dest, FOLDERS.get(t, "99_other"), new), sha256(src), ""])
    print(f"map of {len(rows)} files saved -> {a.out}. Check it reopens, then run 'apply'.")


def apply(a):
    with open(a.map, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    clash = [r["new_path"] for r in rows if os.path.exists(r["new_path"]) and not r.get("renamed_at")]
    missing = [r["original_path"] for r in rows if not r.get("renamed_at") and not os.path.exists(r["original_path"])]
    todo = [r for r in rows if not r.get("renamed_at")]
    print(f"{len(todo)} to do, {len(rows) - len(todo)} already done, {len(clash)} destination clashes, {len(missing)} sources missing")
    if not a.apply or clash or missing:
        if clash or missing: print("fix clashes/missing first; nothing changed")
        return
    op = shutil.move if a.move else shutil.copy2
    bad = 0
    for r in todo:
        os.makedirs(os.path.dirname(r["new_path"]), exist_ok=True)
        op(r["original_path"], r["new_path"])
        if sha256(r["new_path"]) != r["sha256"]: bad += 1
        r["renamed_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tmp = a.map + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    os.replace(tmp, a.map)
    print(f"done {len(todo)}; hash mismatches {bad}")


def update_catalog(a):
    with open(a.map, newline="", encoding="utf-8") as f:
        m = {r["image_id"]: r["new_path"] for r in csv.DictReader(f) if r.get("renamed_at")}
    lock = os.path.join(os.path.dirname(os.path.abspath(a.catalog)), ".catalog.lock")
    with file_lock(lock):
        with open(a.catalog, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        backup = a.catalog + ".before_rename.csv"
        if not os.path.exists(backup): shutil.copy2(a.catalog, backup)
        n = 0
        for r in rows:
            if r["image_id"] in m: r["current_path"] = m[r["image_id"]]; n += 1
        tmp = a.catalog + ".tmp"
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CATALOG_COLUMNS, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
        os.replace(tmp, a.catalog)
    print(f"updated current_path for {n} rows (backup: {backup})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--catalog", required=True); b.add_argument("--dest", required=True); b.add_argument("--out", required=True)
    p = sub.add_parser("apply"); p.add_argument("--map", required=True); p.add_argument("--apply", action="store_true"); p.add_argument("--move", action="store_true")
    u = sub.add_parser("update-catalog"); u.add_argument("--map", required=True); u.add_argument("--catalog", required=True)
    a = ap.parse_args()
    {"build": build, "apply": apply, "update-catalog": update_catalog}[a.cmd](a)


if __name__ == "__main__":
    main()

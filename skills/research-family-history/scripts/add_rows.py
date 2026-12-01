#!/usr/bin/env python3
"""Validate one batch of first-read catalog rows and append them, all or nothing.

Usage: python3 -I add_rows.py ROWS.json --catalog catalog.csv --batch batch_NN.txt --map ID_MAP.csv

ROWS.json is a JSON list of objects using catalog columns (image_id required).
original_filename / original_path / current_path are filled from the ID map, never by the agent.
Rejects the whole file if: a CATALOG id is missing, a CONTEXT or unknown id appears, an id is
already cataloged, a field is unknown, a required field is empty, a vocabulary is wrong,
new_name is not a slug, group fields are malformed, or text contains an em dash or a note to self.
Appends under a lock so parallel agents cannot interleave. Never use this for corrections.
"""
import argparse, csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_schema import (CATALOG_COLUMNS, AGENT_COLUMNS, REQUIRED, TYPES, DATE_BASIS, REVIEW_STATUS,
                            GROUP_RE, SLUG_RE, NOTE_TO_SELF, NOTE_TO_SELF_TRANSCRIPTION, EM_DASH, relevance_ok, file_lock)


def batch_ids(path):
    text = open(path, encoding="utf-8").read()
    cat, _, ctx = text.partition("\nCONTEXT")
    grab = lambda s: re.findall(r"^([A-Z][A-Z0-9]{1,7}-\d{4}) \|", s, re.M)
    return grab(cat), grab(ctx)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rows"); ap.add_argument("--catalog", required=True)
    ap.add_argument("--batch", required=True); ap.add_argument("--map", required=True)
    a = ap.parse_args()
    with open(a.map, newline="", encoding="utf-8") as f:
        idmap = {r["image_id"]: r for r in csv.DictReader(f)}
    allowed, context = batch_ids(a.batch)
    try:
        rows = json.load(open(a.rows, encoding="utf-8"))
        assert isinstance(rows, list)
    except Exception as e:
        sys.exit(f"REJECTED: {a.rows} is not a JSON list ({e})")
    errs, out, seen = [], [], set()
    lock = os.path.join(os.path.dirname(os.path.abspath(a.catalog)), ".catalog.lock")
    with file_lock(lock):
        have = set()
        if os.path.exists(a.catalog):
            with open(a.catalog, newline="", encoding="utf-8") as f:
                have = {r["image_id"] for r in csv.DictReader(f)}
        for r in rows:
            i = str(r.get("image_id", "?"))
            if i in context: errs.append(f"{i}: CONTEXT image (view only, no row)")
            elif i not in allowed: errs.append(f"{i}: not a CATALOG image of this batch")
            if i not in idmap: errs.append(f"{i}: unknown id"); continue
            if i in have or i in seen: errs.append(f"{i}: already cataloged or repeated")
            seen.add(i)
            for k in r:
                if k not in AGENT_COLUMNS: errs.append(f"{i}: field not allowed: {k}")
            d = {k: ("" if r.get(k) is None else str(r.get(k)).strip()) for k in CATALOG_COLUMNS}
            for k in REQUIRED:
                if not d[k]: errs.append(f"{i}: missing {k}")
            if d["type"] not in TYPES: errs.append(f"{i}: bad type '{d['type']}'")
            if not relevance_ok(d["military_relevance"]): errs.append(f"{i}: military_relevance must start high:/medium:/low:/none")
            if d["date_basis"] not in DATE_BASIS: errs.append(f"{i}: bad date_basis '{d['date_basis']}'")
            if d["review_status"] not in REVIEW_STATUS: errs.append(f"{i}: bad review_status")
            if not SLUG_RE.fullmatch(d["new_name"]): errs.append(f"{i}: new_name must be a lowercase-hyphen slug of 2-12 words, no id or extension")
            if bool(d["group_id"]) != bool(d["group_seq"]): errs.append(f"{i}: group_id and group_seq go together")
            if d["group_id"] and not GROUP_RE.fullmatch(d["group_id"]): errs.append(f"{i}: group_id must be GRP-#### (number of the group's first image)")
            if d["group_seq"] and not d["group_seq"].isdigit(): errs.append(f"{i}: group_seq must be 1, 2, 3...")
            for k, v in d.items():
                if EM_DASH in v: errs.append(f"{i}: em dash in {k}")
                pat = NOTE_TO_SELF_TRANSCRIPTION if k == "transcription" else NOTE_TO_SELF
                if pat.search(v): errs.append(f"{i}: note-to-self wording in {k}: '{pat.search(v).group(0)}'")
            d["original_filename"] = idmap[i]["original_filename"]
            d["original_path"] = idmap[i]["original_path"]
            d["current_path"] = idmap[i]["original_path"]
            d["review_status"] = d["review_status"] or "first-read"
            out.append(d)
        for i in allowed:
            if i not in seen: errs.append(f"{i}: CATALOG image missing from rows")
        if errs:
            print("REJECTED, nothing written:\n" + "\n".join(errs)); sys.exit(1)
        new = not os.path.exists(a.catalog) or os.path.getsize(a.catalog) == 0
        with open(a.catalog, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CATALOG_COLUMNS)
            if new: w.writeheader()
            w.writerows(out)
    print(f"appended {len(out)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check a whole catalog.csv and print a short report (counts + problems, max 50 lines).

Usage: python3 validate_catalog.py catalog.csv [--map ID_MAP.csv] [--groups-out GROUPS.txt]

Checks: header, duplicate or malformed ids, ids missing vs the map, required fields,
vocabularies, slug format, group integrity (single-image groups, no seq 1, gaps,
group id not named for one of its members), em dashes, notes to self in any field
(transcription included), unmasked street addresses and phone numbers.
Exit code 1 if any problem is found.
"""
import argparse, collections, csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_schema import (CATALOG_COLUMNS, REQUIRED, TYPES, DATE_BASIS, REVIEW_STATUS, ID_RE, GROUP_RE,
                            SLUG_RE, NOTE_TO_SELF, NOTE_TO_SELF_TRANSCRIPTION, EM_DASH, relevance_ok)

ADDRESS = re.compile(r"\b\d{2,5}\s+[A-Z][a-z]+(\s[A-Z][a-z]+)?\s(St|Street|Ave|Avenue|Rd|Road|Blvd|Dr|Drive|Ln|Lane|Ct|Pl|Way|Terrace|Ter)\b\.?")
PHONE = re.compile(r"\b(\(\d{3}\)\s?|\d{3}[-.\s])\d{3}[-.\s]\d{4}\b")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("catalog"); ap.add_argument("--map"); ap.add_argument("--groups-out")
    a = ap.parse_args()
    probs = []
    with open(a.catalog, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        missing_cols = [c for c in CATALOG_COLUMNS if c not in (rd.fieldnames or [])]
        if missing_cols: probs.append(f"header missing columns: {missing_cols}")
        rows = list(rd)
    ids = collections.Counter(r.get("image_id", "") for r in rows)
    for i, n in ids.items():
        if n > 1: probs.append(f"{i}: appears {n} times")
        if not ID_RE.fullmatch(i): probs.append(f"{i!r}: malformed id")
    if a.map:
        with open(a.map, newline="", encoding="utf-8") as f:
            mapped = {r["image_id"] for r in csv.DictReader(f)}
        gone = sorted(mapped - set(ids)); extra = sorted(set(ids) - mapped)
        if gone: probs.append(f"{len(gone)} mapped ids not cataloged, e.g. {gone[:5]}")
        if extra: probs.append(f"{len(extra)} cataloged ids not in map, e.g. {extra[:5]}")
    groups = collections.defaultdict(list)
    for r in rows:
        i = r.get("image_id", "?")
        for k in REQUIRED:
            if not r.get(k, "").strip(): probs.append(f"{i}: missing {k}")
        if r.get("type") not in TYPES: probs.append(f"{i}: bad type {r.get('type')!r}")
        if not relevance_ok(r.get("military_relevance", "")): probs.append(f"{i}: bad military_relevance")
        if r.get("date_basis", "") not in DATE_BASIS: probs.append(f"{i}: bad date_basis")
        if r.get("review_status", "") not in REVIEW_STATUS: probs.append(f"{i}: bad review_status")
        if r.get("new_name") and not SLUG_RE.fullmatch(r["new_name"]): probs.append(f"{i}: new_name not a slug")
        g, s = r.get("group_id", "").strip(), r.get("group_seq", "").strip()
        if bool(g) != bool(s): probs.append(f"{i}: group_id/group_seq mismatch")
        if g:
            if not GROUP_RE.fullmatch(g): probs.append(f"{i}: bad group_id {g}")
            groups[g].append((int(s) if s.isdigit() else -1, i))
        for k, v in r.items():
            v = v or ""
            if EM_DASH in v: probs.append(f"{i}: em dash in {k}")
            pat = NOTE_TO_SELF_TRANSCRIPTION if k == "transcription" else NOTE_TO_SELF
            if pat.search(v): probs.append(f"{i}: note-to-self wording in {k}")
            if k != "original_path" and k != "current_path":
                if ADDRESS.search(v): probs.append(f"{i}: possible street address in {k} (mask as [street address])")
                if PHONE.search(v): probs.append(f"{i}: possible phone number in {k} (mask as [phone number])")
    lines = []
    for g, mem in sorted(groups.items()):
        mem.sort()
        seqs = [s for s, _ in mem]
        members = [m for _, m in mem]
        lines.append(f"{g}: " + ", ".join(f"{m}={s}" for s, m in mem))
        if len(mem) < 2: probs.append(f"{g}: single-image group")
        if seqs != list(range(1, len(seqs) + 1)): probs.append(f"{g}: seq not 1..{len(seqs)}: {seqs}")
        num = g.split("-")[1]
        if not any(m.endswith("-" + num) for m in members): probs.append(f"{g}: named for an image not in the group")
    if a.groups_out:
        open(a.groups_out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    types = collections.Counter(r.get("type") for r in rows)
    rel = collections.Counter(str(r.get("military_relevance", "")).split(":")[0].strip().lower() for r in rows)
    print(f"rows {len(rows)}, groups {len(groups)}, flagged privacy {sum(1 for r in rows if r.get('privacy_flag'))}")
    print("types: " + ", ".join(f"{k} {v}" for k, v in types.most_common()))
    print("relevance: " + ", ".join(f"{k} {v}" for k, v in rel.most_common()))
    print(f"problems: {len(probs)}")
    for p in probs[:50]: print("  " + p)
    if len(probs) > 50: print(f"  ... {len(probs) - 50} more")
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()

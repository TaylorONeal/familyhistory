#!/usr/bin/env python3
"""Check a Markdown manuscript before export.

Usage: python3 check_book.py BOOK_DIR [--catalog catalog.csv ...] [--placements image_placements.csv]
                             [--external external_images.csv] [--notes-per-chapter]

Reads *.md under BOOK_DIR (skips *.build.md). Notes are Markdown footnotes ([^12] in text,
"[^12]: ..." definitions) or a '## Notes' section with lines like '12. Source...'
paired with superscripts (¹²) or [12] markers in text.

Checks:
  - every note cited has a definition and every definition is cited
  - note numbers run 1..N without gaps or repeats (per chapter with --notes-per-chapter)
  - every catalog id cited (e.g. SB1-0042, SB1-0042–0045) exists in a catalog
  - every external id (X-0001) exists in external_images.csv
  - every placement with status inserted/verified-in-export appears in its chapter
  - working labels absent from prose: STATED:, CAPTION:, INFERENCE:, TODO, FIXME, [?] outside quotes,
    evidence classes, 'second read', file names like IMG_1234.jpg
Prints a short report; exit 1 on problems.
"""
import argparse, csv, glob, os, re, sys

SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
SUPMAP = {c: str(i) for i, c in enumerate(SUP)}
WORKING = re.compile(r"\b(STATED:|CAPTION:|INFERENCE:|TODO|FIXME|TK\b|confirmed-individual|unit-context-only|"
                     r"family-recollection|executed-search|access-blocked|second read|first read)|"
                     r"\b(IMG|PXL|DSC|DCIM)_\d{3,}[\w.]*", re.IGNORECASE)
CAT_ID = re.compile(r"\b([A-Z][A-Z0-9]{1,7})-(\d{4})(?:\s*[–-]\s*(\d{4}))?\b")


def chapter_notes(text):
    body, _, notes = text.partition("\n## Notes")
    cited, defined = [], []
    cited += [int(n) for n in re.findall(r"\[\^(\d+)\](?!:)", body)]
    defined += [int(n) for n in re.findall(r"^\[\^(\d+)\]:", text, re.M)]
    if notes:
        defined += [int(n) for n in re.findall(r"^(\d+)\.\s", notes, re.M)]
        for run in re.findall(f"[{SUP}]+", body):
            cited.append(int("".join(SUPMAP[c] for c in run)))
        cited += [int(n) for n in re.findall(r"(?<!\[)\[(\d{1,3})\](?!\()", body)]
    return body, cited, defined


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("book"); ap.add_argument("--catalog", action="append", default=[])
    ap.add_argument("--placements"); ap.add_argument("--external"); ap.add_argument("--notes-per-chapter", action="store_true")
    a = ap.parse_args()
    files = sorted(f for f in glob.glob(os.path.join(a.book, "**", "*.md"), recursive=True) if not f.endswith(".build.md"))
    known = set()
    for c in a.catalog:
        with open(c, newline="", encoding="utf-8") as f:
            known |= {r["image_id"] for r in csv.DictReader(f)}
    ext_known = set()
    if a.external:
        with open(a.external, newline="", encoding="utf-8") as f:
            ext_known = {r["external_id"] for r in csv.DictReader(f)}
    probs, all_cited, all_defined, texts = [], [], [], {}
    for fp in files:
        text = open(fp, encoding="utf-8").read(); texts[fp] = text
        name = os.path.relpath(fp, a.book)
        body, cited, defined = chapter_notes(text)
        if a.notes_per_chapter:
            if sorted(set(defined)) != list(range(1, len(set(defined)) + 1)) and defined:
                probs.append(f"{name}: note definitions not 1..N: {sorted(set(defined))[:15]}")
            for n in sorted(set(cited) - set(defined)): probs.append(f"{name}: note {n} cited but not defined")
            for n in sorted(set(defined) - set(cited)): probs.append(f"{name}: note {n} defined but never cited")
        all_cited += cited; all_defined += defined
        for ln, line in enumerate(body.splitlines(), 1):
            stripped = re.sub(r"“[^”]*”|\"[^\"]*\"", "", line)
            m = WORKING.search(stripped)
            if m: probs.append(f"{name}:{ln}: working label or raw filename in prose: '{m.group(0)}'")
            if "[?]" in stripped: probs.append(f"{name}:{ln}: '[?]' outside a quotation")
        if known:
            for pre, start, end in CAT_ID.findall(text):
                if pre in ("GRP",) or pre.startswith("X"): continue
                rng = range(int(start), int(end or start) + 1)
                for n in rng:
                    i = f"{pre}-{n:04d}"
                    if i not in known and pre in {k.split('-')[0] for k in known}:
                        probs.append(f"{name}: cites {i}, not in catalog")
        for x in re.findall(r"\bX-\d{4}\b", text):
            if ext_known and x not in ext_known: probs.append(f"{name}: cites {x}, not in external_images.csv")
    if not a.notes_per_chapter:
        d = sorted(set(all_defined))
        if d and d != list(range(1, len(d) + 1)): probs.append(f"note definitions not consecutive 1..{len(d)}; gaps or jumps near {[n for n in d if n > len(d)][:10]}")
        if len(all_defined) != len(set(all_defined)): probs.append("some note numbers are defined twice")
        for n in sorted(set(all_cited) - set(all_defined)): probs.append(f"note {n} cited but not defined (check for merged superscripts like ¹⁵²)")
        for n in sorted(set(all_defined) - set(all_cited)): probs.append(f"note {n} defined but never cited")
    if a.placements:
        with open(a.placements, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("status") in ("inserted", "verified-in-export"):
                    img = r["image_id_or_external_id"]
                    hit = [fp for fp, t in texts.items() if img in t and (not r.get("chapter") or r["chapter"] in fp)]
                    if not hit: probs.append(f"placement {r['placement_id']}: {img} marked {r['status']} but not found in {r.get('chapter') or 'book'}")
    print(f"files {len(files)}, notes defined {len(set(all_defined))}, citations {len(all_cited)}, problems {len(probs)}")
    for p in probs[:60]: print("  " + p)
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()

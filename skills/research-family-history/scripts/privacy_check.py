#!/usr/bin/env python3
"""Scan files for private data before anything is shared or published.

Usage: python3 privacy_check.py PATH [PATH ...] [--denylist FILE] [--images] [--quiet]
       git diff --cached | python3 privacy_check.py - --denylist ~/.family-denylist.txt

Finds: email addresses, phone numbers, U.S. SSN patterns, street addresses, 8-9 digit
service-number-like numbers, GPS/owner data in image EXIF (--images, needs Pillow), and any
term from a private denylist (one per line: names, towns, unit numbers, service numbers;
'#' comments). Keep the denylist OUTSIDE the folder you publish.
Prints file:line and the rule, never the full matched value from the denylist.
Exit 1 if anything is found.
"""
import argparse, os, re, sys

RULES = {
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "phone": re.compile(r"(?<!\d)(\(\d{3}\)\s?|\d{3}[-.\s])\d{3}[-.\s]\d{4}(?!\d)"),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "street address": re.compile(r"\b\d{2,5}\s+[A-Z][a-z]+(\s[A-Z][a-z]+)?\s(St|Street|Ave|Avenue|Rd|Road|Blvd|Dr|Drive|Ln|Lane|Ct|Court|Pl|Place|Way|Terrace)\b"),
    "service-number-like": re.compile(r"(?<![\w/.-])\d{2}\s?\d{3}\s?\d{3,4}(?![\w/.-])"),
}
ALLOW = re.compile(r"noreply@|example\.(com|org)|@users\.noreply\.github\.com|user@example")
TEXT_EXT = {".md", ".txt", ".csv", ".json", ".py", ".sh", ".html", ".yml", ".yaml", ".tsv", ".xml", ".gitignore", ""}
IMG_EXT = {".jpg", ".jpeg", ".tif", ".tiff", ".png", ".heic", ".webp"}


def load_deny(path):
    if not path: return []
    out = []
    for line in open(os.path.expanduser(path), encoding="utf-8"):
        t = line.strip()
        if t and not t.startswith("#"): out.append(t)
    return out


def scan_text(label, text, deny, hits):
    low = text.lower()
    for ln, line in enumerate(text.splitlines(), 1):
        for rule, rx in RULES.items():
            for m in rx.finditer(line):
                if rule == "email" and ALLOW.search(m.group(0)): continue
                if rule == "service-number-like" and re.search(r"(series|NAID|id|roll|film|item)\s*$", line[:m.start()], re.I): continue
                if "privacy-ok" in line: continue
                hits.append(f"{label}:{ln}: {rule}: {m.group(0)}")
        l = line.lower()
        for i, term in enumerate(deny):
            if term.lower() in l:
                hits.append(f"{label}:{ln}: denylist term #{i + 1}")
    return hits


def scan_image(path, hits):
    try:
        from PIL import Image
    except ImportError:
        hits.append(f"{path}: cannot check EXIF (install Pillow)"); return
    try:
        with Image.open(path) as im:
            ex = im.getexif()
            if ex.get_ifd(0x8825): hits.append(f"{path}: EXIF GPS location present")
            for tag, name in ((315, "Artist"), (33432, "Copyright"), (42032, "CameraOwnerName"), (270, "ImageDescription")):
                v = ex.get(tag) or ex.get_ifd(0x8769).get(tag)
                if v: hits.append(f"{path}: EXIF {name} present")
    except Exception as e:
        hits.append(f"{path}: unreadable image ({e})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+"); ap.add_argument("--denylist"); ap.add_argument("--images", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    deny, hits = load_deny(a.denylist), []
    for p in a.paths:
        if p == "-":
            scan_text("stdin", sys.stdin.read(), deny, hits); continue
        walk = [(p, [], [os.path.basename(p)])] if os.path.isfile(p) else os.walk(p)
        for dp, dns, fns in walk:
            if isinstance(dns, list): dns[:] = [d for d in dns if d not in (".git", "node_modules", "__pycache__")]
            for fn in fns:
                fp = dp if os.path.isfile(dp) else os.path.join(dp, fn)
                ext = os.path.splitext(fn)[1].lower()
                for i, term in enumerate(deny):
                    if term.lower() in fn.lower(): hits.append(f"{fp}: denylist term #{i + 1} in filename")
                if ext in IMG_EXT:
                    if a.images: scan_image(fp, hits)
                elif ext in TEXT_EXT or fn in ("LICENSE", "README"):
                    try: scan_text(fp, open(fp, encoding="utf-8").read(), deny, hits)
                    except UnicodeDecodeError: pass
    if not a.quiet:
        for h in hits[:200]: print(h)
    print(f"privacy check: {len(hits)} finding(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()

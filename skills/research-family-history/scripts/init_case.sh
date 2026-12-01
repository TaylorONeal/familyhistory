#!/usr/bin/env bash
# Create a three-zone family history case folder.
# Usage: init_case.sh <case_root> [COLLECTION_PREFIX]
#   COLLECTION_PREFIX: short neutral prefix for the first collection, e.g. SB1 (default SB1)
# Safe to re-run: never overwrites an existing file.
set -euo pipefail
if [[ $# -lt 1 || "$1" == "-h" || "$1" == "--help" ]]; then
  sed -n '2,5p' "$0"; exit 0
fi
ROOT="$1"; PREFIX="${2:-SB1}"
HERE="$(cd "$(dirname "$0")" && pwd)"; T="$HERE/../templates"
mk() { mkdir -p "$ROOT/$1"; }
cp_if_missing() { [[ -e "$ROOT/$2" ]] || cp "$T/$1" "$ROOT/$2"; }

for d in sources/records \
         "sources/$PREFIX/_originals_untouched" "sources/$PREFIX/_duplicates_to_review" \
         "sources/$PREFIX/_index/catalog_work/batches" "sources/$PREFIX/_index/catalog_work/rows" \
         "sources/$PREFIX/_index/catalog_work/second_reads" "sources/$PREFIX/_index/catalog_work/blind_reads" \
         "sources/$PREFIX/_index/catalog_work/conflict_reads" "sources/$PREFIX/_index/catalog_work/backups" \
         work/registers work/dossiers work/findings work/updates work/previews \
         book/chapters book/images book/exports; do mk "$d"; done

cp_if_missing case_README.md README.md
cp_if_missing MASTER_INDEX.md MASTER_INDEX.md
for f in people search_ledger evidence_register timeline exclusions image_placements external_images; do
  cp_if_missing "$f.csv" "work/registers/$f.csv"
done
cp_if_missing OPEN_QUESTIONS.md work/OPEN_QUESTIONS.md
cp_if_missing RESEARCH_CHANGELOG.md work/RESEARCH_CHANGELOG.md
cp_if_missing FUTURE_PAID_REQUESTS.md work/FUTURE_PAID_REQUESTS.md
cp_if_missing catalog.csv "sources/$PREFIX/_index/catalog.csv"
cp_if_missing CATALOG_INSTRUCTIONS.md "sources/$PREFIX/_index/catalog_work/INSTRUCTIONS.md"
cp_if_missing SECOND_READ_INSTRUCTIONS.md "sources/$PREFIX/_index/catalog_work/second_reads/SECOND_READ_INSTRUCTIONS.md"
cp_if_missing DECISIONS.md "sources/$PREFIX/_index/catalog_work/DECISIONS.md"
cp_if_missing CONTINUATION_HANDOFF.md "sources/$PREFIX/_index/CONTINUATION_HANDOFF.md"
cp_if_missing BOOK_PLAN.md book/BOOK_PLAN.md
cp_if_missing 00_front_matter.md book/00_front_matter.md
cp_if_missing chapter.md book/chapters/01_chapter-title.md
cp_if_missing chapter.build.md book/chapters/01_chapter-title.build.md
cp_if_missing 90_back_matter.md book/90_back_matter.md
mkdir -p "$ROOT/sources/$PREFIX/_index/catalog_work/tools"
cp -n "$HERE"/*.py "$ROOT/sources/$PREFIX/_index/catalog_work/tools/" 2>/dev/null || true
echo "Case created at $ROOT (collection $PREFIX). Next: copy originals into sources/$PREFIX/_originals_untouched/"

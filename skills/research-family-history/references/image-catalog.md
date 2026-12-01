# Cataloging a scrapbook, album or box of images

Goal: every image gets a stable, citable ID and a row that a future book builder can use without reopening the image. Accuracy beats completeness. A row that says `[illegible]` is better than a confident wrong reading.

The workflow below came from cataloging hundreds of phone photos of a family scrapbook full of mixed material: photos, postcards, tickets, programs, letters, telegrams, orders, maps, clippings, patches and menus. Several early agent sessions died from context overflow in minutes. Everything here exists to prevent that and to keep readings honest.

## Phases at a glance

```
0 Protect   -> back up originals, write ORIGINAL_MANIFEST.csv with hashes
1 Merge     -> combine folders, dedupe (move, never delete), log
2 Assign    -> give IDs in shooting order, write ID map
3 Preview   -> downscale every image to ~1000 px for agents
4 Batch     -> ~8 CATALOG images per batch + CONTEXT neighbors
5 Read      -> subagents write rows to JSON; validator appends to catalog.csv
6 Verify    -> second reads, blind reads, conflict questions; decisions log
7 Apply     -> one scripted correction pass under a lock, with backup
8 Rename    -> save FILENAME_MAP.csv, then sort and rename working copies
9 Findings  -> <COLLECTION>_FINDINGS.md citing IDs; update dossier and timeline
```

Scripts for phases 0 to 5 and 7 to 8 are in `scripts/`. Phase 6 is agent work with the instruction templates in `templates/`.

## Phase 0. Protect

- Copy every original into `_originals_untouched/` once. Never open it for writing again.
- `python3 scripts/inventory.py <folder> --out _index/ORIGINAL_MANIFEST.csv --set orig` records filename, path, bytes, sha256, mtime.
- Write the list to a file and print only the count. Large listings in the agent's context are what cause overflow.

## Phase 1. Merge and dedupe

People often hand you two or three overlapping folders plus a zip. Use the unzipped folders, not the zip.

- `python3 scripts/merge_dedupe.py --into <merged> <folderA> <folderB> --by name|hash --review <merged>/_duplicates_to_review --log _index/DUPLICATES_LOG.csv`
- **By name** is fast and is what most owners want for phone exports. **By hash** catches renamed copies. When the same name has a different hash, keep both and flag for review: it may be a better exposure of the same page.
- Never delete. Duplicates move to `_duplicates_to_review/` and the owner decides later.
- Re-hash after any move and compare with the manifest.

## Phase 2. Assign IDs

- Sort by capture time (phone filenames like `IMG_YYYYMMDD_HHMMSS` or EXIF DateTimeOriginal) so neighbors in the ID sequence are neighbors in the album. Fronts and backs, and pages of one letter, are usually shot one after another.
- ID = collection prefix + 4 digits (`SB1-0001`). Never renumber after rows exist. If late images arrive, continue the sequence and note it.
- Phone timestamps are **capture dates**, never item dates.

## Phase 3. Previews

- `python3 scripts/make_previews.py <merged> --out work/previews/<collection> --max 1000` (Pillow). On a Mac, `sips -Z 1000 in.jpg --out out.jpg` does the same; ImageMagick: `magick in.jpg -resize 1000x1000\> out.jpg`.
- Agents read previews only. For small text they crop the full-size original into a **new** file, rotate if needed, cap the long side at 1400 to 1600 px, and read the crop. They never modify, rotate or move an original.
- EXIF orientation: apply it when making previews so sideways pages read correctly.

## Phase 4. Batches

`python3 scripts/make_batches.py --catalog-ids <id list> --size 8 --context 2 --out _index/catalog_work/batches/`

Each `batch_NN.txt` lists:

```
CATALOG
SB1-0041 | /full/path/IMG_...jpg | previews/SB1-0041.jpg
...
CONTEXT
SB1-0039 | ...   (view only, to decide whether a group crosses the batch edge)
SB1-0050 | ...
```

CONTEXT images let a reader see that a postcard back belongs to the front in the previous batch. Rows are never written for CONTEXT images; the validator rejects them.

## Phase 5. Read and record

Give each subagent `templates/CATALOG_INSTRUCTIONS.md` (fill in the collection specifics) plus one batch file. It writes its rows to `catalog_work/rows/batch_NN.json` and runs:

`python3 -I scripts/add_rows.py <rows json> --catalog <catalog.csv> --batch <batch_NN.txt> --map <ID map csv>`

`add_rows.py` validates and appends the whole batch under a file lock, or rejects all of it. It checks: every CATALOG ID present, no CONTEXT IDs, no duplicates, known columns only, required fields, controlled vocabularies, slug format, group ID format, and no em dashes or notes-to-self. Rows are append-only; corrections happen in phase 7.

Each subagent replies with **one line**: `batch_NN: appended N; key: <IDs of important items>; unsure: <IDs needing a second look>`. The orchestrator copies those lines into `catalog_work/REVIEW_QUEUE.md` and never views the images itself.

### Columns and rules

| Column | Rule |
|---|---|
| `image_id` | Assigned in phase 2. |
| `original_filename`, `original_path` | Filled by the script from the ID map, never by the agent. |
| `current_path` | Updated after renaming. |
| `new_name` | Lowercase hyphenated slug, 2 to 12 words, no ID, no extension: `ration-card-troopship-1944`. Add `probable` if a place or date is inferred. No street addresses, service numbers or names of possibly living people. |
| `type` | One of: `photo`, `photo_page` (album page, several photos), `postcard`, `ticket`, `pass_or_id`, `letter`, `envelope`, `telegram`, `vmail`, `program`, `military_doc`, `certificate`, `map`, `clipping`, `patch_insignia`, `medal`, `currency_coupon`, `menu_or_card`, `booklet_page`, `poem`, `drawing_or_art`, `album_page_mixed`, `cover_or_blank`, `object_photo`, `other`. |
| `group_id`, `group_seq` | For front/back, pages of one item, several shots of one item, or several views of one album page. `GRP-` + the number of the first image in shooting order. `group_seq` 1, 2, 3 in reading order. Only for groups of 2 or more. Do not group items just because they sit on neighboring pages. |
| `date` | A date visible on the item: `1944-08-02/1944-08-05`, `1944-11`, `1945`. Add ` (inferred)` if not printed or written on it. Blank if unknown. |
| `date_basis` | `printed`, `handwritten`, `postmark`, `caption`, `inferred-from-content`, `inferred-from-neighbors`. |
| `place` | As written on the item or caption, original spelling, modern form in brackets. ` (inferred)` if not stated. |
| `people` | Only names written on or captioned with the item. **Never identify a face.** Use `unnamed soldier(s)`, `unnamed woman`, etc. |
| `transcription` | Verbatim, original spelling. `[?]` after an uncertain word, `[illegible]` for unreadable text, ` / ` for line breaks, `[a|b?]` for two possible readings. Transcribe personal and military documents, captions, letters, telegrams, handwriting and map titles or legends **in full**. For published items (newspaper stories, magazines, commercial programs, song lyrics, published poems) give only the title or headline, date, names and at most one short quote; describe the rest in `summary`. |
| `summary` | 1 to 3 plain sentences: what the item is and shows. Required. |
| `military_relevance` | Starts with `high:`, `medium:`, `low:` or `none`, then a short reason. High = direct evidence of the person's service, unit, movements, rank, awards or dates. (Rename to `relevance` for non-military collections.) |
| `evidence_notes` | Required. What the item proves and what it does not. Label each claim `STATED:` (printed or typed on an official or printed item), `CAPTION:` (album handwriting or label), or `INFERENCE:` (reasoning). |
| `privacy_flag` | What is sensitive: `street address`, `service number`, `names of other soldiers`, `possibly living person`, `medical`, `disciplinary action`, `graphic content`. Empty otherwise. |
| `rights` | `family-owned`, `published-item-copyright-unknown`, `us-gov`, etc. |
| `review_status` | `first-read`, `second-read-confirmed`, `second-read-corrected`, `still-uncertain`. |
| `story_anchor` | Filled later: chapter and anchor sentence where the book uses it. |

### What items prove (put this in every reader's instructions)

- A postcard, a bought print, a souvenir patch or a captioned photo does **not** prove the person was there. It proves someone kept it.
- A unit document proves where the unit was, not where one man was.
- An APO or fleet post office number is a mail route, not a location.
- Stationery proves where the paper came from, not where the writer was.
- A ticket proves a seat was sold for a date; it does not prove attendance or reaction.
- A letter's date line and place line are the writer's statement (STATED); later family notes in another ink are CAPTION with an unknown writer and date.
- Give conflicting readings side by side. Never force a reading to agree with known facts. Known facts go in the instructions **for comparison only**, never to fill an unclear character.

### Privacy masking in catalog text

In every catalog field, write `[street address]` and `[phone number]` instead of the real values; keep town and state. Add a privacy flag naming what was masked. Originals are untouched. Look at each pattern match before masking: not every number is a phone number.

## Phase 6. Verify

First reads from images are wrong more often than they look. Verify every `high` row and every `unsure` ID.

- **Second read.** A fresh agent gets `templates/SECOND_READ_INSTRUCTIONS.md` and an input file listing image ID, full-size path, preview path and the current row. It looks at the pixels **before** reading the current row, writes its own reading, then compares word by word for names, ranks, numbers, units, dates and places. Output per image: `verdict` (`confirmed` / `corrected` / `still_uncertain`), `changes` (full replacement values for allowed columns only), `why`, `remaining_doubt`; plus `group_findings` and `key_facts`. It never edits the catalog.
- **Blind read.** For the highest-stakes items (letters that place the person, award orders, numbers), give a fresh agent only the image paths, never the current row or expected facts. Ask it to write a method note saying what it opened. A "blind" read that saw the current row is not blind; record that limit.
- **Conflict questions.** When two reads disagree, write one question per disagreement (`conflict_reads/question_Qn.json`) and give each to its own agent, which answers in `answer_Qn.json`. One agent per question; small crops; save after each image. Long multi-question runs overflow.
- **Decisions log.** `catalog_work/DECISIONS.md` records, set by set: ACCEPT, ACCEPT WITH EDITS (listing each edit), or HOLD Qn. Save after every set. Decisions that live only in context are lost when the session ends.
- Multiple photos of one sheet are **one piece of evidence**, not corroboration.

## Phase 7. Apply corrections

One script, run once, with no cataloging agents running:

1. Take the same lock `add_rows.py` uses.
2. Back up `catalog.csv` to `catalog_work/backups/catalog_before_<step>.csv`.
3. Load values straight from the JSON outputs (printed output can be truncated), apply accepted changes, write `catalog.csv.tmp`, then atomically replace.
4. Run `scripts/validate_catalog.py`: counts, required fields, vocabularies, group integrity (no single-image groups, every group has seq 1, numeric sort of seq), notes-to-self phrases in any field, em dashes.

## Phase 8. Rename and sort

1. Build `FILENAME_MAP.csv`: `image_id`, original name and path, `new_filename` = `<ID>_<new_name>.<ext>` (e.g. `SB1-0042_ration-card-troopship-1944.jpg`), `new_path` in a type subfolder, sha256.
2. **Save the map and confirm it reopens.** Only then:
3. `python3 scripts/apply_renames.py --map FILENAME_MAP.csv` (dry run), then `--apply`. It copies (default) or moves working copies, re-hashes, and refuses to overwrite.
4. Update `current_path` in the catalog. Keep `original_path`.

Suggested subfolders: `01_military-documents`, `02_letters-telegrams-mail`, `03_photographs`, `04_postcards`, `05_tickets-programs-passes`, `06_maps`, `07_clippings`, `08_insignia-medals-objects`, `09_menus-cards-ephemera`, `10_family-writing-poems-art`, `99_other`. Groups stay together in the folder of their first image.

## Phase 9. Findings and integration

- Write `work/findings/<COLLECTION>_FINDINGS.md`: what the collection proves, organized by personal documents / unit documents / captions and souvenirs, every line citing IDs. Start from the existing conclusion (e.g. "presence in country X unproven") and move it only as far as personal evidence supports.
- Add timeline rows and evidence rows with `catalog_ids` filled.
- Update the dossier, labeled by class. Preserve existing content; add, do not overwrite.
- Record `story_anchor` later, when the book uses an image.

## Context budget rules for the orchestrating agent

- Never Read an image in the main session. Subagents read previews and crops.
- About 8 images per subagent. One line back.
- Write every listing, inventory and diff to a file; print counts and at most 20 rows.
- Load values from files, not from printed output.
- Check for partial outputs from earlier attempts before starting; resume, don't redo.
- Keep helper scripts in the case folder (`_index/catalog_work/tools/`), not in a temp directory that disappears.
- Ask subagents to save results as they go, so a crash leaves usable work.

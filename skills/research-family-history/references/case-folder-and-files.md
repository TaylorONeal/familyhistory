# Case folder architecture and every file to create

This is the layout that survives many agents, many sessions and many months. Source images, agent working files and reader-facing writing live in **three separate zones**. Mixing them is the single most common way archives get damaged or narratives get contaminated with working notes.

`scripts/init_case.sh <root> <PREFIX>` creates all of it. It works the same on a local disk, a synced Google Drive or Dropbox folder, or an external drive.

## Where the root lives

| Setup | When to use | Notes |
|---|---|---|
| Local folder (e.g. `~/Documents/family-history/`) | Agent runs on the same computer; large image sets | Fastest. Back it up. Keep originals in a read-only copy too. |
| Google Drive (synced folder or Drive connector) | Several people or agents share the work | Drive is the shared source of truth. Large images are better processed locally and the results uploaded. Verify every upload by reading it back. Some connectors can only edit files they created: check edit capability before planning an update, and never silently copy a doc to get around it. |
| Hybrid (recommended for big scrapbooks) | Thousands of images, shared documentation | Images and scripts local; registers, dossiers, timelines and narratives in Drive. Record both locations in `MASTER_INDEX.md`. |

Cloud-only files (iCloud, Drive "online only") may need downloading before an agent can read them. An empty-looking folder is not proof the files are absent.

## Layout

```
<root>/
  README.md                       what this case is, who owns it, rules (budget, privacy)
  MASTER_INDEX.md                 start-here page for any person or agent
  sources/                        ZONE 1: source material. Originals are never edited.
    <collection>/                 one folder per physical collection (scrapbook, box, album)
      _originals_untouched/       first copy of every original, byte-for-byte. Never touched again.
      _duplicates_to_review/      exact or suspected duplicates, moved here, never deleted
      _index/                     the collection's catalog machinery
        catalog.csv               one row per image (see image-catalog.md)
        FILENAME_MAP.csv          old name -> new name, saved BEFORE any rename
        ORIGINAL_MANIFEST.csv     filename, path, bytes, sha256 of every original
        DUPLICATES_LOG.csv        what was set aside, why, and which copy was kept
        catalog_work/             batches, instructions, row files, second reads, decisions
        CONTINUATION_HANDOFF.md   state of this collection's catalog, for the next session
      01_military-documents/      sorted, renamed working copies (subfolders by type)
      02_letters-and-telegrams/
      03_photographs/
      ...
    records/                      downloaded official records, by person then source
      <PERSON-ID>/
  work/                           ZONE 2: agent working files. Machine- and researcher-facing.
    registers/
      people.csv
      search_ledger.csv
      evidence_register.csv
      timeline.csv
      exclusions.csv
      image_placements.csv
      external_images.csv
    dossiers/
      <PERSON-ID>_dossier.md      per-person evidence file, labeled by class
      <PERSON-ID>_service.md      military chronology (person + unit), if relevant
    findings/
      <COLLECTION>_FINDINGS.md    what a collection proves, cites image IDs
    OPEN_QUESTIONS.md
    RESEARCH_CHANGELOG.md         dated, append-only
    FUTURE_PAID_REQUESTS.md       paid or mailed options logged for later, not pursued
    updates/YYYY-MM-DD_<topic>.md dated session reports
    previews/                     downscaled copies for agent viewing (safe to delete and rebuild)
  book/                           ZONE 3: reader-facing writing only
    BOOK_PLAN.md                  audience, scope, chapter list, image budget
    00_front_matter.md            title page, dedication, note on the evidence, contents
    chapters/NN_<slug>.md
    90_back_matter.md             timeline, notes, sources, acknowledgments, index of images
    images/                       publication derivatives only, named by catalog ID
    exports/                      PDF / DOCX / EPUB builds, dated
```

### Zone rules

1. **sources/**: append only. Agents may add sorted working copies, previews and `_index/` files. They never modify, rotate, recompress or delete an original.
2. **work/**: the system of record for research. Every claim in the book must trace to a row here.
3. **book/**: no working notes, no "TODO", no search narratives, no evidence labels in the prose. Endnotes carry the citations. If it would embarrass you in print, it belongs in `work/`.

## Every file, with exact columns

Templates with these headers are in `templates/`. CSV: UTF-8, no BOM, one header row, quote fields containing commas or newlines. Keep IDs stable forever; never renumber.

### ID conventions

| Thing | Pattern | Example |
|---|---|---|
| Person | `P-` + 4 digits | `P-0007` |
| Catalog image | collection prefix + 4 digits | `SB1-0042` (scrapbook 1, image 42) |
| Item group (front/back, pages) | `GRP-` + first image number | `GRP-0042` |
| Search | person or topic code + 3 digits | `S-P0007-014` |
| Evidence / claim | `E-` + 4 digits | `E-0103` |
| Timeline event | `T-` + 4 digits | `T-0210` |
| External image | `X-` + 4 digits | `X-0012` |
| Open question | `Q-` + 3 digits | `Q-017` |

Pick a short, neutral collection prefix (`SB1`, `BOX2`, `ALB3`). Do not put a person's full name or a service number in an ID.

### `work/registers/people.csv`

`person_id,display_name,name_variants,birth_date,birth_place,death_date,death_place,relationship_to_project_owner,living,service_branch,service_number_on_file,key_units,dossier_path,notes`

- `living`: `yes`, `no`, `unknown`. Treat `unknown` as `yes` for privacy.
- `service_number_on_file`: `yes`/`no` only. Keep the number itself in the dossier, never in a public file.

### `sources/<collection>/_index/catalog.csv`

`image_id,original_filename,original_path,current_path,new_name,type,group_id,group_seq,date,date_basis,place,people,transcription,summary,military_relevance,evidence_notes,privacy_flag,rights,review_status,story_anchor`

Full rules in `image-catalog.md`.

### `sources/<collection>/_index/FILENAME_MAP.csv`

`image_id,original_filename,original_path,new_filename,new_path,sha256,renamed_at`

Written and saved **before** any rename. `scripts/apply_renames.py` reads it, dry-runs by default, and verifies hashes after moving.

### `sources/<collection>/_index/ORIGINAL_MANIFEST.csv`

`source_set,filename,path,bytes,sha256,mtime`

### `sources/<collection>/_index/DUPLICATES_LOG.csv`

`duplicate_path,kept_path,match_basis,sha256_duplicate,sha256_kept,moved_to,moved_at,reviewer_decision`

`match_basis`: `same-name-same-hash`, `same-name-different-hash`, `same-hash-different-name`, `visual-near-duplicate`. A same-name file with a different hash is **not** a duplicate until a person or second reader compares them; it may be a better photo of the same page.

### `work/registers/search_ledger.csv`

`search_id,person_id,question_id,researcher,timestamp,timezone,repository,collection,url_or_shelfmark,exact_query,variants_tried,filters,coverage,images_or_pages_inspected,result_count,outcome,evidence_ids,false_matches,blocker,next_action`

- `outcome`: `matched`, `no-match-within-coverage`, `partial`, `access-blocked`, `unsearched`.
- `blocker`: paywall, login, bot check, proxy refusal, timeout, image needs a family history center, etc. A blocked row is never a negative.

### `work/registers/evidence_register.csv`

`evidence_id,person_id,claim,claim_class,source_title,creator,custodian,record_date,access_date,locator,url,catalog_ids,transcription_excerpt,informant,identifiers_matched,independent_of,competing_explanation,confidence,used_in`

- `claim_class`: `confirmed-individual`, `independent-corroboration`, `previously-known`, `unit-context-only`, `family-recollection`, `inference`, `conflicting`, `false-match`, `executed-search-no-match`, `access-blocked`, `not-yet-searched`.
- `independent_of`: evidence IDs this one does **not** derive from. Two transcriptions of one original are one source.
- `locator`: collection, series, roll, frame, page, line, as precise as possible.
- `used_in`: book chapter and note number, filled when the book cites it.

### `work/registers/timeline.csv`

`event_id,person_id,unit,event_type,date_as_written,date_normalized,date_precision,place_as_written,place_modern,description,evidence_ids,catalog_ids,claim_class,chapter`

- `date_normalized`: ISO 8601 (`1944-09`, `1944-09-18`, or a range `1944-09-14/1944-09-18`).
- `date_precision`: `day`, `month`, `year`, `range`, `circa`.
- Keep **person rows and unit rows separate** (`person_id` filled, or `unit` filled). The book may only place the person where a person row or a documented assignment allows.

### `work/registers/exclusions.csv`

`candidate,why_considered,deciding_evidence,evidence_ids,excluded_on,excluded_by`

### `work/registers/image_placements.csv`

`placement_id,image_id_or_external_id,chapter,anchor_sentence,caption,credit,rights_status,status,checked_on,notes`

- `status`: `proposed`, `inserted`, `verified-in-export`. Only `verified-in-export` counts as done.
- `anchor_sentence`: a distinctive phrase from the paragraph the image belongs beside.

### `work/registers/external_images.csv`

`external_id,title,creator,date,custodian,catalog_number,stable_url,original_caption,depicts_unit_or_place,match_test,rights,credit_line,downloaded_path,notes`

- `match_test`: which rung of the image ladder it meets (`same-person`, `same-unit-same-time`, `adjacent-unit`, `same-place-same-period`, `same-place-other-period`, `generic-context`).
- `rights`: `public-domain-us-gov`, `public-domain-age`, `cc-by`, `cc-by-sa`, `permission-granted`, `unknown-do-not-publish`, etc.

### `work/dossiers/<PERSON-ID>_dossier.md`

Sections, in order (template in `templates/dossier.md`):

1. Identity (names, variants, dates, places, identifiers) with evidence IDs
2. Bottom line: what is proven, what is likely, what is open (3 to 8 bullets)
3. Evidence by class: Confirmed individual / Independent corroboration / Unit context only / Family recollection / Inference / Conflicting
4. Service chronology (person) and unit chronology, side by side, if military
5. Personal archive highlights (catalog IDs)
6. Exclusions (same-name people ruled out)
7. Searches that failed or were blocked (pointer to ledger IDs)
8. Open questions and the next specific record
9. Changelog for this dossier

### `work/findings/<COLLECTION>_FINDINGS.md`

What one collection (a scrapbook, a box of letters) adds to the case. Every statement cites catalog IDs. Three sections kept apart: **personal documents** (name the person), **unit or official documents** (do not name him or her), **captions, souvenirs and printed items** (prove someone kept them, not that the person was there). Ends with "what this collection changes in the dossier."

### `work/OPEN_QUESTIONS.md`

One block per question: `Q-###`, the question, why it matters, current best answer and class, the specific record that would settle it (collection, series, unit, dates, frames unread), cost (free / paid / mailed), owner.

### `work/RESEARCH_CHANGELOG.md`

Append-only, newest at the bottom: date, researcher or agent, what changed, which files, which conclusions were revised and why. Corrections never overwrite: they add a row and point to the old conclusion.

### `work/FUTURE_PAID_REQUESTS.md`

Each paid or mailed option found while working on a $0 budget: what, from whom, cost, expected payoff, which question it answers. Logged once; not raised again until the owner asks.

### `MASTER_INDEX.md`

The front door. Bottom-line table per person, "start here" links, the list of data files and folders with one line each, the evidence classes in use, and dated addenda for big finds.

### `sources/<collection>/_index/CONTINUATION_HANDOFF.md`

Written whenever a session might end mid-task (see `agent-operations.md`): the original request verbatim, current local and cloud state with counts, files and what each is, helper scripts, decisions made, known problems, next steps in order, working rules, lessons learned.

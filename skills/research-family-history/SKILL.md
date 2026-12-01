---
name: research-family-history
description: Research any family's history across countries and eras, with deep support for military service. Use for genealogy, service records, migration, oral histories, photo and document archives, evidence tracking, timelines, and illustrated book-length family narratives. Works with paper, a local folder, or a shared drive.
---

# Research family history

Accept a question, a remembered name, an artifact, or an existing archive as a starting point. Establish whose perspective a relationship label describes: "grandmother's uncle" may mean blood, adoption, marriage or customary kinship. Record the family's own terminology. If the starting details are sparse, use the archive to narrow the question before asking the family.

**Load only what the task needs.** This file is the method. Detailed routes live in `references/`:

| Load when | File |
|---|---|
| Creating or resuming a case; deciding where any file goes or what columns it has | `references/case-folder-and-files.md` |
| Cataloging a scrapbook, album, box or folder of images | `references/image-catalog.md` |
| Running as an agent: context limits, subagents, blocked sites, Drive, handoffs | `references/agent-operations.md` |
| Any military question (any country, any war) | `references/military-service.md` |
| A U.S. 20th-century service record, roll, fiche, bulk file or award | `references/military-us-field-guide.md` |
| A newspaper item, obituary or clipping | `references/newspapers.md` |
| Immigration, land, civil and church records, non-U.S. archives | `references/civil-and-international.md` |
| Writing chapters, a reader edition, or a book | `references/narrative-writing.md` |
| Handing off, closing a session, or publishing | `references/handoff-and-release.md` |

Templates for every register, dossier, instruction file and book section are in `templates/`. Helper scripts are in `scripts/` (run any with `--help`):

| Script | Does |
|---|---|
| `init_case.sh <root> <PREFIX>` | Creates the three-zone case folder with every register and template in place |
| `inventory.py` | Filename, path, bytes, sha256, mtime for every file (manifest) |
| `merge_dedupe.py` | Merges folders by name or hash; moves duplicates to a review folder and logs them; never deletes |
| `assign_ids.py` | Assigns stable IDs in capture order; writes the ID map |
| `make_previews.py` | Downscaled, orientation-corrected previews for agent viewing |
| `make_batches.py` | CATALOG + CONTEXT batch files for subagents |
| `add_rows.py` | Validates a batch of catalog rows and appends under a lock, all or nothing |
| `validate_catalog.py` | Checks the whole catalog: vocabularies, groups, required fields, notes-to-self |
| `apply_renames.py` | Renames or copies into sorted folders from a saved map; dry run by default; re-hashes |
| `check_book.py` | Checks a manuscript: note numbering, cited IDs exist, placements present, no working labels |
| `privacy_check.py` | Scans text and image metadata for addresses, phones, emails, service numbers and a private denylist |

## End-to-end workflow

```
1 Intake      who, question, what the family has, budget, privacy      -> README.md, people.csv
2 Set up      three zones: sources/ work/ book/                        -> scripts/init_case.sh
3 Catalog     protect, merge, ID, preview, batch, read, verify, rename -> catalog.csv, FILENAME_MAP.csv
4 Findings    what the personal archive proves, by evidence class      -> findings/<COLLECTION>_FINDINGS.md
5 Research    records ladder, every search logged                      -> search_ledger.csv, evidence_register.csv
6 Reconstruct person and unit chronologies, exclusions                 -> timeline.csv, dossiers/
7 Illustrate  family items first, then the image ladder, rights per item-> external_images.csv, image_placements.csv
8 Write       build sheets, then chapters, front and back matter       -> book/
9 Verify      exported file checked, second reader, privacy scan       -> book/exports/, changelog
10 Hand off   dated update, open questions, single next record         -> updates/, OPEN_QUESTIONS.md
```

Steps 3 to 7 loop: each new record adds search keys, which reopen the archive and the ledger. Do not wait for "complete" research to start writing build sheets; do not publish until step 9 passes.

## Operating rules (non-negotiable)

1. **Budget is $0 by default.** No purchases, subscriptions, trials, new accounts, record requests, emails to archives or relatives, tree edits, or publication without explicit permission. Log every paid or mailed option as a future to-do instead of asking repeatedly.
2. **Blocked is not negative.** A paywall, bot check, proxy refusal, login wall or timeout is an access failure. Log it and try another lawful route. Never report it as "no record found."
3. **Log every search,** including failures: repository, collection, exact query, filters, coverage, count, outcome, next action.
4. **Separate evidence classes:** documented, independently corroborated, family recollection, historical context, inference, disputed, unresolved. Never let context or inference silently become fact.
5. **Preserve originals.** Never overwrite, rename in place, or delete source files. Duplicates go to a review folder with a log.
6. **Protect the living.** Keep living people's contact details, DNA results, credentials and sensitive discoveries out of anything shared.
7. **Never load full-size images into context.** Downscale first (about 1000 px long edge), batch about 8 images per pass or subagent, write listings and results to files, and print only counts and the rows you need.
8. **Never fabricate** progress, records, citations or completed actions. Say what was inspected and what was not.

## Start or resume a case

1. Identify the research question, relevant people, authorized tree or working file, storage destination, privacy expectations and spending limit.
2. Read the current index, dossiers, open questions, search ledger and recent corrections **before searching**. Locate the underlying sources cited by earlier researchers. Mark what was inherited from a tree, directly observed, or independently corroborated. Continue from prior work; do not restart it.
3. Create an identity profile: literal names, alternate scripts, transliterations, nicknames, naming customs, relationships, dates or ranges, occupation, historical locality and identifying numbers (service, census line, certificate). Give each person a stable ID that survives name changes. Preserve unknown parentage and competing identities.
4. Write the narrowest useful question and the strongest competing explanation. Choose a record that could distinguish them. *Example:* two passengers share a name and age. Compare the destination contact on each manifest to the family's first household after arrival.
5. Use the archive's existing structure. For a new collection run `scripts/init_case.sh` (folders for originals, previews, working copies, transcriptions, reader editions, registers). Record the original filename and custodian. Name derivatives with a stable item ID, document date or `undated`, short description and version. Keep capture date separate from document date.

### Minimum intake for a service member

| Field | Why it matters |
|---|---|
| Full name, plus nicknames and spelling variants | Indexes are literal. One missing middle initial can hide a record. |
| Birth year (or range) and home town/county at entry | Separates same-name candidates; selects the right state and draft board. |
| Branch of service | Chooses the record system (Army rolls vs Navy muster rolls, etc.). |
| Rough service dates or war | Narrows collections and tells you whether a 1973-fire gap applies. |
| Any number on any paper | A service number is the strongest single search key. |
| Unit, ship, or theater if remembered | Unlocks unit records, which survive when personnel files do not. |
| Photos, letters, discharge, medals, clippings | Each can supply several new search keys in one sitting. |

If only the name is known, find the person in civil records first (see `references/military-service.md`, "Find the person before choosing a branch").

## Choose records that answer the question

| Question | Start with | Check before drawing a conclusion |
|---|---|---|
| Identity, kinship, births and deaths | Civil and religious registers, household schedules, marriage files, probate, obituaries | Read the original entry and headings. Identify the informant. Distinguish legal, biological, adoptive and social relationships when the evidence allows. |
| Migration and changing borders | Manifests, naturalization files, passports, residence registers, land records, historical maps | Compare origin and destination records. Distinguish birthplace, last residence, citizenship and ethnicity. Keep historical and modern place names. |
| Work, property and community | Directories, deeds, tax rolls, guild, school, union and local newspaper records | Separate occupation from employer, ownership from residence, publication date from event date. Check neighbors and witnesses as leads. |
| Military service | Attestations, enlistment or induction papers, musters, pay rolls, morning reports, orders, pensions, discharge papers | Establish person, country, force, service number and dates before following unit histories. Distinguish registration, active duty, reserve and civilian service. |
| Family recollections | Interviews, letters, diaries, captions, annotated objects | Record speaker or writer, date, relationship, firsthand basis and permission to quote. Keep exact wording and competing accounts. |
| Missing or disrupted records | Finding aids, duplicate registers, tax lists, court files, relief records, community archives, oral histories | Determine who was recorded, under what name and jurisdiction, and what survives. Forced migration, enslavement, displacement, adoption and persecution change names, access and coverage. |

Follow the record system of the country and period: repository, local language, calendar, jurisdiction, and image availability. Keep a diplomatic (literal) transcription for important passages; put expansions, translation, calendar conversion and uncertain readings in separate fields. Treat OCR and machine translation as discovery aids. Inspect the original for names, numbers and negations.

## Execute searches and weigh evidence

Search names in both orders, historical spellings, aliases, alternate scripts and neighboring jurisdictions. Try surname only, place, address, associates and date ranges. Browse images when indexes omit a field. Check title pages, collection scope, marginal notes, reverse sides and adjacent pages. If a search unexpectedly returns zero, **test a known entry** from the same collection. Record filters, coverage and result counts.

For each claim ask: who created the record, how close were they to the event, what does it literally say, and did apparently independent sources copy one another? A certificate can hold firsthand evidence in one field and hearsay in another. Record conflicting facts side by side, including evidence against the preferred explanation. Conclude only as strongly as the evidence permits. An absence has weight only when the collection covers the person, place and period and the search was demonstrably complete.

### Tracking registers

Use one small table for a small case, or linked registers for a larger one. Keep IDs stable across systems. CSV and Markdown templates for each are in `templates/`.

| Register | Fields |
|---|---|
| Case index and handoff | Person ID, display name, variants, case question, dossier link, current conclusion, open question, next record, researcher, last updated |
| Search ledger | Search ID, person/question ID, researcher, timestamp and zone, repository, collection, URL or shelf mark, exact query, variants, filters, pages or images inspected, coverage, count, outcome, evidence IDs, exclusions or blocker, next action |
| Evidence and claims | Claim ID, exact claim, evidence ID, source title, creator, custodian, record date, access date, collection/item/page/line, URL or physical locator, transcription, translation, informant, matching identifiers, source dependencies, competing explanation, conclusion, confidence |
| Timeline | Event ID, person ID, event type, date as written, normalized date or range, precision, place then and now, person or unit, claim IDs |
| Media catalog | See `references/image-catalog.md`: item ID, capture ID, side/page, original name and path, checksum, type, date and basis, place, people, transcription, rights, review status, story anchor |
| Questions and corrections | Question ID, old conclusion, new evidence, revised conclusion, affected artifacts, unresolved conflict, action, owner, date |
| Exclusions | Candidate, why considered, deciding evidence, date excluded |

**Search outcomes:** `matched`, `no-match-within-coverage`, `partial`, `access-blocked`, `unsearched`.
**Claim status:** `documented`, `corroborated`, `family-recollection`, `inference`, `context`, `disputed`, `unresolved`.
Mark duplicate sources and excluded people explicitly. Keep the reason that eliminated each plausible same-name candidate.

## Reconstruct military service (summary)

Build **two chronologies**: one for the individual and one for the smallest documented unit. Record assignment and transfer dates, attachments, rank changes, service interruptions and uncertainty. A unit named on a discharge anchors one point in time. A ship's itinerary or a regiment's action is context until evidence places the individual there on that date. Distinguish award recommendation, authorization, presentation, unit entitlement and campaign credit; keep issuing authority, order number, date, page and named recipient. Read letters, envelopes, postmarks and censored passages together. Full routes: `references/military-service.md` and `references/military-us-field-guide.md`.

**U.S. 1973 fire:** the National Personnel Records Center fire destroyed most Army personnel files for soldiers discharged November 1912 to January 1960, and many Air Force files (1947 to 1964, surnames Hubbard to Z). "Burned" is not the end: rebuild service from discharge papers held by the family or a county recorder, state records, pay rolls, morning reports, unit rosters, general orders, VA files and newspapers.

## Preserve and index images

Inventory every page of folder listings and every album page; record the last capture reviewed. Distinguish a file, a photograph of an object, and the object. Link fronts, backs, envelopes, enclosures and multiple exposures under one item ID. Preserve originals and keep edits separate. Verify alleged duplicates (checksum, then visual) before consolidating, and move rather than delete. Record whether integrity checks ran on the source, local copy or backup. If storage is unavailable, preserve the locator and describe what was actually inspected. Schema, naming and the batch workflow: `references/image-catalog.md`.

Choose illustrations starting with identified people and personal artifacts. For context, match historical photographs, maps, buildings, tickets and programs to the most precise supported date, place, unit or event. A program can explain a ticket without proving attendance. Label other units, later memorials, colorizations and reconstructions. Record rights per item; do not publish an image with unresolved permission, but keep its research citation.

## Write for relatives and future researchers (summary)

Build the narrative around documented events, choices, places and voices. Quote accurately and briefly. Explain unfamiliar terms once. Attribute family memories in natural prose. Let a specific letter, journey or homecoming carry a scene when the evidence supports it. No invented dialogue, private thoughts, or participation inferred from group history. Keep the reader edition as long as the evidence warrants and no longer. Use unobtrusive numbered endnotes tied to claims and exact locators. Methods and unsuccessful searches go in the dossier, not the story. Full craft guide: `references/narrative-writing.md`.

Insert selected images next to the relevant passage with caption, credit and date. Reopen the finished document and verify placement, captions, source links and note numbering. Track proposed and verified placements separately.

## Close every session

Save the dossier, originals or locators, registers, corrections and next question in the authorized archive. Confirm saved files reopen. Report: new findings, corrected claims, negative searches (with coverage), blocked searches, files saved, and **the single record most likely to move the case forward** (collection, authority, unit, date range, frames left unread). "Research WWII more" gives the next researcher nothing. Details: `references/handoff-and-release.md`.

## Privacy and release

Keep private evidence, research identifiers, photos, correspondence, DNA results, credentials and living people's information out of any distributable skill, repository or public page. Obtain consent before recording or quoting interviews or sharing sensitive discoveries. Before release, review comments, filenames, image metadata (EXIF/GPS) and revision history; `scripts/privacy_check.py` catches common leaks. Follow repository restrictions and community protocols for culturally sensitive records. Publish only with explicit authorization.

## License

This skill folder is MIT-0 (see `LICENSE` in this folder): copy it into your own agent or organization without attribution. Each historical record, image and interview keeps its own rights and permissions.

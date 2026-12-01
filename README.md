# familyhistory

**Turn a name, a shoebox of photos and a few family stories into a researched, illustrated, book-length life story, with an AI agent doing the heavy lifting and every claim traceable to its source.**

This repo is a quick start for researching a family member, especially their military service. It packages an agent skill, folder structure, file formats, helper scripts and writing guide that came out of doing this the hard way: hundreds of scrapbook images, dozens of archive searches, several agent sessions that crashed, and a lot of lessons about what goes wrong.

It works for any family and any era. The deepest guidance is for 20th-century U.S. military service, and the method carries over to other countries and wars.

```mermaid
flowchart LR
    A["A name<br/>+ branch + rough dates"] --> B["Family archive<br/>photos, letters, papers"]
    B --> C["Image catalog<br/>IDs, metadata, transcriptions"]
    C --> D["Records research<br/>every search logged"]
    D --> E["Evidence + timeline<br/>person vs unit"]
    E --> F["Illustrated book<br/>engaging, footnoted"]
    D -. new search keys .-> B
```

---

## Contents

- [What you get](#what-you-get)
- [What to provide](#what-to-provide)
- [Quick start](#quick-start)
- [Set up the folder](#set-up-the-folder-local-or-google-drive)
- [How it works, step by step](#how-it-works-step-by-step)
- [The image catalog](#the-image-catalog)
- [From evidence to a book](#from-evidence-to-a-book)
- [Hard-earned lessons](#hard-earned-lessons)
- [Where the records are](#where-the-records-are)
- [Repository layout](#repository-layout)
- [Privacy](#privacy)
- [Contributing](#contributing)
- [License](#license)

---

## What you get

| Piece | What it does | Where |
|---|---|---|
| **Agent skill** | The research method, written for an AI agent (Claude Code, or any agent that reads Markdown skills). Loads detailed references only when needed, so it stays token efficient. | [`skills/research-family-history/SKILL.md`](skills/research-family-history/SKILL.md) |
| **References** | Folder architecture and every file's columns; image cataloging; agent operations; military records (general and U.S. field guide); newspapers; civil, migration and international records; book writing; handoff and release. | [`references/`](skills/research-family-history/references/) |
| **Templates** | Every register (CSV headers), dossier, findings doc, subagent instructions, handoff, book plan, front matter, chapter, back matter. | [`templates/`](skills/research-family-history/templates/) |
| **Scripts** | Scaffold a case, inventory and hash, merge and dedupe safely, assign IDs, make previews, batch work for subagents, validate catalog rows, rename from a saved map, check a manuscript, scan for private data. Python 3 standard library, plus Pillow for images. | [`scripts/`](skills/research-family-history/scripts/) |
| **Fictional example** | Catalog rows, register rows and a short sample chapter showing the formats end to end. | [`examples/fictional-sample/`](examples/fictional-sample/) |

---

## What to provide

The more of these you have, the faster it goes. Only the first is required.

| Input | Example | Why it matters |
|---|---|---|
| **Full name** (and every spelling, nickname, initial) | *Henry J. Calder, "Hank"* | Indexes are literal. A missing middle initial can hide a record. |
| **Branch of service** | *Army*, *Navy*, *Marines*, *Army Air Forces*, *Coast Guard*, *Merchant Marine* | Picks the record system: rosters vs muster rolls vs crew lists. |
| **Rough service dates or war** | *"WWII, went over in 1944"* | Narrows collections; tells you if the 1973 records fire matters. |
| Birth year and home town at enlistment | *b. about 1918, Millbrook* | Separates same-name people; picks the state and draft board. |
| Unit, ship or theater if remembered | *"an engineer outfit in France"* | Unit records survive when personnel files don't. |
| Any number on any paper | service number, APO, dog tag | The strongest single search key. |
| Photos, letters, discharge, medals, clippings | a scrapbook, a box, an album | Each item can add several new search keys. |
| Family stories, and who tells them | *"Grandma said he built bridges"* | Leads to test, recorded as recollection. |
| Budget and ground rules | *$0; don't contact relatives; don't edit the tree* | The agent defaults to $0 and asks before anything outward-facing. |

A fill-in version is in [`templates/intake.md`](skills/research-family-history/templates/intake.md).

---

## Quick start

### With an AI agent (recommended)

1. **Install the skill.** Copy `skills/research-family-history/` into your agent's skills folder (for Claude Code: `~/.claude/skills/` or your project's `.claude/skills/`).
2. **Create a case folder** (see below) and put the family's scans or phone photos in it.
3. **Start the agent in that folder** and say something like:

```text
Use the research-family-history skill. Set up a case in this folder for my
grandfather, Henry J. Calder (b. about 1918, Millbrook). Army, WWII, overseas
about 1944-45. The scrapbook photos are in ./incoming/scrapbook. Budget $0,
don't contact anyone, don't edit the family tree. First: catalog the scrapbook.
Then research his service. Later: a book-length illustrated narrative.
```

The skill tells the agent how to protect your originals, keep its own context from overflowing, log every search, and keep "the unit was there" separate from "he was there."

### By hand

```bash
# after cloning or downloading this repository:
cd familyhistory/skills/research-family-history/scripts
pip install Pillow                       # only needed for image previews and EXIF

./init_case.sh ~/family-history/henry SB1
python3 inventory.py ~/family-history/henry/incoming --out ~/family-history/henry/sources/SB1/_index/ORIGINAL_MANIFEST.csv --set orig
```

Then follow [`references/image-catalog.md`](skills/research-family-history/references/image-catalog.md) phase by phase. Every script has `--help`.

---

## Set up the folder (local or Google Drive)

One case folder, **three zones** that never mix:

```mermaid
flowchart TB
    subgraph S["sources/  (originals: append only)"]
      S1["_originals_untouched/"]
      S2["_duplicates_to_review/"]
      S3["_index/catalog.csv<br/>FILENAME_MAP.csv<br/>catalog_work/"]
      S4["01_military-documents/<br/>02_letters.../ 03_photographs/ ..."]
    end
    subgraph W["work/  (agent and researcher files)"]
      W1["registers/<br/>people, search_ledger,<br/>evidence_register, timeline,<br/>exclusions, image_placements,<br/>external_images"]
      W2["dossiers/ findings/ updates/"]
      W3["OPEN_QUESTIONS.md<br/>RESEARCH_CHANGELOG.md"]
    end
    subgraph B["book/  (reader-facing only)"]
      B1["00_front_matter.md<br/>chapters/ 90_back_matter.md"]
      B2["images/ exports/"]
    end
    S --> W --> B
```

| Where | Best for | Tips |
|---|---|---|
| **Local folder** | One computer, big image sets | Fastest. Keep a backup of `_originals_untouched/`. |
| **Google Drive** | Several people or agents sharing | Use as the shared source of truth. Verify uploads by reading them back. Cloud-only placeholders must be downloaded before an agent can read them. |
| **Hybrid** (recommended for large scrapbooks) | Thousands of images plus shared docs | Images and scripts local; registers, dossiers and book in Drive. Record both locations in `MASTER_INDEX.md`. |

`scripts/init_case.sh <root> <PREFIX>` builds the whole tree with templates in place. Full layout and every file's columns: [`references/case-folder-and-files.md`](skills/research-family-history/references/case-folder-and-files.md).

---

## How it works, step by step

```mermaid
flowchart TD
    I["1. Intake<br/>who, question, budget, privacy"] --> SU["2. Set up three zones"]
    SU --> CA["3. Catalog the archive<br/>protect, merge, ID, preview,<br/>batch, read, verify, rename"]
    CA --> FI["4. Findings<br/>what the archive proves"]
    FI --> RE["5. Records research<br/>ledger + evidence register"]
    RE --> RC["6. Reconstruct<br/>person and unit chronologies"]
    RC --> IL["7. Illustrate<br/>family items, then public archives"]
    IL --> WR["8. Write<br/>build sheets, chapters,<br/>front and back matter"]
    WR --> VE["9. Verify the export<br/>notes, images, privacy, 2nd reader"]
    VE --> HO["10. Hand off<br/>next specific record"]
    RE -- "new search keys" --> CA
```

| Step | Output |
|---|---|
| 1 Intake | `README.md`, `people.csv`, rules |
| 2 Set up | the folder tree |
| 3 Catalog | `catalog.csv`, `FILENAME_MAP.csv`, sorted and renamed working copies |
| 4 Findings | `findings/<COLLECTION>_FINDINGS.md`, citing image IDs |
| 5 Research | `search_ledger.csv` (every search, including failures), `evidence_register.csv` |
| 6 Reconstruct | `timeline.csv`, `dossiers/<PERSON>_dossier.md`, `exclusions.csv` |
| 7 Illustrate | `external_images.csv` (rights per image), `image_placements.csv` |
| 8 Write | `book/` |
| 9 Verify | `book/exports/`, changelog entry |
| 10 Hand off | dated update, `OPEN_QUESTIONS.md`, the single next record |

---

## The image catalog

Every image gets a stable ID (`SB1-0042`) and one row. Fronts and backs, multi-page letters, and several shots of one album page share a group (`GRP-0042`, seq 1, 2, 3). A future book builder can cite the ID and never reopen the image to know what it says.

| Column | Example (fictional) |
|---|---|
| `image_id` | `SB1-0043` |
| `type` | `postcard` |
| `group_id` / `group_seq` | `GRP-0042` / `2` (the back of SB1-0042) |
| `date` / `date_basis` | `1944-10 (inferred)` / `inferred-from-content` |
| `people` | `Henry; Alice` (names written on it; faces are never identified) |
| `transcription` | `Dear Al, / We crossed this one last week[?]. Quiet now. / Love, H.` |
| `evidence_notes` | `CAPTION: pencil message signed H. INFERENCE: written by Henry... Does not give a date.` |
| `military_relevance` | `high: personal statement about a river crossing` |
| `privacy_flag` | `street address` (masked as `[street address]` in the text) |

Full schema (20 columns), type vocabulary and rules: [`references/image-catalog.md`](skills/research-family-history/references/image-catalog.md). Six sample rows: [`examples/fictional-sample/catalog_sample.csv`](examples/fictional-sample/catalog_sample.csv).

**What an item proves** (the rule that keeps the book honest):

| Item | Proves | Does not prove |
|---|---|---|
| Letter with date and place line | What the writer said, when | That the place line is accurate (censorship) |
| Unit order or morning report | Where the unit was | Where one person was, unless named |
| Postcard, souvenir, patch | Someone kept it | That the person was there |
| APO / FPO number | A mail route | A location |
| Ticket | A seat was sold for a date | That they attended, or liked it |
| Caption in another hand | What a family member believed later | That it is right |

---

## From evidence to a book

The book is written from the registers, not from memory. Each chapter starts as a **build sheet**: documented personal events in one column, unit or local context in the next, exact sources in the third. Prose comes from the first column; context comes in only as far as the reader needs it.

**Structure:** title page · frontispiece · dedication · *a note on the evidence* (the caveats page) · contents · chapters with inline images · afterword · timeline · service summary · notes · sources · how this was researched · acknowledgments · index of illustrations.

**What it reads like** (from the [fictional sample chapter](examples/fictional-sample/sample_chapter.md)):

> The card carries no postmark and no date, and Henry did not name the town. The battalion did. Its own printed route map, which Henry brought home after the war, marks Pont-sur-Rive on 12 October 1944, one of fourteen stops between the Channel coast and the German border.²
>
> *The battalion's route map marks each stop with a date. It follows the unit, not any one man. Calder family scrapbook, SB1-0045.*

Citations live in numbered endnotes and captions, so the story reads straight through while every sentence stays checkable. Unit-only facts name the unit as the subject. Family stories are attributed in the sentence. Nothing is invented: no dialogue, no thoughts, no weather.

Full guide: [`references/narrative-writing.md`](skills/research-family-history/references/narrative-writing.md). Before export, `scripts/check_book.py` catches broken note numbering, missing images, IDs that don't exist and working labels left in the prose.

---

## Hard-earned lessons

These cost real time to learn. The skill bakes them in.

**Protecting the agent (and your time)**
- **Never let an agent open full-size images.** Downscale to ~1000 px first (`make_previews.py`, or `sips -Z 1000` on a Mac). Several sessions died in minutes from this alone.
- **Batch ~8 images per subagent**, with a couple of neighbors marked view-only so fronts and backs aren't split. Each subagent writes to disk and replies with one line.
- **Write listings to files; print counts.** Never paste a big CSV or folder listing into the conversation.
- **Save decisions to disk after every step.** Anything that lives only in the conversation is lost when it gets compacted.
- **Write the handoff before you need it.** A good `CONTINUATION_HANDOFF.md` lets the next session start without asking you anything.

**Protecting the archive**
- **Originals are never touched.** Copy once into `_originals_untouched/`.
- **Dedupe by moving, never deleting.** Duplicates go to `_duplicates_to_review/` with a log. A same-name file with different bytes may be the better photo.
- **Save the rename map before renaming.** Then rename, then re-hash.
- **Rows are append-only through a validator.** Corrections happen once, scripted, with a backup.

**Protecting the truth**
- **Log every search, especially the failures.** Exact query, filters, coverage, result.
- **Blocked is not negative.** A paywall, bot check, login or sandbox network block means "not searched," never "not found." A link an agent couldn't reach is unverified, not dead.
- **Separate evidence classes:** confirmed for the person, corroborated, unit context only, family recollection, inference, conflicting.
- **The unit was there ≠ he was there.** Keep two chronologies.
- **Second-read the important items, and read the most important ones blind.** First reads of handwriting and numbers are wrong more often than they look.
- **Multiple photos of one page are one source,** not corroboration.
- **Don't let known facts fill in an illegible character.**

**The 1973 fire (U.S.)**
- A 1973 fire at the National Personnel Records Center destroyed most Army personnel files for soldiers discharged 1912 to 1960, and many Air Force files from 1947 to 1964. That is a reason to change routes, not to stop: rebuild service from discharge papers (often recorded at the county), unit rosters, pay rolls, morning reports, general orders, VA files and hometown newspapers.

**Money and people**
- **$0 by default.** Paid copies, subscriptions and mailed requests are logged once in `FUTURE_PAID_REQUESTS.md`, not pursued.
- **No new accounts, emails or archive requests** without explicit approval.
- **Protect the living.** No addresses, phone numbers, DNA or sensitive details in anything shared.

---

## Where the records are

A starting map. Details, routes and caveats are in the references.

| Need | Start with | Reference |
|---|---|---|
| U.S. service, any branch, WWI to Vietnam | National Archives (NARA) catalog and St. Louis holdings; rosters, morning reports, muster rolls; state discharge and bonus files | [military-us-field-guide.md](skills/research-family-history/references/military-us-field-guide.md) |
| Unit movements and context | Morning reports, after-action reports, unit histories, official campaign histories, unit association websites | [military-service.md](skills/research-family-history/references/military-service.md) |
| Other countries' forces | UK National Archives (Discovery), Library and Archives Canada, Australian War Memorial, national archives elsewhere | [military-service.md](skills/research-family-history/references/military-service.md) |
| Hometown news, obituaries | Library of Congress newspapers, state digital newspaper programs, library microfilm | [newspapers.md](skills/research-family-history/references/newspapers.md) |
| Census, vital, church, land, immigration | NARA, FamilySearch catalog, state archives, European parish and state archives | [civil-and-international.md](skills/research-family-history/references/civil-and-international.md) |
| Public images for context | NARA (Signal Corps, Navy photos), Naval History and Heritage Command, Library of Congress, university digital collections, Wikimedia Commons (verify rights at the source) | [military-us-field-guide.md](skills/research-family-history/references/military-us-field-guide.md), [narrative-writing.md](skills/research-family-history/references/narrative-writing.md) |

---

## Repository layout

```
familyhistory/
  README.md                         you are here
  LICENSE                           MIT (repository)
  CONTRIBUTING.md                   how to contribute without sharing family data
  skills/research-family-history/   copy this folder into your agent's skills
    SKILL.md                        the method (loads references on demand)
    LICENSE                         MIT-0 (skill folder: copy freely, no attribution needed)
    references/                     detailed routes and guides
    templates/                      every file the case needs
    scripts/                        helper scripts (Python 3, Pillow optional)
  examples/fictional-sample/          invented sample data and chapter
```

---

## Privacy

This repository contains **no real family data**, and contributions must not add any. Your own case folder should stay private.

- Keep a private denylist of family names, towns, unit numbers and service numbers **outside** any folder you publish, and scan before sharing: `python3 scripts/privacy_check.py <path> --denylist ~/.family-denylist.txt --images`
- Strip EXIF location data from images you publish.
- Living relatives' details never leave the private archive.

---

## Contributing

New record routes, lessons, scripts and fixes are welcome. Family data is not. See [CONTRIBUTING.md](CONTRIBUTING.md).

---

## License

The repository is [MIT](LICENSE). The skill folder (`skills/research-family-history/`) is additionally offered under [MIT-0](skills/research-family-history/LICENSE), so individuals and organizations can drop it into their own agents without carrying an attribution notice. Historical records, images and interviews you use keep their own rights.

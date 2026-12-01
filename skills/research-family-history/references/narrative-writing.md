# Writing the book: from registers to a reader edition

The goal is a book a relative reads in an evening and keeps for decades: engaging, accurate, illustrated, and checkable. The reader should feel the person's life move through history. A future researcher should be able to trace any sentence to its source in under a minute. Those two goals do not conflict if citations live in endnotes and captions, and the prose does the storytelling.

All examples below are fictional.

## Before writing: the build sheet

Do not draft from memory or from the dossier prose. Build a sheet per chapter (`book/chapters/NN_slug.build.md`, kept out of the export):

| Documented individual event | Unit or local context | Sources (evidence and catalog IDs) | Image candidates |
|---|---|---|---|
| Letter dated 8 Oct 1944 describes a farmhouse billet | Unit morning report: station in that village, Oct 1944 | E-0141, SB1-0112..0114 | SB1-0112 (letter page), X-0007 (village street, Signal Corps) |

Write from the left column. Add only as much of the middle column as the reader needs to understand what changed for the person. The right columns become notes and captions.

Pull from: `timeline.csv` (person rows and unit rows), `evidence_register.csv`, `catalog.csv` (transcriptions, summaries, story anchors), `external_images.csv`, dossier and findings docs, and recorded family recollections with permission.

## Book structure

```
book/
  00_front_matter.md
    Title page
    Frontispiece (portrait) with caption
    Dedication
    A note on the evidence
    Contents
    (optional) Family at a glance: small chart of the people in the book
    (optional) Map of the journey
  chapters/
    01_<slug>.md ... NN_<slug>.md
  90_back_matter.md
    Afterword / What happened next
    Timeline appendix
    Service summary (if military): units, ranks, awards with orders, campaigns
    Notes (numbered, by chapter)
    Sources (grouped: family archive / official records / published works / image credits)
    How this book was researched (short; points to the private archive)
    Acknowledgments
    Index of illustrations (ID, caption, page or chapter)
```

### Title page

- Title: evocative, specific to the life, not "The History of the X Family." A phrase from a letter, a place, or the arc of the journey works well: *Across the River and Home Again*.
- Subtitle: name and years. *Henry Calder, 1941–1946*.
- Compiled by / written by, with the year and edition (`First family edition, 2026`). Use the compiler's name only if they want it printed.
- Optional epigraph: one short line from a document in the archive, attributed.

### Frontispiece

The best identified portrait of the subject, with a caption that says who identified it: *Henry Calder in Army uniform, about 1943. Family portrait, Calder collection, SB1-0012.*

### Dedication

One to three sentences, warm and specific, written or approved by the family. Name the people the book is for. It may echo a detail from the archive (a child's name in a letter, a phrase from a poem). Never invent a sentiment for a real person; ask.

### A note on the evidence (the caveats page)

The most important page for trust. One page, plain language, no jargon, no evidence-class labels. It tells the reader:

1. **Where the voice comes from:** which letters, diaries or recollections let us hear the person directly.
2. **How dates and places were pinned down:** orders, passes, tickets, morning reports, and what each can and cannot tell us. ("A train ticket tells us the route he was booked on, not who sat beside him.")
3. **Person versus unit:** that some chapters follow the unit's records, and the person's exact movements within them are not always known.
4. **Family memory:** which stories come down through the family and are told as such.
5. **Images:** that captions say whether a photograph is the family's own or a public archive image of the same place or time, and that credits identify which.
6. **Notes:** that numbered notes at the back identify every source, so the story can be read straight through.
7. **What remains unknown,** briefly. Readers trust a book that admits its gaps.

Example opening: *Henry's own voice survives in forty-one letters to Alice. His orders and pay records fix where the Army sent him. For the months between, we followed his battalion's daily reports, which tell us where the unit was but not always where Henry stood.*

### Contents

Chapter titles with page numbers (or links in a digital edition). Chapter titles are story titles, not dates: *The Long Way to the Coast*, *Letters by Lamplight*, *A Bridge Too Late*. A date range can follow in smaller type.

## Chapter craft

### Shape of a chapter

1. **Open on a personal anchor:** a dated letter, a photograph, a ticket, a telegram, an order, a poem. Something the reader can see. Start in a moment, not with background.
2. **Widen to context** in a paragraph or two: what was happening to the unit, the town, the war, the family at home. Use phrases that orient the reader ("To see why the company spent a month in one village, look at the river beside it.").
3. **Return to the person** with the next document.
4. **Close on an image or a line** that points forward: a question, a departure, a letter that ends mid-thought.

Aim for 1,500 to 4,000 words per chapter, 3 to 8 images, 5 to 20 notes. Let the evidence set the length; a chapter built on one letter should be short.

### Voice

- Warm, plain, specific. Short declarative sentences carry weight. Vary rhythm.
- Past tense, third person. Use first names once established.
- Explain unfamiliar terms once, in passing: "V-Mail, the Army's microfilmed letter form."
- Let documents speak in short quotations. Quote the telling phrase, not the paragraph. Keep original spelling; do not add [sic] unless confusion would result.
- Wry humor is welcome when the sources supply it (a griping letter, a mess-hall menu, barracks slang). Never at the subject's expense.

### Honesty without hedging every sentence

The reader should always know how solid the ground is, without a footnote in every line. Use a small, consistent vocabulary:

| Evidence state | How to write it |
|---|---|
| Documented for the person | State it plainly. Note at the end of the sentence or paragraph. |
| Documented for the unit only | Name the unit as the subject: "The battery reached the river on Christmas Day." Not "Henry reached..." |
| Strong inference | "almost certainly", "the most likely", "would have" sparingly, with the reason in the note |
| Family recollection | Attribute it in the sentence: "In the family telling, ..." / "His daughter remembers ..." |
| Unknown | Say so once, briefly, and move on: "The program survives without his account of the evening." |
| Conflicting | Give both in a sentence or put the conflict in the note |

**Never:** invent dialogue, thoughts, feelings, weather, or scenes. Never move the person into a battle because the unit was in it. Never turn a souvenir into proof of a visit. Never let a caption say more than the evidence. If you want to show feeling, quote what someone wrote or let a juxtaposition do the work.

### Context that earns its place

- Every context paragraph should answer a question the reader now has.
- Prefer specific details from dated sources (an after-action report, a unit history, a local newspaper the same week) to general history.
- Cite official histories and reputable books in notes. Keep wire-service and newspaper context labeled as such unless it names the person.
- Bring in the home front: the family's letters, local news, rationing, the town. A war story is also the story of the people waiting.

### Family voices

Record who said it, when, their relationship, and permission. In prose: "His nephew remembers the jacket hanging in the hall closet for decades." In the note: "Family recollection, [relationship], interview 2026-12-01, used with permission." Living people's names appear only with their consent.

## Images in the text

- Place each image directly after the paragraph that discusses it (the `anchor_sentence` in `image_placements.csv`).
- **Caption formula:** *What it shows, in one sentence that adds something the text did not. Collection or custodian, identifier.*
  - Family item: *Henry's birthday cablegram to Alice, stamped 9 August 1944. Calder family scrapbook, SB1-0041.*
  - Public archive: *A treadway bridge goes in at the town, October 1944. U.S. Army Signal Corps, SC 000000 (example number).* followed by a short source link in digital editions.
  - Context image that is not the subject's unit: say so: *Another division's engineers repair a road in the same valley, a week after the company left.*
- Credits always. Rights checked per image (`external_images.csv`). An image with unknown rights stays in the private archive and out of the published book; its citation can stay in the notes.
- Describe what is visible; do not identify faces that are not captioned in the source.
- The image ladder, best first: the family's own identified item; the unit at that time and place; an adjacent unit; the actual site at the period; the site later. Label every rung below the first.

## Notes

- Numbered endnotes, restarting per chapter or running through the book (choose one and keep it). Superscript after the sentence or paragraph, after punctuation.
- One note can cover a paragraph; cite all the sources for it in one note, separated by semicolons.
- **Note formula:** source title or description, creator, date, custodian, series/roll/page/frame or catalog ID, and URL for public sources. Enough that another researcher can find the exact line without guessing which of several hundred images was used.
  - *Henry Calder to Alice Calder, 8 October 1944, letter, Calder family scrapbook, SB1-0112–0114.*
  - *Company B morning reports, October 1944, National Archives, series [number], roll [number], frames [range].*
- Methods, failed searches and evidence debates belong in the dossier. A note may say "See the research archive for the full search."
- Do not cite an image file name from a phone (`IMG_2041.jpg`); cite the catalog ID.

## Back matter

- **Afterword / what happened next:** the rest of the life, briefly, so the war years sit in proportion.
- **Timeline appendix:** a clean table from `timeline.csv` (person rows), with unit rows only where labeled.
- **Service summary:** units with dates, ranks with dates, decorations with issuing headquarters, order number and date, campaigns credited.
- **Sources:** grouped by family archive, official records, published works, image credits. Plain bibliography style.
- **How this book was researched:** two paragraphs: the archive, the registers, the principles (evidence first, unit vs person, family memory labeled), and where the research files live (privately).
- **Index of illustrations:** ID, short caption, chapter.

## Assembly and verification pass

Writing tools and exports mangle superscripts, drop images and renumber notes. Check the **exported** file, not the draft.

1. `python3 scripts/check_book.py book/ --catalog <catalog.csv> --placements work/registers/image_placements.csv` checks: notes numbered consecutively, every superscript has a note and every note is cited, every catalog ID cited exists, every image placement marked `inserted` appears in the text, no working labels (`STATED:`, `INFERENCE:`, `TODO`, `[?]` outside quotations) in prose.
2. Open the export (PDF/DOCX). Count inline images against `image_placements.csv`; mark each `verified-in-export`.
3. Check each caption against its image: content, crop, orientation, reading size.
4. Have a second reader trace one sentence, one award and one image back to the exact source page.
5. Run `scripts/privacy_check.py` on the export and on image metadata.
6. Save the export in `book/exports/` with the date; log it in the changelog.

## Formats

- Draft in Markdown or a shared doc. Markdown + Pandoc gives DOCX, PDF (via LaTeX or a print stylesheet) and EPUB from one source. A Google Doc works for families who want to comment.
- For print: 6x9 in trim, 11 to 12 pt serif body, images at 300 dpi at printed size, captions in a smaller italic or sans.
- For screen: one column, images full width, notes as links.

## Quality bar (read before calling a draft done)

- Could a relative read a chapter aloud at a family dinner without stumbling over citations? 
- Does every factual sentence trace to a note or an earlier note in the same paragraph?
- Is there any place where the unit's story silently became the person's story?
- Does every caption identify what it shows, whose it is, and its ID or credit?
- Does the note on the evidence match what the book actually does?
- Did someone other than the writer check one claim end to end?

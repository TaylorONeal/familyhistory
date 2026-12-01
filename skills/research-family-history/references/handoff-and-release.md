# Handing off, closing a session, and releasing work

## Close every session the same way

1. Save everything to the case folder (not chat, not a temp directory, not Downloads).
2. Re-open each file you wrote; read back each upload.
3. Append to `work/RESEARCH_CHANGELOG.md`: date, who, what changed, which files, which conclusions moved and why.
4. Update `work/OPEN_QUESTIONS.md` and the person's dossier.
5. Write a dated update in `work/updates/YYYY-MM-DD_<topic>.md` with:
   - New discoveries (with evidence IDs)
   - Corrected claims (old vs new)
   - Negative searches, with coverage
   - Blocked searches, with the exact barrier
   - Files saved (paths or links)
   - **The single highest-value next step**: collection, authority, unit, date range and frames still unread
6. If the task is unfinished, update `CONTINUATION_HANDOFF.md` (structure in `agent-operations.md`).

"Research WWII more" gives the next researcher nothing. "Read morning reports for Company B, [unit], January 1945, roll [n], frames 1–400" does.

## Second-reader check before anything is called done

Have someone (a person or a fresh agent with no access to your reasoning) trace one sentence, one award and one image back to the exact source page. Reconcile any correction in every place it appears: dossier, timeline, evidence register, findings, book.

## Corrections after publication

Log the correction in the changelog, replace the derivative in the reader edition, keep both provenance trails, and bump the edition date. Never silently change a published claim.

## Release and privacy

Before anything leaves the private archive (a shared doc, a printed book, a public website, an open-source contribution):

- Remove living people's contact details, addresses, phone numbers, emails, DNA results, medical and disciplinary details, and anything the family has not agreed to share.
- Strip image metadata (EXIF GPS, camera owner) from published derivatives.
- Check filenames, comments, tracked changes and revision history.
- Confirm rights for every image and long quotation.
- Run `scripts/privacy_check.py` with a private denylist of family names, places and numbers (kept outside the published folder).
- Publish only with the owner's explicit approval.

## Contributing lessons back to this repository

Lessons, routes and scripts are welcome. Family data is not. Before opening a pull request, replace every real name, unit, number and place from your own research with a fictional or generic example, and run the privacy check on your diff.

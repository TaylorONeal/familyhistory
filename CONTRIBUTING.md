# Contributing

Thanks for helping other families. Useful contributions:

- New record routes (a state's free discharge collection, a country's war diaries), with what they cover and their limits
- Lessons learned from your own research, written generically
- Script fixes and new helpers (standard library first; Pillow is the only image dependency)
- Better templates or clearer writing guidance

## The one hard rule: no real family data

Do not add real names, units tied to a real person, service numbers, addresses, places that identify a family, photos, record images, or excerpts from your own research. Not in files, commit messages, pull request text, issues or comments.

- Rewrite examples with invented people (see `examples/fictional-sample/`) or neutral placeholders like `[Nth] Engineer Combat Battalion` and `Company B`.
- Rotate examples across states, countries and branches so nothing fingerprints one family.
- Before opening a pull request, scan your changes with your own private denylist kept outside the repo:

```bash
git diff origin/main... | python3 skills/research-family-history/scripts/privacy_check.py - --denylist ~/.family-denylist.txt
python3 skills/research-family-history/scripts/privacy_check.py . --denylist ~/.family-denylist.txt --images
```

## Style

- Plain language, short sentences, no em dashes.
- Every factual claim about an archive or collection should link to the custodian's own page.
- Say what a source can and cannot prove.
- Keep `SKILL.md` lean; put detail in `references/` so agents load it only when needed.

## Scripts

- Python 3.9+, `--help` on every script, print counts not listings, never delete or overwrite user files, dry-run before any rename or move.
- Test on synthetic images: `python3 -c "from PIL import Image; Image.new('RGB',(3000,2000)).save('test.jpg')"`.

# Build report — Compendium reader demonstration

Built 2026-12-18, locally only. Nothing was published, deployed, uploaded,
or sent to anyone.

## What was built

A work-generic static catechism reader in the architecture and visual idiom
of Biblia (`~/workspace/vatican-bible-reader/`): fully static HTML, no
database or app server, client-side full-text search over a static JSON
index, one page per lesson, a stable anchor per question
(`lesson-37.html#q421`), direct reference lookup (`Q 123`, `Lesson 5`,
`Lesson 5, Q 32`), dark mode, text-size control, mobile-friendly, print CSS.

The engine (builder, validator, search, lookup) reads a single JSON data
contract and contains no Baltimore-specific logic. The demonstration text is
a placeholder for the *Compendium of the Catechism of the Catholic Church*,
whose text is © Libreria Editrice Vaticana and is not reproduced anywhere in
this build.

## Source

- **Work:** *A Catechism of Christian Doctrine, No. 2* — the Baltimore
  Catechism No. 2, prepared and enjoined by order of the Third Plenary
  Council of Baltimore; imprimatur 6 April 1885; No. 2, for Confirmation
  classes. Public domain.
- **File:** Project Gutenberg eBook #14552,
  https://www.gutenberg.org/ebooks/14552 — downloaded plain text,
  `sources/baltimore-catechism-no2-gutenberg14552.txt`,
  SHA-256 `f5bf72c0fc3d7eea179026f195afc1bd5348167f4e56ced13ea4b5c9ceecb482`.

## Counts

- **37 lessons, 421 questions**, numbered continuously 1–421.
- Per-lesson ranges: L1 Q1–12 · L2 Q13–20 · L3 Q21–31 · L4 Q32–38 ·
  L5 Q39–50 · L6 Q51–59 · L7 Q60–77 · L8 Q78–93 · L9 Q94–101 ·
  L10 Q102–113 · L11 Q114–121 · L12 Q122–135 · L13 Q136–151 · L14 Q152–165 ·
  L15 Q166–175 · L16 Q176–186 · L17 Q187–194 · L18 Q195–207 · L19 Q208–223 ·
  L20 Q224–230 · L21 Q231–237 · L22 Q238–250 · L23 Q251–261 · L24 Q262–270 ·
  L25 Q271–281 · L26 Q282–291 · L27 Q292–302 · L28 Q303–309 · L29 Q310–314 ·
  L30 Q315–330 · L31 Q331–344 · L32 Q345–360 · L33 Q361–372 · L34 Q373–388 ·
  L35 Q389–396 · L36 Q397–407 · L37 Q408–421.
- Completeness cross-check: 37 lessons / 421 questions, ending with Q. 421
  "What words should we bear always in mind?", is the known structure of the
  1885 No. 2 and matches independent reproductions of the same edition
  (e.g. cin.org's Baltimore Catechism and saintapedia.org's Lesson 37, both
  from the same Gutenberg text). No gaps: numbering verified continuous.

## Validation

`scripts/validate.py` (results in `data/validation.json`):

- Source re-parsed by an independent second code path (line state machine)
  and compared unit-for-unit with the structured JSON: **equal, 421/421**.
- Text parsed back out of the generated HTML compared with the JSON:
  **equal, 421/421**.
- Search index compared with the JSON: **equal**.
- Local links and anchors checked: **544 checked, 0 broken**.
- HTTP smoke test: index, lesson, search, and about pages and all assets
  return 200; search for "original sin" returns 6 hits, first at Lesson 5,
  Q. 47 — correct.

Defect found and fixed during the build: the final answer (Q. 421) at first
ran on into the edition's back matter (the prayers and hymns printed after
the last lesson), because both the importer and the first validator draft
read to the end of the file. Both now cut the text at the back-matter
heading (MORNING PRAYERS); Q. 421's answer is 354 characters and ends, as
printed, at "…according to his works." The fix is verified by the
independent reparse agreeing exactly.

## Deliverables

- `~/workspace/compendium-reader/site/` — the static site (40 HTML pages:
  contents, 37 lesson pages, search, about) plus `assets/`
  (style.css, app.js, work.js, search.json).
- `~/workspace/compendium-reader/compendium-reader-demo.zip` — the site,
  zipped (44 files, ~130 KB).
- `~/workspace/compendium-reader/data/baltimore-catechism-no2.json` — the
  structured text; `data/validation.json` — the validation record.
- `~/workspace/compendium-reader/scripts/` — `import_baltimore.py`,
  `build_site.py`, `validate.py`; `assets-src/` — stylesheet and script the
  builder copies into the site.
- `~/workspace/compendium-reader/README.md` — architecture, data contract,
  and the swap-in procedure.

## Swapping in the Compendium later

Write one importer that emits the same JSON contract from the rights holder's
text — grouping "Part" (4 parts), 598 continuously numbered units, and each
unit's `refs` array filled with its Catechism cross-references
(`{"kind": "ccc", "label": "CCC 27"}`) — then run
`python3 scripts/build_site.py data/compendium.json` and
`python3 scripts/validate.py data/compendium.json`. No engine code changes;
the renderer already displays cross-references under any answer that
carries them (the Baltimore text carries none, so the demo shows none).

## Limitations

- The demonstration excludes the edition's front- and back-matter prayers
  and hymns (not part of the Q&A body); the about page says so.
- Lesson titles are title-cased mechanically from the source's all-caps
  headings.
- Search is all-words substring matching, first 200 hits, no stemming or
  phrase syntax — the same limits as Biblia.
- Direct lookup assumes continuous question numbering across the work
  (true of both the Baltimore Catechism and the Compendium).
- Not browser-screenshot tested; verified by HTTP smoke test, HTML
  parse-back, and link crawl instead.

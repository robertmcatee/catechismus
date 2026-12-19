# Catechismus — a static catechism reader (Compendium reader demonstration)

An independent demonstration, not a Vatican publication and not endorsed by
the Holy See. It contains **no** text of the *Compendium of the Catechism of
the Catholic Church* and no Vatican logos.

## What this is

This reader was built for the *Compendium of the Catechism of the Catholic
Church* (2005): 598 numbered questions and answers in four parts, each with
cross-references to the paragraphs of the *Catechism of the Catholic Church*.
The *Compendium*'s text is © Libreria Editrice Vaticana and is **not**
reproduced here. So that the reader can be shown working end to end, it is
loaded with a public-domain catechism of the same question-and-answer form —
the Baltimore Catechism No. 2 (1885). If the *Compendium*'s rights holder
supplies or licenses its text, the same engine builds the same reader for it
with no code changes (see "Swapping in the Compendium" below).

## Preview

```sh
cd site && python3 -m http.server 8766
# open http://127.0.0.1:8766/
```

Reading pages also work from plain files; search fetches a static JSON index,
so use HTTP (any static host) for the full demonstration.

## Demonstration text and provenance

| Text | Source | Rights |
|---|---|---|
| *A Catechism of Christian Doctrine, No. 2* (the Baltimore Catechism No. 2), prepared and enjoined by order of the Third Plenary Council of Baltimore, imprimatur 6 April 1885; No. 2, for Confirmation classes | Project Gutenberg eBook #14552, https://www.gutenberg.org/ebooks/14552 (file SHA-256 `f5bf72c0fc3d7eea179026f195afc1bd5348167f4e56ced13ea4b5c9ceecb482`) | Public domain |

The edition's prayers and hymns, printed before the lessons and after the
last one, are not part of its question-and-answer body and are excluded; the
importer cuts the text at the back-matter heading (MORNING PRAYERS) that
follows the final question. The catechism body is complete: 37 lessons,
questions numbered continuously 1–421, ending with Q. 421, "What words should
we bear always in mind?" — the known structure of the 1885 No. 2, confirmed
against independent reproductions of the same edition.

## Architecture

Static only: no database, accounts, application server, AI, tracking, or
reader data. One HTML page per lesson, a stable anchor per question
(`lesson-37.html#q421`), a contents page with question ranges, previous/next
navigation (also arrow keys), direct reference entry (`Q 123`, `Lesson 5`,
`Lesson 5, Q 32`), all-words full-text search over a static JSON index
(first 200 hits), light/dark, text size, preferences in localStorage, skip
link, labels, focus rings, print CSS.

```
sources/     downloaded source text + provenance
scripts/     import_baltimore.py · build_site.py (generic) · validate.py
data/        structured JSON per the contract below + validation.json
assets-src/  style.css · app.js (copied into the site at build time)
site/        the finished static site (40 HTML pages)
```

Rebuild: `python3 scripts/import_baltimore.py && python3 scripts/build_site.py &&
python3 scripts/validate.py`

## Data contract (the work-generic part)

`build_site.py` and `validate.py` know nothing about Baltimore. They read one
JSON file of this shape:

```json
{
  "work": {
    "id": "…", "title": "…", "short_title": "…", "language": "en",
    "edition": "…",
    "grouping": {"singular": "Lesson", "plural": "Lessons", "slug": "lesson"},
    "unit":     {"singular": "Question", "plural": "Questions", "slug": "q"},
    "numbering": "continuous",
    "rights": "…",
    "source": {"name": "…", "url": "…", "file": "…", "sha256": "…"},
    "description": "…"
  },
  "parts": [
    {"number": 1, "slug": "lesson-1", "title": "On the End of Man",
     "units": [{"number": 1, "question": "…", "answer": "…",
                "refs": [{"kind": "ccc", "label": "CCC 27"}]}]}
  ]
}
```

`refs` is the cross-reference list: empty for the Baltimore text (its 1885
printing carries none), populated for the *Compendium*, whose margin cites
the *Catechism* paragraph(s) behind each answer. The renderer displays refs
under the answer when present; nothing else changes.

## Swapping in the Compendium

1. Obtain the *Compendium* text in any structured form from the rights holder
   (Libreria Editrice Vaticana / the Dicastery for Communication).
2. Write a small importer (the Baltimore one is the pattern) that emits the
   contract above with: grouping "Part" (four parts), 598 units numbered
   continuously, and each unit's `refs` filled from the printed Catechism
   references.
3. Run `python3 scripts/build_site.py data/compendium.json` and
   `python3 scripts/validate.py data/compendium.json`. The builder, search,
   lookup, and validator run unchanged.

## Validation (2026-12-18)

`validate.py` re-parses the source text by a second code path (a line-based
state machine, not the importer's regex), compares it unit-for-unit with the
JSON and with the text parsed back out of the generated HTML, checks the
search index against the JSON, and checks every local link and anchor.

- Lessons: 37 — source = JSON = HTML
- Questions: 421 — source = JSON = HTML, numbering continuous 1–421
- Local links checked: 544; broken: 0

One defect was caught and fixed during the build: the final answer (Q. 421)
initially ran on into the edition's back matter (prayers and hymns printed
after the last lesson). Both the importer and the validator now cut the text
at the back-matter heading, and Q. 421's answer ends, as printed, at
"…according to his works."

## Limitations

Search is all-words substring matching, capped at 200 hits, with no stemming
or phrase syntax. Direct lookup assumes continuous unit numbering across the
work (true of both the Baltimore Catechism and the *Compendium*). Lesson
titles are title-cased from the source's all-caps headings. No audio or
offline package — deliberately out of scope.

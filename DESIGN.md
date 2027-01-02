# Catechismus — Design Specification

Site: `robertmcatee/catechismus`, published at https://robertmcatee.net/catechismus/ (built output in `docs/`).
This file documents the design as found in the code on 2027-01-01 (`docs/assets/style.css`, `docs/assets/app.js`, `docs/assets/work.js`, page templates in `scripts/build_site.py`, and the generated pages in `docs/`).

## Register and shared system

Record — the same shared Biblia/Catechismus reader system specified in full in the Biblia repo's `DESIGN.md` (`robertmcatee/biblia`, `DESIGN.md`): same colour tokens with the same values in light and dark, same type stack (`'Tobacco Serif', Georgia, 'Times New Roman', serif`), same header/footer chrome, same layout caps (46rem reading column, 72rem wide), same breakpoint (640px), same print rule, and same dark-mode mechanism. The published `docs/assets/style.css` in this repo carries token values identical to Biblia's; no token difference was found in the published code.

Brief restatement of the shared tokens (full table in Biblia's DESIGN.md): `--bg #f7f1e1`, `--paper #fdfaf1`, `--ink #33241a`, `--muted #7a6a55`, `--red #6e1423`, `--gold #a67c2e`, `--line #c9ba98`, `--soft #f3ecd9`, `--focus #1455a3`, `--size 1.16rem` default; dark theme swaps every token under `html[data-theme="dark"]` (e.g. `--bg #16120e`, `--ink #ece0c8`).

## Structural differences from Biblia

- Content unit: lessons and questions, not books/chapters/verses. The demonstration text is Baltimore Catechism No. 2: 37 lessons, 421 questions (stated on the index page). One static page per lesson (`lesson-<n>.html`); each question is an `<article class="qa" id="q<n>">` with a stable anchor.
- Question block (`.qa`): bottom `--line` rule, `padding: 1.15rem .3rem`, `scroll-margin-top: 7rem`; `:target` highlight is the shared `--gold` at 22%. Question (`.q`): `font-size: var(--size)`, weight 600, `line-height: 1.5`; its number (`.qno`) is `--red`, `system-ui, sans-serif`, 700. Answer (`.a`): `var(--size)`, `line-height: 1.7`, indented `1.9rem` (indent removed at ≤640px). Cross-references (`.refs`): `.88rem`, `--muted`, same indent.
- Header nav: Contents / Search / About (labelled "Site"), not Biblia's language modes. Brand is `✠ Catechismus`, tag "Independent demonstration".
- Tools row: a lesson picker (`#part-picker`) and go-to-question form on lesson pages; the index carries only the settings group. Navigation is data-driven from `window.WORK` in `docs/assets/work.js` (grouping singular "Lesson", unit singular "Question", slug `q`); the builder is generic over that contract.
- Index (`.books`): lesson tiles use a wider grid than Biblia's book tiles — `repeat(auto-fill, minmax(min(16rem, 100%), 1fr))` — each tile showing the lesson title (`.pt`) and a muted question-range line (`.pr`, `.85rem`).
- Search: one static index (`assets/search.json`), results capped at 200, each result showing a muted snippet (`.result .snip`); Biblia searches three per-language indexes and has no snippet element.
- No parallel mode, no verse-number toggle, no book/chapter pickers, and no `.text` / `.prow` / `.chapters` rules — those Biblia rules are absent from this stylesheet, and the Q&A rules above are present only here.

## Reading settings and dark mode

Same mechanism as Biblia, with this site's own storage keys (in `docs/assets/app.js`): theme from `localStorage` key `catechism-theme`, falling back to `prefers-color-scheme`, toggled by the `◐` button; text size from key `catechism-size` (default `1.16`, A−/A+ step `0.07`, clamped `0.95–1.6`), applied as the `--size` custom property. No verse-visibility setting.

## Estate kit status — partial

Same status as Biblia, with the differences noted.

- Ribbon (kit, JS-injected): `docs/assets/app.js` ends with the same kit loader as Biblia's — adds the `https://robertmcatee.net/assets/estate/estate.css` link if missing, plants `<div data-estate-ribbon data-font="georgia">` as the first body child, and loads `https://robertmcatee.net/assets/estate/estate.js`. Lesson pages carry no kit tags of their own — verified live: a lesson page's static HTML has no estate link, while the index does.
- Static fallback (kit-classed, allowed): every published page now carries the static estate.css `<link>` and the `<noscript>` ribbon in kit classes (door `Robert MᶜAtee`, stops Projects / The Log), emitted by the builder template. Repaired 2027-01-01: previously only `docs/index.html` and `docs/about.html` carried them and `docs/search.html` had neither, its ribbon arriving only via the `app.js` loader.
- Local copy — REPAIRED 2027-01-01: `docs/assets/style.css` previously opened with four local `@font-face` rules for Tobacco Serif serving local `.otf` files. The rules are removed and the unreferenced font files deleted; the face now comes only from the kit's estate.css (WOFF2 first, then TTF), as STANDARDS-QC.md requires.
- No local `.mc`, no local ribbon CSS/markup outside the allowed noscript fallback, and no grouped estate footer were found; the site's footer is its own one-line footer, as in Biblia.
- Builder gap — REPAIRED 2027-01-01: `assets-src/style.css` was a stale, different stylesheet (Georgia-only stack, different tokens) that the build copied wholesale, and `assets-src/app.js` lacked the kit loader, so a rebuild would have reverted the published tokens, face, and ribbon. `assets-src/style.css` is now the current published design (tokens unchanged, value for value) minus the removed `@font-face` rules; `assets-src/app.js` is the published app.js with the loader; and the template in `scripts/build_site.py` links `assets/style.css?v=4`, emits the estate.css link and noscript ribbon on every page, and reproduces the index page's settings-only tools row. A fresh build was verified to differ from the published pages only by the added kit chrome. The builder still outputs to `site/`; `docs/` is synced from a verified build.

## Design changes

Design changes are made in this file first, then in code.

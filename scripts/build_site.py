#!/usr/bin/env python3
"""Generic static catechism-reader builder.

Reads ONE data file in the catechism-reader JSON contract (see README.md) and
emits a fully static site: contents page, one page per part (lesson), a stable
anchor per unit (question), a search page backed by a static JSON index, and
an about page. No work-specific logic lives here: titles, grouping labels,
counts, and cross-references all come from the data file, so a different
catechism (e.g. the Compendium) builds with no code changes.

Usage: python3 scripts/build_site.py [datafile]   (default: the Baltimore demo)
"""
import html, json, shutil, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SITE = BASE / 'site'
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / 'data' / 'baltimore-catechism-no2.json'
D = json.loads(DATA.read_text(encoding='utf-8'))
W, PARTS = D['work'], D['parts']
E = html.escape
G = W['grouping']            # {singular, plural, slug}
U = W['unit']                # {singular, plural, slug}
BRAND = 'Catechismus'

def write(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding='utf-8')

def page(title, root, body, wide=False, tools=''):
    return f'''<!doctype html><html lang="{W['language']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} — {BRAND}</title><meta name="description" content="Independent static catechism reader demonstration. Demonstration text: {E(W['short_title'])}, public domain.">
<link rel="stylesheet" href="{root}assets/style.css?v=4"><link rel="stylesheet" href="https://robertmcatee.net/assets/estate/estate.css"></head><body data-root="{root}">
<noscript><div class="estate-ribbon estate-ribbon--georgia"><a class="estate-ribbon-door" href="https://robertmcatee.net/">ROBERT MᶜATEE</a><span><a class="estate-ribbon-stop" href="https://robertmcatee.net/projects">Projects</a><a class="estate-ribbon-stop" href="https://robertmcatee.net/log">The Log</a></span></div></noscript>
<a class="skip" href="#main">Skip to text</a><header class="site"><div class="bar">
<a class="brand" href="{root}index.html"><b>✠</b> {BRAND}</a><span class="tag">Independent demonstration</span>
<nav class="modes" aria-label="Site"><a href="{root}index.html">Contents</a><a href="{root}search.html">Search</a><a href="{root}about.html">About</a><button data-act="theme" title="Light or dark" aria-label="Light or dark">◐</button></nav></div>{tools}</header>
<main id="main" class="{'wide' if wide else ''}">{body}</main>
<footer>Demonstration text: {E(W['short_title'])} — {E(W['rights'].lower())}. An independent demonstration — not a Vatican publication and not endorsed by the Holy See. <a href="{root}about.html">About this demonstration</a></footer>
<script src="{root}assets/work.js"></script><script src="{root}assets/app.js"></script></body></html>'''

def tools(root, current=None):
    opts = ''.join(
        f'<option value="{p["slug"]}.html"{" selected" if current and p["slug"] == current else ""}>'
        f'{E(G["singular"])} {p["number"]}: {E(p["title"])}</option>' for p in PARTS)
    return f'''<div class="tools"><label class="sr" for="part-picker">{E(G['singular'])}</label><select id="part-picker">{opts}</select>
<form class="ref" role="search"><label class="sr" for="ref">Go to {E(U['singular'].lower())}</label><input id="ref" placeholder="{U['slug'].upper()} 123 · {G['singular']} 5" autocomplete="off"><button>Go</button></form>
<div class="settings" aria-label="Reading settings"><button data-act="smaller" aria-label="Smaller text">A−</button><button data-act="larger" aria-label="Larger text">A+</button><button data-act="theme" title="Light or dark">◐</button></div></div>'''

def settings_tools():
    return ('<div class="tools"><div class="settings" aria-label="Reading settings">'
            '<button data-act="smaller" aria-label="Smaller text">A−</button>'
            '<button data-act="larger" aria-label="Larger text">A+</button>'
            '<button data-act="theme" title="Light or dark">◐</button></div></div>')

def refs_html(refs):
    if not refs:
        return ''
    items = ' · '.join(E(r.get('label', '')) for r in refs)
    return f'<p class="refs">Cross-references: {items}</p>'

def unit_html(u):
    return (f'<article class="qa" id="{U["slug"]}{u["number"]}">'
            f'<h3 class="q"><span class="qno">{u["number"]}.</span>{E(u["question"])}</h3>'
            f'<div class="a">{E(u["answer"])}</div>{refs_html(u.get("refs") or [])}</article>')

def contents_html(root):
    items = []
    for p in PARTS:
        first, last = p['units'][0]['number'], p['units'][-1]['number']
        items.append(f'<li><a href="{root}{p["slug"]}.html"><span class="pt">{E(G["singular"])} {p["number"]}: {E(p["title"])}</span>'
                     f'<span class="pr">{U["plural"]} {first}–{last} · {len(p["units"])}</span></a></li>')
    return '<ul class="books contents">' + ''.join(items) + '</ul>'

def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / 'assets').mkdir(parents=True)
    for f in (BASE / 'assets-src').iterdir():
        shutil.copy(f, SITE / 'assets' / f.name)

    total = sum(len(p['units']) for p in PARTS)
    meta = {
        'grouping': G, 'unit': U, 'short_title': W['short_title'],
        'parts': [{'slug': p['slug'], 'number': p['number'], 'title': p['title'],
                   'first': p['units'][0]['number'], 'last': p['units'][-1]['number'],
                   'count': len(p['units'])} for p in PARTS],
        'units': {str(u['number']): p['slug'] for p in PARTS for u in p['units']},
    }
    write(SITE / 'assets/work.js', 'window.WORK=' + json.dumps(meta, ensure_ascii=False) + ';')
    rows = [[p['slug'], p['number'], p['title'], u['number'], u['question'], u['answer']]
            for p in PARTS for u in p['units']]
    write(SITE / 'assets/search.json', json.dumps(rows, ensure_ascii=False, separators=(',', ':')))

    hero = f'''<section class="hero"><div class="rule">✠</div><h1>{BRAND}</h1>
<p>A static catechism reader: every {U['singular'].lower()} at a stable address, the whole text searchable, nothing sent to a server. This reader was built for the <i>Compendium of the Catechism of the Catholic Church</i>; its text is not reproduced here.</p>
<p class="edition">Demonstration text: {E(W['title'])} — the {E(W['short_title'])} (1885), public domain. {len(PARTS)} {G['plural'].lower()}, {total} {U['plural'].lower()}.</p>
<form class="ref"><label class="sr" for="ref">Go to {E(U['singular'].lower())}</label><input id="ref" placeholder="{U['slug'].upper()} 123 · {G['singular']} 5 · {G['singular']} 5, {U['slug'].upper()} 32" autocomplete="off"><button>Read</button></form>
<p><a href="{PARTS[0]['slug']}.html">Begin at {E(G['singular'])} {PARTS[0]['number']}</a> · <a href="search.html">Search the text</a> · <a href="about.html">About this demonstration</a></p></section>'''
    write(SITE / 'index.html', page(W['short_title'], '', hero + f'<h2 class="testament">Contents</h2>' + contents_html(''), wide=True, tools=settings_tools()))

    write(SITE / 'search.html', page('Search', '', f'''<h1 class="chapter">Search</h1>
<form id="search-form" class="tools" style="padding:0"><input name="q" type="search" placeholder="original sin" style="flex:1" required><button>Search</button></form>
<p class="note">All words must occur in the {U['singular'].lower()} or its answer. The index is a static file; nothing is sent to a server.</p><div id="results" aria-live="polite"></div>'''))

    write(SITE / 'about.html', page('About this demonstration', '', f'''<h1 class="chapter">About this demonstration</h1>
<p><b>What this is.</b> This site is an independent demonstration of a reader built for the <i>Compendium of the Catechism of the Catholic Church</i> (2005) — a work of 598 numbered questions and answers, each carrying cross-references to the paragraphs of the <i>Catechism of the Catholic Church</i>.</p>
<p><b>What it is not.</b> The text of the <i>Compendium</i> is © Libreria Editrice Vaticana and is <b>not</b> reproduced here. No Vatican affiliation or endorsement is claimed or implied, and no Vatican logos are used.</p>
<p><b>The demonstration text.</b> So that the reader can be shown working end to end, it is loaded with a public-domain catechism of the same question-and-answer form: the <i>{E(W['title'])}</i> — the {E(W['short_title'])}, {E(W['edition'])}. Text: {E(W['source']['name'])}, <a href="{E(W['source']['url'])}">{E(W['source']['url'])}</a> ({E(W['rights'].lower())}). The prayers and hymns printed before and after the lessons in that edition are not part of its question-and-answer body and are not included.</p>
<p><b>Architecture.</b> An importer converts a source text to structured JSON (work → {G['plural'].lower()} → numbered {U['plural'].lower()}, each with an optional cross-reference list), a validator recounts and compares every {U['singular'].lower()}, and a builder emits one static HTML page per {G['singular'].lower()} with a stable anchor per {U['singular'].lower()}. No database, accounts, application server, tracking, or reader data. If the <i>Compendium</i>'s rights holder supplies or licenses its text in any structured form, the same importer contract, validator, and builder produce this same reader for the <i>Compendium</i> — its four parts, 598 {U['plural'].lower()}, and Catechism cross-references included — with no code changes.</p>'''))

    for i, p in enumerate(PARTS):
        def link(j, rel, label):
            if j < 0 or j >= len(PARTS):
                return '<span></span>'
            q = PARTS[j]
            return f'<a rel="{rel}" href="{q["slug"]}.html">{label} {E(G["singular"])} {q["number"]}: {E(q["title"])}</a>'
        pager = (f'<nav class="pager" aria-label="{E(G["plural"])}">{link(i - 1, "prev", "←")}'
                 f'<span class="sp"></span>{link(i + 1, "next", "") .replace("</a>", " →</a>")}</nav>')
        body = (f'<div class="kicker">{E(W["short_title"])}</div>'
                f'<h1 class="chapter">{E(G["singular"])} {p["number"]}</h1>'
                f'<p class="edition">{E(p["title"])} · {U["plural"]} {p["units"][0]["number"]}–{p["units"][-1]["number"]}</p>'
                + pager + ''.join(unit_html(u) for u in p['units']) + pager)
        write(SITE / f'{p["slug"]}.html', page(f'{G["singular"]} {p["number"]}: {p["title"]}', '', body, tools=tools('', p['slug'])))
    print('built', sum(1 for _ in SITE.rglob('*.html')), 'HTML pages,', total, U['plural'].lower())

if __name__ == '__main__':
    main()

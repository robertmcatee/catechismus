#!/usr/bin/env python3
"""Validate the catechism-reader build, Biblia-style:

1. Re-parse the source text by a second, independent code path (a line-based
   state machine, not the importer's regex) and compare it unit-for-unit with
   the structured JSON.
2. Parse the text back out of the generated HTML lesson pages and compare it
   with the JSON.
3. Check the search index against the JSON.
4. Check every local link and anchor in the generated site.

Writes data/validation.json; exits non-zero on any failure.
Usage: python3 scripts/validate.py [datafile]
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SITE = BASE / 'site'
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / 'data' / 'baltimore-catechism-no2.json'
D = json.loads(DATA.read_text(encoding='utf-8'))
W = D['work']
errors = []

# ---- 1. independent reparse of the source (line state machine) ----
SRC = BASE / W['source']['file']
raw = SRC.read_text(encoding='utf-8')
body = raw.split('*** START OF THE PROJECT GUTENBERG EBOOK', 1)[1].split(
    '*** END OF THE PROJECT GUTENBERG EBOOK', 1)[0]

ONES = {'FIRST':1,'SECOND':2,'THIRD':3,'FOURTH':4,'FIFTH':5,'SIXTH':6,'SEVENTH':7,
        'EIGHTH':8,'NINTH':9,'TENTH':10,'ELEVENTH':11,'TWELFTH':12,'THIRTEENTH':13,
        'FOURTEENTH':14,'FIFTEENTH':15,'SIXTEENTH':16,'SEVENTEENTH':17,'EIGHTEENTH':18,
        'NINETEENTH':19,'TWENTIETH':20,'THIRTIETH':30}
TENS = {'TWENTY':20,'THIRTY':30}
def ordinal(w):
    p = w.split('-')
    return ONES[p[0]] if len(p) == 1 else TENS[p[0]] + ONES[p[1]]
SMALL = {'the','of','and','on','in','to','a','an','for','from','by','or'}
def titlecase(s):
    return ' '.join((w.lower() if i and w.lower() in SMALL else w.lower().capitalize())
                    for i, w in enumerate(s.split()))
def clean(lines):
    return re.sub(r'\s+', ' ', ' '.join(lines)).strip()

parts2, cur, mode, qbuf, abuf, qn = [], None, None, [], [], None
prev_blank, done = True, False
def flush():
    global qn
    if cur is not None and qn is not None:
        cur['units'].append({'number': qn, 'question': clean(qbuf), 'answer': clean(abuf), 'refs': []})
    qn = None
for ln in body.splitlines():
    if done:
        break
    s = ln.strip()
    mh = re.fullmatch(r'LESSON ([A-Z-]+)', s)
    # Back matter (prayers/hymns) begins at a standalone all-caps heading
    # after a blank line, while an answer is open: stop there.
    if mh is None and mode == 'a' and prev_blank and re.fullmatch(r"[A-Z][A-Z .,'-]{3,}", s):
        flush(); done = True; break
    prev_blank = not s
    if mh:
        flush()
        cur = {'number': ordinal(mh.group(1)), 'slug': '', 'title': '', '_t': [], 'units': []}
        parts2.append(cur); mode = 'title'; continue
    if cur is None:
        continue
    if mode == 'title':
        if s and not re.match(r'\d+\.\s+Q\.', s):
            cur['_t'].append(s); continue
        cur['title'] = titlecase(' '.join(cur.pop('_t')))
        cur['slug'] = f"lesson-{cur['number']}"
        mode = 'body'
    mq = re.match(r'(\d+)\.\s+Q\.\s*(.*)', s)
    if mq:
        flush(); qn = int(mq.group(1)); qbuf = [mq.group(2)]; abuf = []; mode = 'q'; continue
    ma = re.match(r'A\.\s*(.*)', s)
    if ma and mode == 'q':
        abuf = [ma.group(1)]; mode = 'a'; continue
    if mode == 'q' and s:
        qbuf.append(s)
    elif mode == 'a' and s:
        abuf.append(s)
flush()

if len(parts2) != len(D['parts']):
    errors.append(f'reparse: {len(parts2)} lessons vs JSON {len(D["parts"])}')
for a, b in zip(parts2, D['parts']):
    if (a['number'], a['title'], len(a['units'])) != (b['number'], b['title'], len(b['units'])):
        errors.append(f"reparse mismatch at lesson {a['number']}: {a['title']!r}/{len(a['units'])} vs {b['title']!r}/{len(b['units'])}")
        continue
    for ua, ub in zip(a['units'], b['units']):
        if (ua['number'], ua['question'], ua['answer']) != (ub['number'], ub['question'], ub['answer']):
            errors.append(f"reparse mismatch at Q{ua['number']}")

# numbering continuity
nums = [u['number'] for p in D['parts'] for u in p['units']]
if nums != list(range(1, len(nums) + 1)):
    errors.append('question numbering is not continuous from 1')

# ---- 2. parse back out of the generated HTML ----
class QAParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.units, self.cur, self.field = [], None, None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'article' and a.get('class') == 'qa':
            self.cur = {'id': a.get('id'), 'question': '', 'answer': ''}
        elif self.cur is not None and tag == 'h3':
            self.field = 'question'
        elif self.cur is not None and tag == 'div' and a.get('class') == 'a':
            self.field = 'answer'
    def handle_endtag(self, tag):
        if tag == 'article' and self.cur is not None:
            self.cur['question'] = re.sub(r'\s+', ' ', self.cur['question']).strip()
            self.cur['answer'] = re.sub(r'\s+', ' ', self.cur['answer']).strip()
            self.units.append(self.cur); self.cur = None; self.field = None
        elif tag in ('h3', 'div'):
            self.field = None
    def handle_data(self, data):
        if self.cur is not None and self.field:
            self.cur[self.field] += data

html_units = 0
for p in D['parts']:
    f = SITE / f"{p['slug']}.html"
    if not f.exists():
        errors.append(f'missing page {f.name}'); continue
    parser = QAParser(); parser.feed(f.read_text(encoding='utf-8'))
    if len(parser.units) != len(p['units']):
        errors.append(f"{f.name}: {len(parser.units)} units in HTML vs {len(p['units'])} in JSON")
    for hu, ju in zip(parser.units, p['units']):
        q = re.sub(r'^\d+\.\s*', '', hu['question'])
        if hu['id'] != f"q{ju['number']}" or q != ju['question'] or hu['answer'] != ju['answer']:
            errors.append(f"{f.name}: HTML mismatch at Q{ju['number']}")
    html_units += len(parser.units)

# ---- 3. search index ----
rows = json.loads((SITE / 'assets/search.json').read_text(encoding='utf-8'))
flat = [(p['slug'], p['number'], p['title'], u['number'], u['question'], u['answer'])
        for p in D['parts'] for u in p['units']]
if [tuple(r) for r in rows] != flat:
    errors.append('search index does not match JSON')

# ---- 4. local links and anchors ----
ids = {}
for f in SITE.rglob('*.html'):
    ids[str(f.relative_to(SITE))] = set(re.findall(r'id="([^"]+)"', f.read_text(encoding='utf-8')))
links = broken = 0
for f in SITE.rglob('*.html'):
    rel = str(f.relative_to(SITE))
    for href in re.findall(r'(?:href|src)="([^"]+)"', f.read_text(encoding='utf-8')):
        if href.startswith(('http://', 'https://', 'mailto:', 'data:')):
            continue
        target, _, frag = href.partition('#')
        target = target.split('?', 1)[0]  # cache-busting query strings are not part of the path
        links += 1
        if target:
            tpath = (f.parent / target).resolve()
            try:
                trel = str(tpath.relative_to(SITE.resolve()))
            except ValueError:
                broken += 1; errors.append(f'{rel}: link escapes site: {href}'); continue
            if tpath.is_dir():
                trel = trel + '/index.html' if trel else 'index.html'
                tpath = SITE / trel
            if not tpath.exists():
                broken += 1; errors.append(f'{rel}: broken link {href}'); continue
        else:
            trel = rel
        if frag and frag not in ids.get(trel, set()):
            broken += 1; errors.append(f'{rel}: broken anchor {href}')

report = {
    'work': W['short_title'],
    'lessons': len(D['parts']),
    'questions_json': len(nums),
    'questions_reparse': sum(len(p['units']) for p in parts2),
    'questions_html': html_units,
    'local_links_checked': links,
    'broken_links': broken,
    'errors': errors,
    'ok': not errors,
}
(BASE / 'data' / 'validation.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
print(json.dumps(report, indent=1))
sys.exit(0 if not errors else 1)

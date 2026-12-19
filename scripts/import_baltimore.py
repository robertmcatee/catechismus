#!/usr/bin/env python3
"""Import the Baltimore Catechism No. 2 (Project Gutenberg #14552) into the
generic catechism-reader JSON contract (see README.md "Data contract").

This importer is source-specific, like Biblia's USFX importer; the contract it
emits is not. Any catechism whose text can be expressed as parts -> numbered
question/answer units (with optional cross-references) can feed the same
builder and validator unchanged.
"""
import hashlib, json, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SRC = BASE / 'sources' / 'baltimore-catechism-no2-gutenberg14552.txt'
OUT = BASE / 'data' / 'baltimore-catechism-no2.json'

ONES = {'FIRST':1,'SECOND':2,'THIRD':3,'FOURTH':4,'FIFTH':5,'SIXTH':6,'SEVENTH':7,
        'EIGHTH':8,'NINTH':9,'TENTH':10,'ELEVENTH':11,'TWELFTH':12,'THIRTEENTH':13,
        'FOURTEENTH':14,'FIFTEENTH':15,'SIXTEENTH':16,'SEVENTEENTH':17,'EIGHTEENTH':18,
        'NINETEENTH':19,'TWENTIETH':20,'THIRTIETH':30}
TENS = {'TWENTY':20,'THIRTY':30,'FORTY':40}

def ordinal(words):
    parts = words.split('-')
    if len(parts) == 1:
        return ONES[parts[0]]
    return TENS[parts[0]] + ONES[parts[1]]

SMALL = {'the','of','and','on','in','to','a','an','for','from','by','or'}
def titlecase(s):
    out = []
    for i, w in enumerate(s.split()):
        lw = w.lower()
        out.append(lw if (i and lw in SMALL) else lw.capitalize())
    return ' '.join(out)

def unwrap(s):
    return re.sub(r'\s+', ' ', s).strip()

def main():
    raw = SRC.read_text(encoding='utf-8')
    sha = hashlib.sha256(SRC.read_bytes()).hexdigest()
    body = raw.split('*** START OF THE PROJECT GUTENBERG EBOOK', 1)[1]
    body = body.split('*** END OF THE PROJECT GUTENBERG EBOOK', 1)[0]
    # The Q&A body ends with the last question; the edition then prints
    # prayers and hymns (back matter). Cut at the standalone all-caps
    # heading that follows the last question (here: MORNING PRAYERS).
    last_q = max(m.start() for m in re.finditer(r'(?m)^\d+\.\s+Q\.\s+', body))
    cut = re.search(r'\n\s*\n\s*\n\s*[A-Z][A-Z .,\'-]{3,}\s*\n', body[last_q:])
    if cut:
        body = body[:last_q + cut.start()]

    # Split into lesson segments on ^LESSON <ORDINAL>$ lines.
    lines = body.splitlines()
    starts = [i for i, ln in enumerate(lines) if re.fullmatch(r'LESSON [A-Z-]+', ln.strip())]
    if not starts:
        sys.exit('no lessons found')
    parts = []
    expected_q = 1
    for k, st in enumerate(starts):
        en = starts[k + 1] if k + 1 < len(starts) else len(lines)
        seg = lines[st:en]
        lnum = ordinal(seg[0].strip().split(' ', 1)[1])
        # Title: the non-blank lines after the header, up to the first blank
        # line that follows them (and never a question line).
        title_lines, j = [], 1
        while j < len(seg):
            ln = seg[j].strip()
            if ln:
                if re.match(r'\d+\.\s+Q\.', ln):
                    break
                title_lines.append(ln)
            elif title_lines:
                break
            j += 1
        title = titlecase(' '.join(title_lines))
        text = '\n'.join(seg[j:])
        # Questions: N. Q. <question> A. <answer>, both possibly line-wrapped.
        qmarks = list(re.finditer(r'(?m)^(\d+)\.\s+Q\.\s+', text))
        units = []
        for qi, m in enumerate(qmarks):
            n = int(m.group(1))
            if n != expected_q:
                sys.exit(f'numbering break in lesson {lnum}: expected Q{expected_q}, found Q{n}')
            expected_q += 1
            chunk_end = qmarks[qi + 1].start() if qi + 1 < len(qmarks) else len(text)
            chunk = text[m.end():chunk_end]
            am = re.search(r'(?m)^A\.\s+', chunk)
            if not am:
                sys.exit(f'Q{n}: no answer found')
            question = unwrap(chunk[:am.start()])
            answer = unwrap(chunk[am.end():])
            if not question or not answer:
                sys.exit(f'Q{n}: empty question or answer')
            units.append({'number': n, 'question': question, 'answer': answer, 'refs': []})
        parts.append({'number': lnum, 'slug': f'lesson-{lnum}', 'title': title, 'units': units})

    data = {
        'work': {
            'id': 'baltimore-catechism-no2',
            'title': 'A Catechism of Christian Doctrine, No. 2',
            'short_title': 'Baltimore Catechism No. 2',
            'language': 'en',
            'edition': 'Prepared and enjoined by order of the Third Plenary Council of '
                       'Baltimore (imprimatur 6 April 1885); No. 2, for Confirmation classes',
            'grouping': {'singular': 'Lesson', 'plural': 'Lessons', 'slug': 'lesson'},
            'unit': {'singular': 'Question', 'plural': 'Questions', 'slug': 'q'},
            'numbering': 'continuous',
            'rights': 'Public domain',
            'source': {
                'name': 'Project Gutenberg eBook #14552',
                'url': 'https://www.gutenberg.org/ebooks/14552',
                'file': 'sources/baltimore-catechism-no2-gutenberg14552.txt',
                'sha256': sha,
            },
            'description': 'The Baltimore Catechism No. 2 (1885): 37 lessons, 421 questions '
                           'and answers, in the public domain.',
        },
        'parts': parts,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    total = sum(len(p['units']) for p in parts)
    print(f"imported {len(parts)} lessons, {total} questions -> {OUT.relative_to(BASE)}")

if __name__ == '__main__':
    main()

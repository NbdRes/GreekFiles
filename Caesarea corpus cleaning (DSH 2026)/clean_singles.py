"""Collect the single inscriptions of every site (read only), clean each one, write it to <out>/<site>/.
Cleaning = the same two steps as clean_corpus.py: drop words written only in capitals without diacritics, then strip diacritics.
Usage: python3 clean_singles.py <Inscriptions folder> <out>"""
import os, re, sys, ast, json, collections, unicodedata
B, OUT = sys.argv[1], sys.argv[2]
tree = ast.parse(open(os.path.join(os.path.dirname(__file__), 'clean_corpus.py'), encoding='utf-8').read())
keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in ('is_greek_letter', 'drop_caps', 'strip_diacritics')) or (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'WORD')]
exec(compile(ast.Module(body=keep, type_ignores=[]), 'clean_corpus', 'exec'))
single = re.compile(r'^(iAph\d+|SIRAR\d+|Corinthia\d+|Edessa\d+|Thesaleonica\d+|Constantinopolis\d+|\d+)\.txt$')
found = {}
for root, _, files in sorted(os.walk(B)):
    if os.path.relpath(root, B).startswith(('corpus', 'Background')): continue
    for f in sorted(files):
        if single.match(f): found.setdefault(f, open(os.path.join(root, f), encoding='utf-8').read())
log = collections.defaultdict(collections.Counter)
for f, t in found.items():
    s = (re.match(r'[A-Za-z]+', f) or [None])[0] or 'Caesarea'
    x, n = drop_caps(t.replace('﻿', ''))
    x = ' '.join(strip_diacritics(x).split())
    log[s]['inscriptions'] += 1; log[s]['caps_words_removed'] += n
    greek = sum(any(is_greek_letter(c) for c in w) for w in x.split())
    if not greek: log[s]['left_empty_and_dropped'] += 1; continue
    os.makedirs(os.path.join(OUT, s), exist_ok=True)
    open(os.path.join(OUT, s, f), 'w', encoding='utf-8').write(x)
json.dump({k: dict(v) for k, v in log.items()}, open(os.path.join(OUT, 'clean_singles_log.json'), 'w'), indent=1)
for s in sorted(log): print(s, dict(log[s]))

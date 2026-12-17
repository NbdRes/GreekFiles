"""Build a cleaned copy of the 391 inscription chunks (the source corpus is read only and never changed).
Steps, applied cumulatively, each written to its own folder so their effect can be measured:
  S1 remove the header lines of the grouped files ('# Group', '# Total words', ..., '=====')
  S2 insert a line break between inscriptions where the grouping joined them with no space
     (boundaries found by matching each original inscription, letters only, against the chunk)
  S3 remove words written entirely in capitals without any diacritic (diplomatic transcription
     and unresolved letters)
  S4 Unicode NFC, remove all diacritics, lunate sigma -> sigma (removes the tonos/oxia gap)
S4 = corpus_clean. File names are unchanged, so the matrix order is the same as in the original.
Usage: python3 clean_corpus.py <Inscriptions folder> <output folder>"""
import os, re, sys, json, zipfile, html, unicodedata, collections
SRC, OUT = sys.argv[1], sys.argv[2]
CORP = os.path.join(SRC, 'corpus')
HEADER = re.compile(r'^(#.*|=+)\s*$')

def is_greek_letter(ch):
    return unicodedata.category(ch).startswith('L') and ('GREEK' in unicodedata.name(ch, '') or 'COPTIC' in unicodedata.name(ch, ''))
def key_of(ch):
    b = unicodedata.normalize('NFD', ch)[0].lower()
    return {'ς': 'σ', 'ϲ': 'σ'}.get(b, b)
def letters(text):
    """(key string, positions in text) for Greek letters only."""
    ks, ps = [], []
    for i, ch in enumerate(text):
        if is_greek_letter(ch): ks.append(key_of(ch)); ps.append(i)
    return ''.join(ks), ps

def read_xlsx(fn):
    z = zipfile.ZipFile(fn)
    S = [html.unescape(re.sub('<[^>]+>', '', s)) for s in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode(), re.S)]
    rows = re.findall(r'<row [^>]*>(.*?)</row>', z.read('xl/worksheets/sheet1.xml').decode(), re.S)
    def cells(r):
        out = {}
        for ref, t, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>(?:<v>([^<]*)</v>)?', r):
            out[ref] = S[int(v)] if 't="s"' in t and v else (v or '')
        return out
    H = cells(rows[0]); inv = {v: k for k, v in H.items()}
    return [{h: c.get(inv[h], '') for h in inv} for c in map(cells, rows[1:])]

def site(fn):
    m = re.match(r'([A-Za-z]+)', fn)
    return {'iAph': 'Aphrodisias', 'Thesaleonica': 'Thessalonica'}.get(m.group(1), m.group(1)) if m else 'Caesarea'

# ---- pools of original inscriptions per site
pool = collections.defaultdict(list)
for r in read_xlsx(os.path.join(SRC, 'Caesarea_Greek_Inscriptions.xlsx')):
    if r.get('Text', '').strip(): pool['Caesarea'].append(r['Text'])
for r in read_xlsx(os.path.join(SRC, 'Aphrodisias', 'IAph_The Late Antique Inscriptions From Aphrodisias_updated.xlsx')):
    for col in ('Text', 'old Text'):
        if r.get(col, '').strip(): pool['Aphrodisias'].append(r[col])
for d, s in (('Corinthia', 'Corinthia'), ('Thessalonica', 'Thessalonica'), ('Constantinopolis', 'Constantinopolis'), ('Edessa', 'Edessa')):
    g = os.path.join(SRC, d, 'processed', 'grouped')
    for od in os.listdir(g):
        if od.endswith('_originals'):
            for f in os.listdir(os.path.join(g, od)):
                pool[s].append(open(os.path.join(g, od, f), encoding='utf-8').read())
P = 6
index = {}
for s, texts in pool.items():
    keys = {letters(t)[0] for t in texts}; keys.discard('')
    idx = collections.defaultdict(list); short = []
    for k in keys:
        (idx[k[:P]] if len(k) >= P else short).append(k)
    for v in idx.values(): v.sort(key=len, reverse=True)
    index[s] = (idx, sorted(short, key=len, reverse=True))

def separate(text, s):
    """insert '\n' at every inscription start that is not already preceded by whitespace."""
    if s not in index: return text, 0, 0, 0
    idx, short = index[s]; K, pos = letters(text); cur, starts, matched = 0, [], 0
    while cur < len(K):
        best = next((k for k in idx.get(K[cur:cur + P], []) if K.startswith(k, cur)), None)
        if best is None: best = next((k for k in short if K.startswith(k, cur)), None)
        if best: starts.append(cur); cur += len(best); matched += len(best)
        else: cur += 1
    cuts = [pos[i] for i in starts[1:] if pos[i] > 0 and not text[pos[i] - 1].isspace()]
    for p in sorted(cuts, reverse=True): text = text[:p] + '\n' + text[p:]
    return text, len(cuts), matched, len(K)

WORD = re.compile(r'[^\W\d_]+', re.U)
def drop_caps(text):
    n = 0
    def f(m):
        nonlocal n
        w = m.group(0); d = unicodedata.normalize('NFD', w)
        if any(is_greek_letter(c) for c in w) and all(not c.isalpha() or c.isupper() for c in w) and not any(unicodedata.category(c) == 'Mn' for c in d):
            n += 1; return ' '
        return w
    return WORD.sub(f, text), n
def strip_diacritics(text):
    t = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    t = unicodedata.normalize('NFC', t).replace('ϲ', 'σ').replace('Ϲ', 'Σ')
    return t.replace('᾽', '').replace('᾿', '').replace('῀', '').replace('ͺ', '')

STEPS = ['S1_headers', 'S2_separators', 'S3_no_caps', 'corpus_clean']
for st in STEPS: os.makedirs(os.path.join(OUT, st), exist_ok=True)
log = collections.defaultdict(lambda: collections.Counter())
for fn in sorted(os.listdir(CORP)):
    if not fn.endswith('.txt'): continue
    s = site(fn); x = open(os.path.join(CORP, fn), encoding='utf-8').read()
    lines = x.split('\n'); x1 = '\n'.join(l for l in lines if not HEADER.match(l))
    log[s]['header_lines'] += sum(1 for l in lines if HEADER.match(l))
    x2, cuts, matched, total = separate(x1, s)
    log[s]['boundaries_inserted'] += cuts; log[s]['letters_matched'] += matched; log[s]['letters_total'] += total
    x3, nc = drop_caps(x2); log[s]['caps_words_removed'] += nc
    x4 = strip_diacritics(x3)
    log[s]['files'] += 1
    for st, t in zip(STEPS, (x1, x2, x3, x4)):
        open(os.path.join(OUT, st, fn), 'w', encoding='utf-8').write(t)
json.dump({k: dict(v) for k, v in log.items()}, open(os.path.join(OUT, 'cleaning_log.json'), 'w'), ensure_ascii=False, indent=1)
for s, c in log.items():
    cov = c['letters_matched'] / c['letters_total'] if c['letters_total'] else 0
    print(f"{s:17s} files {c['files']:3d} | header lines {c['header_lines']:4d} | boundaries inserted {c['boundaries_inserted']:4d} | letters matched to originals {cov:6.1%} | caps words removed {c['caps_words_removed']:5d}")

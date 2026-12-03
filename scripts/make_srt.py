"""Subtitles (.srt) for a render, from where the VO layers sit in the rendered comp + whisper word timings.

    python make_srt.py <project_dir> <vo_layers.json> <out.srt>

vo_layers.json is written by render.jsx: [{line, start, in, out, stretch}] in render time (work-area start = 0).
Words come from _claude/vo_words.json (vo_analyze.py). The text is what Amanda actually says; spelling and capitals
are taken from _claude/script.json wherever a spoken word matches (or nearly matches) a script word, so names like
"Zluri's", "BI Dashboards", "X-axis" come out right even when whisper mishears them ("Zuluri's").
Per-line overrides: _claude/srt_text.json {"7": "For the metric, simply count the requests."} - the override must
have the same number of words as whisper heard (hyphenated words count as one); use it to fix a misheard word.

Cues: one sentence per cue; sentences longer than 2 x 42 chars or 6.5s split at the comma nearest the middle
(else the word gap nearest the middle). Each cue starts on its first word and holds 0.35s after its last word.
"""
import difflib, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
P, LAYERS, OUT = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
C = os.path.join(P, '_claude')
MAXC, MAXDUR, LINE = 84, 6.5, 42

words = json.load(open(os.path.join(C, 'vo_words.json'), encoding='utf-8'))
layers = json.load(open(LAYERS, encoding='utf-8'))
script = {}
sp = os.path.join(C, 'script.json')
if os.path.exists(sp):
    script = {str(i + 1): s for i, s in enumerate(json.load(open(sp, encoding='utf-8')).get('lines', []))}
over = {}
op = os.path.join(C, 'srt_text.json')
if os.path.exists(op):
    over = json.load(open(op, encoding='utf-8'))

norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower().replace('’', "'"))


def spoken(n):
    """[(token, t0, t1)] in file time, hyphen pieces merged ("x", "-axis" -> "x-axis")."""
    m = []
    for w, a, b in words[n]['words']:
        w = w.strip().replace('’', "'")
        if m and w.startswith('-'): m[-1] = [m[-1][0] + w, m[-1][1], b]
        elif w: m.append([w, a, b])
    return m


def fix_spelling(toks, line):
    """Use the script's spelling/capitals for spoken words that match a script word; keep whisper's punctuation."""
    ref = script.get(line, '').replace('’', "'").split()
    if not ref: return toks
    out = list(toks)
    sm = difflib.SequenceMatcher(None, [norm(t) for t in toks], [norm(r) for r in ref], autojunk=False)
    for op, i0, i1, j0, j1 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i1 - i0 == j1 - j0):
            for i, j in zip(range(i0, i1), range(j0, j1)):
                if op == 'replace' and difflib.SequenceMatcher(None, norm(toks[i]), norm(ref[j])).ratio() < 0.75:
                    continue
                core = re.sub(r'^\W+|\W+$', '', ref[j])
                # a capital that only marks the script's sentence start ("... numbers. But") is not a spelling:
                # keep the spoken sentence's own case for the first letter there
                if (j == 0 or re.search(r'[.!?]["\']?$', ref[j - 1])) and core[1:] == core[1:].lower():
                    w0 = re.sub(r'^\W+', '', toks[i])[:1]
                    if w0: core = w0 + core[1:]
                lead = re.match(r'^\W*', toks[i]).group(0); tail = re.search(r'\W*$', toks[i]).group(0)
                out[i] = lead + core + tail
    return out


def split_cues(items):
    sents, cur = [], []
    for it in items:
        cur.append(it)
        if re.search(r'[.!?]["\']?$', it[0]): sents.append(cur); cur = []
    if cur: sents.append(cur)
    out = []

    def split(c):
        txt = ' '.join(x[0] for x in c)
        if len(c) == 1 or (len(txt) <= MAXC and c[-1][2] - c[0][1] <= MAXDUR): out.append(c); return
        L, best, pos = len(txt), None, 0
        for i in range(len(c) - 1):
            pos += len(c[i][0]) + 1
            sc = abs(pos - L / 2) - (L if c[i][0].endswith((',', ';', ':')) else 0)
            if best is None or sc < best[0]: best = (sc, i)
        split(c[:best[1] + 1]); split(c[best[1] + 1:])
    for s in sents: split(s)
    return out


def wrap(txt):
    if len(txt) <= LINE: return txt
    w, best = txt.split(), None
    for i in range(1, len(w)):
        a, b = ' '.join(w[:i]), ' '.join(w[i:])
        sc = abs(len(a) - len(b)) + (100 if max(len(a), len(b)) > LINE else 0)
        if best is None or sc < best[0]: best = (sc, a + '\n' + b)
    return best[1]


def ts(t):
    ms = max(0, int(round(t * 1000)))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return '%02d:%02d:%02d,%03d' % (h, m, s, ms)


cues, warn = [], []
for L in sorted(layers, key=lambda x: x['start']):
    n = str(L['line'])
    if n not in words:
        warn.append('line %s: no word timings in vo_words.json (alt take swapped in?) - skipped' % n); continue
    sw = spoken(n)
    toks = [w[0] for w in sw]
    if n in over:
        o = over[n].replace('’', "'").split()
        if len(o) == len(toks): toks = o
        else: warn.append('line %s: srt_text.json override has %d words, whisper heard %d - ignored' % (n, len(o), len(toks)))
    else:
        toks = fix_spelling(toks, n)
    k = L.get('stretch', 100) / 100.0
    items = [(t, L['start'] + a * k, L['start'] + b * k) for t, (_, a, b) in zip(toks, sw)]
    items = [it for it in items if it[1] >= L['in'] - 0.05 and it[1] < L['out']]   # words the layer trims away
    for c in split_cues(items):
        cues.append([c[0][1], c[-1][2], ' '.join(x[0] for x in c)])

cues.sort()
for i, c in enumerate(cues):
    nxt = cues[i + 1][0] if i + 1 < len(cues) else 1e9
    c[1] = min(max(c[1] + 0.35, c[0] + 1.0), nxt - 0.05)
with open(OUT, 'w', encoding='utf-8', newline='\r\n') as f:
    for i, (a, b, t) in enumerate(cues, 1):
        f.write('%d\n%s --> %s\n%s\n\n' % (i, ts(a), ts(b), wrap(t)))
for i, (a, b, t) in enumerate(cues, 1): print('%2d %6.2f-%6.2f  %s' % (i, a, b, t))
for w in warn: print('!!', w)
print('wrote', OUT)

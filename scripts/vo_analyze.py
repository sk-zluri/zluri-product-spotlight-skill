"""Measure every VO line: speech start/end + pauses (ffmpeg silencedetect) and word timings (whisper medium.en).

    python vo_analyze.py [project_dir]            -> _claude/vo_timing.json, _claude/vo_words.json

Checks each transcript against _claude/script.json (if present: {"lines": ["...", ...]}) and flags lines whose
wording differs (a mispronounced/garbled take should be regenerated). Use medium.en: small.en drops words.
"""
import difflib, glob, json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
OUT = os.path.join(P, '_claude')
files = {}
for f in glob.glob(os.path.join(glob.escape(P), 'VOs', 'Amanda-Warm-VO-Line-*.mp3')):
    m = re.search(r'Line-(\d+)\.mp3$', f)
    if m: files[int(m.group(1))] = f
if not files: sys.exit('no VOs/Amanda-Warm-VO-Line-N.mp3 files')

tim = {}
for n, f in sorted(files.items()):
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode())
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'silencedetect=noise=-42dB:d=0.12', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
    sil = list(zip(st, en + [dur] * (len(st) - len(en))))
    s0 = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    tail = [s for s in sil if s[1] >= dur - 0.02]
    s1 = tail[0][0] if tail else dur
    gaps = [(round(a, 2), round(b, 2)) for a, b in sil if a > s0 + 0.05 and b < dur - 0.02]
    tim[str(n)] = dict(file=f, dur=round(dur, 3), start=round(s0, 3), end=round(s1, 3), gaps=gaps)
json.dump(tim, open(os.path.join(OUT, 'vo_timing.json'), 'w'), indent=1)

import whisper
model = whisper.load_model('medium.en')
script = None
sp = os.path.join(OUT, 'script.json')
if os.path.exists(sp):
    script = json.load(open(sp, encoding='utf-8')).get('lines')
words = {}
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('’', "'")).split()
for n, f in sorted(files.items()):
    r = model.transcribe(f, word_timestamps=True, temperature=0, condition_on_previous_text=False, language='en')
    ws = [w for s in r['segments'] for w in s.get('words', [])]
    words[str(n)] = dict(text=r['text'].strip(), words=[(w['word'], round(w['start'], 2), round(w['end'], 2)) for w in ws])
    t = tim[str(n)]
    flag = ''
    if script and n <= len(script):
        ratio = difflib.SequenceMatcher(None, norm(script[n - 1]), norm(r['text'])).ratio()
        if ratio < 0.9: flag = '  !! differs from script (%.2f): %s' % (ratio, script[n - 1])
    print('L%-2d %5.2fs speech %.2f-%.2f pauses %s | %s%s' % (n, t['dur'], t['start'], t['end'], t['gaps'], r['text'].strip(), flag), flush=True)
json.dump(words, open(os.path.join(OUT, 'vo_words.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote vo_timing.json + vo_words.json')

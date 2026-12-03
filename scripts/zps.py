"""Zluri Product Spotlight project CLI. Run from anywhere; --project defaults to the current directory.

  python zps.py setup  --title "Custom Widgets in BI Dashboards" [--date 14thOct]   folder structure + Save-1 from template
  python zps.py build  [--from N] [--force] [--template]       plan.json -> next Save-N (built fresh from Save-1 unless --from)
  python zps.py render [--save N]                 render latest (or given) save -> Renders/...-vX.Y.mp4 (next working version) + .srt beside it
  python zps.py approve [--v X.Y]                 the USER approved a render: it becomes the next whole version (v0.4 -> v1)
  python zps.py srt    [--v X.Y]                  rebuild the subtitles of a render (after fixing _claude/srt_text.json)

Render versions: everything the agent renders is a DECIMAL working version (v0.1, v0.2, ...). Only a render the user
has approved gets a whole number: `approve` renames v0.4 -> v1, and later revisions continue as v1.1, v1.2, ... until
the user approves again (-> v2). Never give a render a whole number yourself.
  python zps.py dump   --save N                   dump a save to _claude/dumps/save-N.json/.txt (layers, keys, eases)
  python zps.py diff   A B                        diff two dumps (save numbers) - use it to learn the user's own edits
  python zps.py exprcheck [--save N]              list expression errors
  python zps.py status                            what exists, which saves were edited by hand since we built them

Project layout created by setup (mirrors the user's projects):
  AE Files/  Assets/  BG Music/  Footage/  PP Project/  Renders/  VOs/Alt Takes/  _claude/ (scripts, plan, analysis)
"""
import argparse, datetime, glob, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
TEMPLATE = os.path.join(SKILL, 'template', 'Product-Spotlight-Template.aep')
TFOOT = os.path.join(SKILL, 'template', '(Footage)')
TRACK = 'mornings-swoop-main-version-02-03-12897.mp3'
sys.stdout.reconfigure(encoding='utf-8')


def ordinal_date(d):
    n = d.day
    suf = 'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return '%d%s%s' % (n, suf, d.strftime('%b'))


def kebab(s):
    return re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-')


def two_lines(title):
    """Balanced 2-line intro title; line 2 should not start with a lowercase word ("Custom Widgets in\rBI Dashboards")."""
    w = title.split()
    if len(w) < 3: return title
    best = None
    for i in range(1, len(w)):
        a, b = ' '.join(w[:i]), ' '.join(w[i:])
        cost = abs(len(a) - len(b)) + (8 if w[i][0].islower() else 0)
        if best is None or cost < best[0]: best = (cost, a + '\r' + b)
    return best[1]


def cfg_path(p):
    return os.path.join(p, '_claude', 'project.json')


def load(p):
    return json.load(open(cfg_path(p), encoding='utf-8'))


def store(p, c):
    json.dump(c, open(cfg_path(p), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


def saves(p, c):
    r = {}
    for f in glob.glob(os.path.join(glob.escape(p), 'AE Files', c['save_prefix'] + '-Save-*.aep')):
        m = re.search(r'-Save-(\d+)\.aep$', f)
        if m: r[int(m.group(1))] = f
    return r


def run_ae(script, job, p, timeout=1800):
    jp = os.path.join(p, '_claude', 'job_' + os.path.splitext(script)[0] + '.json')
    json.dump(job, open(jp, 'w', encoding='utf-8'), indent=1)
    return subprocess.call([sys.executable, os.path.join(HERE, 'run_ae.py'), script, jp, '--timeout', str(timeout)])


def fwd(x):
    return x.replace('\\', '/')


def cmd_setup(a):
    p = a.project
    date = a.date or ordinal_date(datetime.date.today())
    for d in ['AE Files', 'Assets', 'BG Music', 'Footage', 'PP Project', 'Renders', os.path.join('VOs', 'Alt Takes'), '_claude']:
        os.makedirs(os.path.join(p, d), exist_ok=True)
    c = {}
    if os.path.exists(cfg_path(p)):
        c = load(p)
    c.update(title=a.title or c.get('title'), date=c.get('date', date))
    if a.date: c['date'] = a.date
    if a.title_intro: c['title_intro'] = a.title_intro.replace('|', '\r')
    elif a.title or 'title_intro' not in c: c['title_intro'] = two_lines(c['title'] or '')
    if not c['title']:
        sys.exit('--title is required the first time')
    c['save_prefix'] = 'Product-Spotlight-%s' % c['date']
    # name slug: --slug, else the folder's "Feature Spotlight - <X>" suffix (the user's convention), else the title
    m = re.match(r'(?:Feature|Product) Spotlight\s*-\s*(.+)$', os.path.basename(os.path.normpath(p)))
    c['slug'] = kebab(a.slug or c.get('slug') or (m.group(1) if m else c['title']))
    c['main_name'] = 'Zluri-Product-Spotlight-%s-%s-v1' % (c['slug'], c['date'])
    c['render_prefix'] = 'Zluri-Product-Spotlight-%s-%s' % (c['slug'], c['date'])
    c.setdefault('builds', {})
    s1 = os.path.join(p, 'AE Files', c['save_prefix'] + '-Save-1.aep')
    if not os.path.exists(s1):
        shutil.copy2(TEMPLATE, s1)
        print('created', s1)
    else:
        print('kept existing', s1)
    copies = [(os.path.join(TFOOT, 'BG Music', TRACK), os.path.join(p, 'BG Music', TRACK)),
              (os.path.join(TFOOT, 'Assets', 'zluri-logo-old.png'), os.path.join(p, 'Assets', 'zluri-logo-old.png'))]
    for f in os.listdir(os.path.join(TFOOT, 'Assets', 'Zluri Final Logos')):
        copies.append((os.path.join(TFOOT, 'Assets', 'Zluri Final Logos', f), os.path.join(p, 'Assets', 'Zluri Final Logos', f)))
    for s, d in copies:
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if not os.path.exists(d): shutil.copy2(s, d)
    store(p, c)
    foot = [f for f in glob.glob(os.path.join(glob.escape(p), 'Footage', '*')) if f.lower().endswith(('.mp4', '.mov', '.mkv'))]
    print(json.dumps(c, indent=1))
    print('footage:', foot or 'NONE - ask the user to drop the screen recording into Footage/')


def latest_footage(p):
    foot = sorted([f for f in glob.glob(os.path.join(glob.escape(p), 'Footage', '*')) if f.lower().endswith(('.mp4', '.mov', '.mkv'))], key=os.path.getmtime)
    if not foot: sys.exit('no recording in Footage/')
    return foot[-1]


def vo_files(p):
    r = {}
    for f in glob.glob(os.path.join(glob.escape(p), 'VOs', 'Amanda-Warm-VO-Line-*.mp3')):
        m = re.search(r'Line-(\d+)\.mp3$', f)
        if m: r[int(m.group(1))] = f
    return r


def lufs(f):
    """Integrated loudness (LUFS) and true peak (dBFS) of an audio file."""
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    tail = err[err.rfind('Summary:'):]
    i = re.search(r'I:\s*(-?[\d.]+) LUFS', tail); pk = re.search(r'Peak:\s*(-?[\d.]+) dBFS', tail)
    return float(i.group(1)), float(pk.group(1)) if pk else 0.0


def conform_vo(p, files):
    """AE mis-decodes ElevenLabs mp3s (big c2pa ID3 tag, no Xing header): it estimates the duration from the file size
    (tag included) and the audio drops to silence part-way through the line (seen on Account Review v1: lines 1/6/7,
    -20 dB / silent halves). So the build imports clean PCM WAVs (VOs/_wav/, tags stripped) instead of the mp3s."""
    # Level-match the lines as well: takes generated on different days differ by several dB (Account Review v0.4:
    # lines 2-3 were 4-6 dB quieter than the rest). Every line is brought to the loudness of the loudest line, with
    # its peak kept under -1 dBFS.
    out = {}
    wd = os.path.join(p, 'VOs', '_wav'); os.makedirs(wd, exist_ok=True)
    gp = os.path.join(wd, 'gains.json')
    old = json.load(open(gp)) if os.path.exists(gp) else {}
    meas = {k: lufs(f) for k, f in sorted(files.items())}
    target = max(m[0] for m in meas.values())
    gains = {}
    for k, f in sorted(files.items()):
        g = round(min(target - meas[k][0], -1.0 - meas[k][1]), 2)
        gains[str(k)] = g
        w = os.path.join(wd, 'Amanda-Warm-VO-Line-%d.wav' % k)
        if not os.path.exists(w) or os.path.getmtime(w) < os.path.getmtime(f) or old.get(str(k)) != g:
            subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', f, '-map_metadata', '-1', '-vn', '-ac', '1', '-ar', '48000',
                                   '-af', 'volume=%.2fdB' % g, '-c:a', 'pcm_s16le', w])
        out[k] = w
    json.dump(gains, open(gp, 'w'), indent=1)
    print('VO level match (dB, target %.1f LUFS):' % target, gains)
    return out


def hand_edited(p, c):
    """Saves whose file changed after we built them (the user edited them in AE)."""
    out = []
    for n, f in saves(p, c).items():
        b = c['builds'].get(str(n))
        if b and abs(os.path.getmtime(f) - b['mtime']) > 2: out.append(n)
    return out


def cmd_build(a):
    p = a.project; c = load(p); S = saves(p, c)
    edited = hand_edited(p, c)
    newest = max(S)
    if (newest in edited or str(newest) not in c['builds'] and newest != 1) and not a.force:
        sys.exit('Save-%d was edited by hand (or not built by this tool). Dump + diff it against the last build and fold '
                 'the user\'s changes into plan.py first (or patch on top of it with --from %d). Use --force to ignore.' % (newest, newest))
    src = TEMPLATE if a.template else S[a.__dict__['from'] or 1]
    n = newest + 1
    out = os.path.join(p, 'AE Files', '%s-Save-%d.aep' % (c['save_prefix'], n))
    vo = conform_vo(p, vo_files(p))
    alt = sorted(glob.glob(os.path.join(glob.escape(p), 'VOs', 'Alt Takes', '*.mp3')))
    relink = {TRACK: os.path.join(p, 'BG Music', TRACK),
              'zluri-logo': os.path.join(p, 'Assets', 'zluri-logo-old.png'),
              'zluri-logo-new': os.path.join(p, 'Assets', 'Zluri Final Logos', 'Zluri Lockup-Knockout&Colour.png')}
    job = dict(src=fwd(src), out=fwd(out), plan=fwd(os.path.join(p, '_claude', 'plan.json')), footage=fwd(latest_footage(p)),
               main_name=c['main_name'], title_intro=c.get('title_intro', c['title']), title_top=c['title'],
               vo=[dict(line=k, file=fwd(v)) for k, v in sorted(vo.items())], alt_takes=[fwd(x) for x in alt],
               relink={k: fwd(v) for k, v in relink.items()})
    rc = run_ae('build.jsx', job, p)
    if os.path.exists(out):
        c['builds'][str(n)] = dict(mtime=os.path.getmtime(out), from_save=a.__dict__['from'] or 1,
                                   at=datetime.datetime.now().isoformat(timespec='seconds'))
        store(p, c)
        print('built', out)
    return rc


VER = r'-v(\d+)(?:\.(\d+))?\.mp4$'


def render_versions(p, c):
    """[(major, minor or None, file)] of the renders in Renders/. minor None = a whole (user-approved) version."""
    r = []
    for f in glob.glob(os.path.join(glob.escape(p), 'Renders', c['render_prefix'] + '-v*.mp4')):
        m = re.search(VER, f)
        if m: r.append((int(m.group(1)), int(m.group(2)) if m.group(2) is not None else None, f))
    return sorted(r, key=lambda x: (x[0], -1 if x[1] is None else x[1]))


def next_version(p, c):
    """Next working version: <last approved whole version>.<next decimal>. v0.1, v0.2 ... until the user approves
    (-> v1), then v1.1, v1.2 ..."""
    major = int(c.get('approved', 0))
    minors = [mi for ma, mi, f in render_versions(p, c) if ma == major and mi is not None]
    return '%d.%d' % (major, (max(minors) + 1) if minors else 1)


def cmd_render(a):
    p = a.project; c = load(p); S = saves(p, c)
    n = a.save or max(S)
    v = next_version(p, c)
    out = os.path.join(p, 'Renders', '%s-v%s.mp4' % (c['render_prefix'], v))
    vo_out = os.path.join(p, '_claude', 'vo_layers-v%s.json' % v)
    rc = run_ae('render.jsx', dict(src=fwd(S[n]), out=fwd(out), vo_out=fwd(vo_out)), p, timeout=3600)
    if os.path.exists(out):
        c.setdefault('renders', {})['v%s' % v] = dict(save=n)
        store(p, c)
        print('rendered', out)
        make_srt(p, c, v)
    return rc


def make_srt(p, c, v):
    """Renders/<name>-vN.srt beside the mp4, from the VO layer positions render.jsx recorded for that render."""
    lay = os.path.join(p, '_claude', 'vo_layers-v%s.json' % v)
    out = os.path.join(p, 'Renders', '%s-v%s.srt' % (c['render_prefix'], v))
    if not os.path.exists(lay): print('!! no', lay, '- re-render to get subtitles'); return 1
    if not os.path.exists(os.path.join(p, '_claude', 'vo_words.json')): print('!! run vo_analyze.py first for subtitles'); return 1
    return subprocess.call([sys.executable, os.path.join(HERE, 'make_srt.py'), p, lay, out])


def cmd_srt(a):
    p = a.project; c = load(p)
    v = a.v or latest_working(p, c)
    return make_srt(p, c, v)


def latest_working(p, c):
    w = [(ma, mi) for ma, mi, f in render_versions(p, c) if mi is not None]
    if not w: sys.exit('no working (decimal) render in Renders/')
    return '%d.%d' % max(w)


def cmd_approve(a):
    """The user approved a working render: it becomes the next whole version (v0.4 -> v1, v1.2 -> v2). Run this ONLY
    when the user has said so in their own words. Renames the mp4, its srt and the VO-layer record."""
    p = a.project; c = load(p)
    v = a.v or latest_working(p, c)
    new = str(int(c.get('approved', 0)) + 1)
    pre = os.path.join(p, 'Renders', c['render_prefix'])
    if not os.path.exists('%s-v%s.mp4' % (pre, v)): sys.exit('no render v%s' % v)
    if os.path.exists('%s-v%s.mp4' % (pre, new)): sys.exit('v%s already exists' % new)
    for ext in ('.mp4', '.srt'):
        if os.path.exists('%s-v%s%s' % (pre, v, ext)): os.rename('%s-v%s%s' % (pre, v, ext), '%s-v%s%s' % (pre, new, ext))
    lay = os.path.join(p, '_claude', 'vo_layers-v%s.json')
    if os.path.exists(lay % v): os.rename(lay % v, lay % new)
    r = c.setdefault('renders', {})
    r['v' + new] = dict(r.pop('v' + v, {}), approved_from='v' + v, approved_at=datetime.datetime.now().isoformat(timespec='seconds'))
    c['approved'] = int(new)
    store(p, c)
    print('v%s approved by the user -> v%s. Further revisions render as v%s.1, v%s.2, ...' % (v, new, new, new))


def cmd_dump(a):
    p = a.project; c = load(p); S = saves(p, c)
    d = os.path.join(p, '_claude', 'dumps'); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'save-%d.json' % a.save)
    rc = run_ae('dump.jsx', dict(src=fwd(S[a.save]), out=fwd(out)), p)
    subprocess.call([sys.executable, os.path.join(HERE, 'aep_dump_text.py'), out, out[:-5] + '.txt'])
    return rc


def cmd_diff(a):
    d = os.path.join(a.project, '_claude', 'dumps')
    A, B = [os.path.join(d, 'save-%d.txt' % x) for x in (a.a, a.b)]
    return subprocess.call(['diff', A, B]) if shutil.which('diff') else subprocess.call(['fc', A, B])


def cmd_exprcheck(a):
    p = a.project; c = load(p); S = saves(p, c)
    return run_ae('expr_check.jsx', dict(src=fwd(S[a.save or max(S)])), p)


def cmd_status(a):
    p = a.project; c = load(p); S = saves(p, c)
    print(json.dumps(c, indent=1, ensure_ascii=False))
    print('saves:', sorted(S), ' hand-edited since build:', hand_edited(p, c))
    print('VO lines:', sorted(vo_files(p)))
    print('renders:', sorted(os.path.basename(f) for f in glob.glob(os.path.join(glob.escape(p), 'Renders', '*.mp4'))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', default=os.getcwd())
    sp = ap.add_subparsers(dest='cmd', required=True)
    s = sp.add_parser('setup'); s.add_argument('--title'); s.add_argument('--date'); s.add_argument('--title-intro', help='2-line intro title, | marks the break'); s.add_argument('--slug', help='name slug for comp/render, e.g. Custom-BI-Dashboards')
    s = sp.add_parser('build'); s.add_argument('--from', type=int); s.add_argument('--force', action='store_true'); s.add_argument('--template', action='store_true', help='build from the skill template instead of Save-1 (use when Save-1 is not a clean template copy)')
    s = sp.add_parser('render'); s.add_argument('--save', type=int)
    s = sp.add_parser('srt'); s.add_argument('--v', help='render version, e.g. 0.5 (default: latest working version)')
    s = sp.add_parser('approve'); s.add_argument('--v', help='working version the user approved, e.g. 0.4 (default: latest)')
    s = sp.add_parser('dump'); s.add_argument('--save', type=int, required=True)
    s = sp.add_parser('diff'); s.add_argument('a', type=int); s.add_argument('b', type=int)
    s = sp.add_parser('exprcheck'); s.add_argument('--save', type=int)
    sp.add_parser('status')
    a = ap.parse_args()
    a.project = os.path.abspath(a.project)
    return globals()['cmd_' + a.cmd](a)


if __name__ == '__main__':
    sys.exit(main() or 0)

"""ElevenLabs VO helpers. Runs INSIDE browser-harness (js, click_at_xy, fill_input, press_key, scroll, cdp are
pre-imported there). Usage:

    browser-harness <<'PY'
    PROJECT = r'D:\\Zluri Files\\<Month Year>\\<Project>'
    exec(open(r'D:\\Zluri Files\\Skills\\zluri-product-spotlight\\scripts\\elevenlabs_vo.py').read())
    setup_downloads()
    print(check_settings())                 # voice + sliders must match reference/script-and-vo.md before generating
    print(gen_line(1, "In this week's Product Spotlight, ...", "In this week"))
    PY

gen_line(n, text, prefix) generates once (2 takes), then downloads take 1 -> VOs/Amanda-Warm-VO-Line-n.mp3 and
take 2 -> VOs/Alt Takes/Amanda-Warm-VO-Line-n-take2.mp3 from the History panel. `prefix` = the first words of the
line, used to find its History rows. If the line already has 2 History rows it only downloads (no credits spent).

Hard-won gotchas (Oct 2026):
- Both takes download with the SAME filename: move each file away before fetching the next (done here).
- A stale "Download" button is not proof a generation finished: wait for 2 NEW History rows for this text.
- The History search box is flaky: find rows by their text instead (row_centers) and scroll them into view.
- A History row's download opens a format menu: click the VISIBLE "MP3" entry (hidden stale ones sit at x=0).
- Coordinates (x>1440 for the History panel, download icon at x=1855) assume the usual full-screen Chrome
  window; if rows are not found, take a screenshot and adjust.
"""
import os, json, shutil, time

VO = os.path.join(PROJECT, 'VOs')
DL = os.path.join(PROJECT, '_claude', 'vo_dl')


def setup_downloads():
    os.makedirs(DL, exist_ok=True); os.makedirs(os.path.join(VO, 'Alt Takes'), exist_ok=True)
    for f in os.listdir(DL): os.remove(os.path.join(DL, f))
    return cdp("Browser.setDownloadBehavior", behavior="allow", downloadPath=DL, eventsEnabled=True)


def check_settings():
    """Read what the TTS page shows: selected voice + slider labels/values (verify against the brand settings)."""
    return js("""(function(){var t=document.body.innerText;var i=t.indexOf('Settings');return t.slice(Math.max(0,i-200),i+900)})()""")


def credits():
    return js("""(function(){var e=[...document.querySelectorAll('*')].find(x=>x.children.length==0&&/credits remaining/.test(x.innerText||''));return e?e.innerText:''})()""")


def row_centers(prefix):
    return json.loads(js("""(function(p){var r=[];document.querySelectorAll('span').forEach(function(e){var b=e.getBoundingClientRect();if(b.x>1440&&e.children.length==0&&(e.innerText||'').indexOf(p)==0){r.push(Math.round(b.y+20))}});return JSON.stringify(r)})(%s)""" % json.dumps(prefix)))


def ensure_visible(prefix):
    js("""(function(p){var s=[...document.querySelectorAll('span')].filter(e=>e.getBoundingClientRect().x>1440&&e.children.length==0&&(e.innerText||'').indexOf(p)==0);if(s.length)s[0].scrollIntoView({block:'center'});})(%s)""" % json.dumps(prefix))
    time.sleep(1.2)
    ys = sorted(row_centers(prefix))
    if len(ys) >= 2 and ys[0] > 250 and ys[1] < 980: return ys
    raise RuntimeError('cannot bring %r into view: %r' % (prefix, ys))


def get_one(prefix, k, dest):
    ys = ensure_visible(prefix)
    y = [ys[1], ys[0]][k]                     # older (lower) row = take 1
    for f in os.listdir(DL): os.remove(os.path.join(DL, f))
    press_key('Escape'); time.sleep(0.4)
    click_at_xy(1600, y); time.sleep(1.2)
    js("document.querySelectorAll('audio').forEach(a=>a.pause())")
    click_at_xy(1855, y); time.sleep(1.2)
    mp3 = json.loads(js("""(function(){var e=[...document.querySelectorAll('p')].find(x=>x.innerText.trim()=='MP3'&&x.getBoundingClientRect().x>0);if(!e)return 'null';var b=e.getBoundingClientRect();return JSON.stringify([b.x+b.width/2,b.y+b.height/2+9])})()"""))
    if not mp3: raise RuntimeError('no MP3 menu at y=%s' % y)
    click_at_xy(*mp3)
    for i in range(40):
        time.sleep(0.5)
        fs = [f for f in os.listdir(DL) if f.endswith('.mp3')]
        if fs:
            time.sleep(0.8); shutil.move(os.path.join(DL, fs[0]), dest); press_key('Escape'); return os.path.basename(dest)
    raise RuntimeError('download timeout %s' % dest)


def fetch(n, prefix, k):
    dest = os.path.join(VO, 'Amanda-Warm-VO-Line-%s.mp3' % n) if k == 0 else os.path.join(VO, 'Alt Takes', 'Amanda-Warm-VO-Line-%s-take2.mp3' % n)
    for attempt in range(3):
        try: return get_one(prefix, k, dest)
        except Exception as e: print('  retry', n, k, e, flush=True); time.sleep(1)
    return 'FAILED %s/%s' % (n, k)


def gen_line(n, text, prefix):
    if len(row_centers(prefix)) >= 2:
        print('  already generated, downloading only', flush=True)
    else:
        js("document.querySelectorAll('audio').forEach(a=>a.pause())")
        fill_input('textarea[aria-label="Main textarea"]', text); time.sleep(0.8)
        v = js("document.querySelector('textarea[aria-label=\"Main textarea\"]').value")
        if v != text: raise RuntimeError('textarea mismatch: %r' % v)
        b = json.loads(js("""(function(){var g=[...document.querySelectorAll('button')].find(e=>/^(Re)?[Gg]enerate speech/.test(e.innerText.trim()));var r=g.getBoundingClientRect();return JSON.stringify([r.x+r.width/2,r.y+r.height/2])})()"""))
        c0 = credits()
        click_at_xy(*b)
        for i in range(120):
            time.sleep(1)
            if len(row_centers(prefix)) >= 2: break
        else:
            raise RuntimeError('generation did not appear in History for line %s' % n)
        time.sleep(2)
        js("document.querySelectorAll('audio').forEach(a=>a.pause())")
        print('  credits', c0, '->', credits(), flush=True)
    return fetch(n, prefix, 0), fetch(n, prefix, 1)

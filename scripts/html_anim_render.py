"""Render an HTML animation to a video with alpha (ProRes 4444 .mov) that After Effects can layer over the edit.

    python html_anim_render.py <scene.html> <out.mov> [--fps 30] [--size 3840x2160] [--t0 0] [--t1 END]
    python html_anim_render.py <scene.html> <out.png> --still 12.5 [--query bg=1]      one frame, for checking the design

Use it for custom scenes the brand template has no layers for (a problem-statement animation, a diagram): build the
scene in HTML/CSS with the Zluri design system, then render it here and place it with P.overlay(...) in plan.py.

The page contract (see reference/opening-animation.md and the example scene):
  - the page is exactly --size px with a transparent background;
  - window.DURATION = clip length in seconds;
  - window.seek(s) puts every animation at s seconds from the clip start (pause Web Animations and set currentTime;
    never rely on real time, so every frame is exact and repeatable).
"""
import os, subprocess, sys
from playwright.sync_api import sync_playwright


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


html, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
fps = float(arg('--fps', 30)); W, H = [int(x) for x in arg('--size', '3840x2160').split('x')]
still = arg('--still'); query = arg('--query', '')
url = 'file:///' + html.replace('\\', '/') + ('?' + query if query else '')
with sync_playwright() as p:
    try: b = p.chromium.launch()
    except Exception: b = p.chromium.launch(channel='chrome')    # no bundled Chromium for this Playwright: use Chrome
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    pg.goto(url); pg.wait_for_load_state('networkidle'); pg.evaluate('document.fonts.ready')
    dur = float(pg.evaluate('window.DURATION'))
    if still is not None:
        pg.evaluate('s => window.seek(s)', float(still))
        pg.screenshot(path=out, omit_background=not query)
        print('wrote', out); b.close(); sys.exit(0)
    t0 = float(arg('--t0', 0)); t1 = float(arg('--t1', dur))
    n = int(round((t1 - t0) * fps))
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'png', '-i', '-',
                           '-c:v', 'prores_ks', '-profile:v', '4', '-pix_fmt', 'yuva444p10le', '-vendor', 'apl0', out],
                          stdin=subprocess.PIPE)
    for i in range(n):
        pg.evaluate('s => window.seek(s)', t0 + i / fps)
        ff.stdin.write(pg.screenshot(omit_background=True, type='png'))
        if i % 60 == 0: print('frame %d/%d' % (i, n), flush=True)
    ff.stdin.close(); ff.wait(); b.close()
    print('wrote %s  %d frames  %.3fs' % (out, n, n / fps))

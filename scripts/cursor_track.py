"""Timeline of what moves in a screen recording: cursor travel, typing/small UI changes, page changes, idle.

    python cursor_track.py <recording.mp4> [t0 t1] [--fps 30] [--raw out.json]

The cursor is the hero of a Product Spotlight, so the edit needs the exact moment the cursor LEAVES for each target
and the moment it ARRIVES. This diffs consecutive frames (960 px wide, gray) and classifies every frame:

  idle    nothing changes                       -> cut or speed up
  move    a small blob travels (the cursor)     -> printed with from -> to in Footage Comp px (3840 wide)
  local   a small area changes in place         -> typing, caret, hover state, spinner
  page    a large area changes                  -> page change, dialog, drawer, dropdown

Coordinates are Footage Comp px (recording scaled to 3840 wide). Times are recording seconds. Positions of a
moving cursor are the centre of the changed area, so they are good to about +-40 px: confirm clicks on a dense
sheet (sheet.py, 0.1 s steps) before anchoring VO to them.
"""
import json, subprocess, sys
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith('--')]
src = args[0]
t0 = float(args[1]) if len(args) > 1 else 0.0
t1 = float(args[2]) if len(args) > 2 else None
fps = float(sys.argv[sys.argv.index('--fps') + 1]) if '--fps' in sys.argv else 30.0
raw = sys.argv[sys.argv.index('--raw') + 1] if '--raw' in sys.argv else None
sys.stdout.reconfigure(encoding='utf-8')

pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                     '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(',')
SW, SH = int(pr[0]), int(pr[1])
W = 960; H = int(round(SH * W / SW / 2)) * 2
K = 3840.0 / W
cmd = ['ffmpeg', '-v', 'error', '-ss', str(t0)] + (['-t', str(t1 - t0)] if t1 else []) + \
      ['-i', src, '-vf', 'fps=%g,scale=%d:%d,format=gray' % (fps, W, H), '-f', 'rawvideo', '-']
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
prev, rows, i = None, [], 0
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    f = np.frombuffer(b, np.uint8).reshape(H, W).astype(np.int16)
    if prev is not None:
        d = np.abs(f - prev) > 18
        n = int(d.sum())
        if n:
            ys, xs = np.nonzero(d)
            x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
            rows.append((t0 + i / fps, n, x0, y0, x1, y1, float(xs.mean()), float(ys.mean())))
        else:
            rows.append((t0 + i / fps, 0, 0, 0, 0, 0, 0.0, 0.0))
    prev = f; i += 1


def kind(r):
    t, n, x0, y0, x1, y1, cx, cy = r
    if n < 6: return 'idle'
    bw, bh = x1 - x0, y1 - y0
    if n > 0.02 * W * H or (bw > 0.45 * W and bh > 0.3 * H and n > 2500): return 'page'
    if n > 4000: return 'page'
    return 'small'


runs = []
for r in rows:
    k = kind(r)
    if runs and runs[-1][0] == k and r[0] - runs[-1][2] < 2.5 / fps: runs[-1][2] = r[0]; runs[-1][3].append(r)
    else: runs.append([k, r[0], r[0], [r]])
# merge idle gaps shorter than 0.12 s into the neighbouring activity
merged = []
for k, a, b, rs in runs:
    if merged and k == 'idle' and b - a < 0.12 and merged[-1][0] != 'idle':
        merged[-1][2] = b; continue
    if merged and merged[-1][0] == k and a - merged[-1][2] < 0.2:
        merged[-1][2] = b; merged[-1][3] += rs; continue
    merged.append([k, a, b, rs])

print('%s  %dx%d  F %.2f-%.2f  (px = Footage Comp px, 3840 wide)' % (src, SW, SH, t0, t0 + i / fps))
for k, a, b, rs in merged:
    dur = b - a + 1 / fps
    if k == 'idle':
        if dur >= 0.3: print('%7.2f-%7.2f  idle   %.2fs' % (a, b, dur))
        continue
    act = [r for r in rs if r[1] >= 6]
    if not act: continue
    if k == 'page':
        x0 = min(r[2] for r in act); y0 = min(r[3] for r in act); x1 = max(r[4] for r in act); y1 = max(r[5] for r in act)
        print('%7.2f-%7.2f  PAGE   %.2fs  box [%d, %d, %d, %d]  peak %d%%' % (a, b, dur, x0 * K, y0 * K, x1 * K, y1 * K,
              100 * max(r[1] for r in act) / (W * H)))
        continue
    sx, sy = act[0][6] * K, act[0][7] * K; ex, ey = act[-1][6] * K, act[-1][7] * K
    dist = ((ex - sx) ** 2 + (ey - sy) ** 2) ** 0.5
    x0 = min(r[2] for r in act) * K; y0 = min(r[3] for r in act) * K; x1 = max(r[4] for r in act) * K; y1 = max(r[5] for r in act) * K
    if dist > 120 or (x1 - x0) > 260 or (y1 - y0) > 260:
        print('%7.2f-%7.2f  move   %.2fs  (%d, %d) -> (%d, %d)  %d px' % (a, b, dur, sx, sy, ex, ey, dist))
    else:
        print('%7.2f-%7.2f  local  %.2fs  at (%d, %d)  box %dx%d' % (a, b, dur, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0))
if raw:
    json.dump([[round(r[0], 3), r[1], round(r[2] * K), round(r[3] * K), round(r[4] * K), round(r[5] * K)] for r in rows], open(raw, 'w'))

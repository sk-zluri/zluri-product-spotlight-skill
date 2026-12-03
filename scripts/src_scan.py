"""Map a screen recording before planning the edit: loading/blank stretches (to skip with hold_under + crossfade),
big single-frame changes (page loads, dialogs, dropdowns) with the footage-px box where the change happened.

    python src_scan.py <recording.mp4> [--fps-out file.json]

Times are recording seconds (F). Boxes are Footage Comp px (recording scaled to 3840 wide).
Pair this with contact sheets (sheet.py) of the recording to read cursor positions and clicks.
"""
import json, subprocess, sys
import numpy as np
src = sys.argv[1]
info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                           'stream=width,height,r_frame_rate', '-of', 'json', src]))['streams'][0]
w0, h0 = info['width'], info['height']; a, b = info['r_frame_rate'].split('/'); fps = float(a) / float(b)
W = 384; H = int(round(h0 * W / w0 / 2) * 2); sx = 3840.0 / W
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
n = len(fr)
c = fr[:, int(H * 0.08):int(H * 0.95), int(W * 0.1):]           # content area (right of the app sidebar)
std = c.std((1, 2))
d = np.r_[0, np.abs(np.diff(fr, axis=0)).mean((1, 2))]
print('recording %dx%d @ %.2f fps, %d frames (%.2fs)' % (w0, h0, fps, n, n / fps))
low = std < 18
i = 0
print('\nLOW-DETAIL stretches (loading/blank pages - or just sparse pages: confirm on a contact sheet):')
while i < n:
    if low[i]:
        j = i
        while j + 1 < n and low[j + 1]: j += 1
        if j - i >= 2: print('  F %.3f-%.3f (%d frames)' % (i / fps, (j + 1) / fps, j - i + 1))
        i = j + 1
    else: i += 1
print('\nBIG CHANGES (F, mean diff, changed box in footage px):')
for k in np.where(d > 4)[0]:
    m = np.abs(fr[k] - fr[k - 1]) > 25
    ys, xs = np.where(m)
    box = [int(xs.min() * sx), int(ys.min() * sx), int((xs.max() + 1) * sx), int((ys.max() + 1) * sx)] if len(xs) else None
    print('  F %.3f  diff %.1f  box %s' % (k / fps, d[k], box))
print('\nACTIVITY per second (mean frame diff x100, capped 99; ~0 = idle cursor/screen -> candidate to speed up or trim):')
per = [d[int(s * fps):int((s + 1) * fps)].mean() * 100 for s in range(int(n / fps))]
for s0 in range(0, len(per), 20):
    print('  %4ds ' % s0 + ' '.join('%2d' % min(99, round(v)) for v in per[s0:s0 + 20]))

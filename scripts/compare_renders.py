"""Compare two renders frame by frame (e.g. a rebuild vs an approved version) and list where they differ.

    python compare_renders.py <a.mp4> <b.mp4> [--thresh 6]

Prints the per-second mean difference (0-255 grey, 480x270) and the stretches where it exceeds --thresh.
Small values (<3) are encoder noise; a one-frame timing shift on moving footage typically shows 5-15.
"""
import argparse, subprocess
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('--thresh', type=float, default=6)
a = ap.parse_args()
W, H = 480, 270


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)


A, B = load(a.a), load(a.b)
n = min(len(A), len(B))
print('frames %d vs %d' % (len(A), len(B)))
d = np.abs(A[:n] - B[:n]).mean((1, 2))
for s in range(0, n, 30 * 20):
    print('  %4ds ' % (s // 30) + ' '.join('%2d' % min(99, round(d[i:i + 30].mean())) for i in range(s, min(n, s + 600), 30)))
bad = d > a.thresh
i = 0
print('stretches > %.1f:' % a.thresh)
while i < n:
    if bad[i]:
        j = i
        while j + 1 < n and bad[j + 1]: j += 1
        print('  %.2f-%.2fs (%d f) max %.1f' % (i / 30, (j + 1) / 30, j - i + 1, d[i:j + 1].max()))
        i = j + 1
    else: i += 1

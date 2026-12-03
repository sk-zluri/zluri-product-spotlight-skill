"""Scan a render (30 fps) for frames where the screen region suddenly changes (blank/flash frames).
Usage: python glitch_scan.py <video> [t0 t1]"""
import subprocess, sys, numpy as np
src = sys.argv[1]
W, H = 480, 270
cmd = ['ffmpeg', '-v', 'error', '-i', src, '-vf', 'scale=%d:%d' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'gray', '-']
raw = subprocess.run(cmd, capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
win = fr[:, 40:262, 25:455]
mean = win.mean((1, 2)); std = win.std((1, 2))
d_prev = np.abs(np.diff(win, axis=0)).mean((1, 2))
print('frames', len(fr))
# isolated spikes: frame i differs a lot from i-1 and i+1 but i-1 ~ i+1
for i in range(1, len(fr) - 2):
    a = d_prev[i - 1]          # i-1 -> i
    b = d_prev[i]              # i -> i+1
    for k in (1, 2):           # 1- or 2-frame blips
        if i + k >= len(fr): continue
        ac = np.abs(win[i - 1] - win[i + k]).mean()
        if a > 6 and ac < a * 0.35:
            print('blip  t=%.3f (frame %d, len %d) jump %.1f  across %.1f  mean %.1f std %.1f' % (i / 30, i, k, a, ac, mean[i], std[i]))
            break

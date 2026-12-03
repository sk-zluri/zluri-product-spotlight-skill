"""Analyse a background track once: beat grid, final hit, and splice costs for every phrase-aligned jump.

    python music_analyze.py <track.mp3> <out.json>

The brand track (mornings-swoop...) is already analysed in reference/music_track.json; only run this for a new track.
Output keys: file, dur, first (first beat s), beat (s), bar (s), hit (final hit s), splices: [[cut_bar, jump_bars, cost]].
Cut points are 4-bar phrase boundaries; jumps are multiples of 4 bars (negative = repeat a section to lengthen).
"""
import json, sys
import librosa, numpy as np

src, out = sys.argv[1], sys.argv[2]
sr = 22050
y, _ = librosa.load(src, sr=sr, mono=True)
dur = len(y) / sr
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
_, beats = librosa.beat.beat_track(onset_envelope=env, sr=sr, hop_length=256, units='time', tightness=400)
bi = (beats[-1] - beats[0]) / (len(beats) - 1)
k = np.round((beats - beats[0]) / bi)
t0, beat = np.linalg.lstsq(np.vstack([np.ones_like(k), k]).T, beats, rcond=None)[0]
first = t0 - np.floor(t0 / beat) * beat
bar = 4 * beat
# final hit: strongest onset in the last 20 s
times = librosa.times_like(env, sr=sr, hop_length=256)
m = times > dur - 20
hit = float(times[m][np.argmax(env[m])])

nb = int((dur - first) // bar)


def feats(a, b):
    seg = y[int(a * sr):int(b * sr)]
    c = librosa.feature.chroma_cqt(y=seg, sr=sr).mean(1)
    mf = librosa.feature.mfcc(y=seg, sr=sr, n_mfcc=20).mean(1)
    return np.concatenate([c / (np.linalg.norm(c) + 1e-9), mf / (np.linalg.norm(mf) + 1e-9)])


F = [feats(first + i * bar, first + (i + 1) * bar) for i in range(nb)]
spl = []
for i in range(4, nb, 4):
    for n in range(-48, 49, 4):
        j = i + n
        if n == 0 or j < 1 or j >= nb - 1:
            continue
        c = np.linalg.norm(F[i - 1] - F[j - 1]) + np.linalg.norm(F[i] - F[j])
        spl.append([i, n, round(float(c), 4)])
res = dict(file=src, dur=dur, first=float(first), beat=float(beat), bar=float(bar), bpm=60 / float(beat), hit=hit, splices=spl)
json.dump(res, open(out, 'w'), indent=0)
print('BPM %.2f bar %.4f first %.4f hit %.3f dur %.2f, %d splices' % (60 / beat, bar, first, hit, dur, len(spl)))
print('Check the final hit by ear/eye; set "hit" by hand if the detector picked the wrong peak.')

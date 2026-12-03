"""Edit-planning library for Zluri Product Spotlight videos. A per-video plan.py imports this, describes the edit
in terms of the RECORDING's timeline (footage seconds = F, footage pixels), and calls solve(); the result is
plan.json, which scripts/build.jsx turns into the AE project.

Footage coordinates: Footage Comp pixels (recording scaled to 3840 wide, top-aligned, 3840x2040 visible; the bottom
of a 2096-tall capture is trimmed). Comp times snap to 30 fps frames.

Typical plan.py:

    from zps_plan import *
    def build(P):                       # P: Plan with P.k (footage speed scale) and P.t_out set
        P.vo_at(1, 4.0)                 # line 1 over the title card, ~4s in (breathing room)
        ...
        P.freeze('Dashboard freeze', 0.05, until=...)
        tin, tout, sp = P.play('S1 cursor to sidebar', 0.05, 2.7, 2.5)
        P.move(P.at(tin, sp, 0.05, 1.9), Z(300, 900, 150))        # camera starts when the cursor heads there
        ...
        P.outro(...)                    # last footage shot, see Plan.outro
    solve(build, project_dir)           # picks the music edit + speed scale k, writes <project>/_claude/plan.json
"""
import json, os, sys

FPS = 30.0
fr = lambda t: round(t * FPS) / FPS
HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)

# ---------- template geometry (Product-Spotlight-Template.aep; do not change unless the template changes) ----------
BGW = (1920.0, 1338.5)          # BG-Window resting position
Z0 = (-3.9355, 77.7)            # Zoom-Null rest position
FC_POS = (45.9999, -153.7599)   # footage layer position (parented to Zoom-Null)
NULL_ANCHOR = (50.0, 50.0)
FC_SCALE = 0.929
FC_CENTER = (1920.0, 1020.0)
WIN_C = (1915.1, 1213.25)       # visible window centre in the main comp
WIN_HALF = (1779.5, 946.75)     # visible window half size
FC_W, FC_H = 3840.0, 2040.0

XF_SCENE = 20                   # frames: crossfade for page/scene changes (33/33 ease)
XF_SHORT = 15
LIFT_PX = 56.0                  # footage lift for clicks on the recording's bottom edge
MOVE = 1.0                      # every camera move is 30 frames


def q_of(p):
    """Footage px -> main-comp offset used by Zoom-Null children."""
    return (FC_POS[0] + FC_SCALE * (p[0] - FC_CENTER[0]), FC_POS[1] + FC_SCALE * (p[1] - FC_CENTER[1]))


def zoom_pos(px, py, s):
    """Zoom-Null position that centres footage px (px, py) at scale s (1.5 = 150%), clamped so the window stays full."""
    hx = WIN_HALF[0] / (FC_SCALE * s); hy = WIN_HALF[1] / (FC_SCALE * s)
    px = min(max(px, hx), FC_W - hx); py = min(max(py, hy), FC_H - hy)
    q = q_of((px, py)); r = (q[0] - NULL_ANCHOR[0], q[1] - NULL_ANCHOR[1])
    return [round(WIN_C[0] - BGW[0] - s * r[0], 4), round(WIN_C[1] - BGW[1] - s * r[1], 4)]


def px_of(pos, s):
    """Inverse of zoom_pos: which footage px sits at the window centre for a Zoom-Null position/scale (s in %)."""
    s = s / 100.0
    q = ((WIN_C[0] - BGW[0] - pos[0]) / s + NULL_ANCHOR[0], (WIN_C[1] - BGW[1] - pos[1]) / s + NULL_ANCHOR[1])
    return ((q[0] - FC_POS[0]) / FC_SCALE + FC_CENTER[0], (q[1] - FC_POS[1]) / FC_SCALE + FC_CENTER[1])


REST = {'pos': list(Z0), 'scale': 100}


def Z(px, py, s):
    """Camera state framing footage px (px, py) at s% (use 125 for a wide area, 150 for a field/button)."""
    return {'pos': zoom_pos(px, py, s / 100.0), 'scale': s}


# ---------- VO analysis (scripts/vo_analyze.py output) ----------
class VO:
    def __init__(self, project):
        d = os.path.join(project, '_claude')
        self.tim = json.load(open(os.path.join(d, 'vo_timing.json')))
        self.words = json.load(open(os.path.join(d, 'vo_words.json'), encoding='utf-8'))
        self.project, self._pcm = project, {}

    def quietest(self, n, t0, t1, fallback):
        """The quietest moment (s) of line n's audio between t0 and t1: where a phrase cut is inaudible. Whisper word
        times are only good to ~0.1 s, so a cut placed from them alone can clip a consonant or a breath."""
        try:
            import wave, numpy as np
            if n not in self._pcm:
                w = wave.open(os.path.join(self.project, 'VOs', '_wav', 'Amanda-Warm-VO-Line-%d.wav' % n))
                self._pcm[n] = (np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float), w.getframerate())
            x, sr = self._pcm[n]
            win, best, bt = int(0.03 * sr), None, fallback
            t = max(t0, 0.0)
            while t <= t1:
                i = int(t * sr); seg = x[max(0, i - win // 2): i + win // 2]
                if len(seg):
                    e = float((seg ** 2).mean())
                    if best is None or e < best: best, bt = e, t
                t += 0.005
            return round(bt, 3)
        except Exception:
            return fallback

    def speech(self, n):
        """(speech start, speech end, file duration) of line n, ignoring a trailing breath gap."""
        d = self.tim[str(n)]
        end = d['end']
        for a, b in d.get('gaps', []):
            if b >= d['dur'] - 0.2:
                end = min(end, a)
        return d['start'], end, d['dur']

    def word(self, n, w, i=0):
        """Start time (s, within the file) of the i-th word in line n starting with w (case-insensitive)."""
        hits = [x for x in self.words[str(n)]['words'] if x[0].strip().lower().strip('"\'').startswith(w.lower())]
        if len(hits) <= i:
            raise KeyError('word %r not found in VO line %d: %s' % (w, n, self.words[str(n)]['text']))
        return hits[i][1]

    def span(self, n, w0=None, w1=None, i0=0, i1=0):
        """A phrase of line n: from its word w0 (default: the first word) up to, not including, word w1 (default: the
        end of the line). Returns (a, b, cut_in, cut_out) in file seconds: a/b = speech start/end of the phrase,
        cut_in/cut_out = where to trim the layer (inside the silence around the phrase, so no word is clipped)."""
        ws = [x for x in self.words[str(n)]['words'] if x[0].strip()]
        key = lambda x: x[0].strip().lower().strip('"\'')

        def find(w, i):
            hits = [j for j, x in enumerate(ws) if key(x).startswith(w.lower())]
            if len(hits) <= i:
                raise KeyError('word %r not found in VO line %d: %s' % (w, n, self.words[str(n)]['text']))
            return hits[i]
        j0 = find(w0, i0) if w0 else 0
        j1 = find(w1, i1) if w1 else len(ws)
        assert j1 > j0, ('empty phrase', n, w0, w1)
        s, e, d = self.speech(n)
        a = ws[j0][1] if j0 else s
        b = ws[j1 - 1][2] if j1 < len(ws) else e
        prev_end = ws[j0 - 1][2] if j0 else 0.0
        next_start = ws[j1][1] if j1 < len(ws) else d
        cut_in = max(prev_end + (a - prev_end) * 0.5, a - 0.15) if j0 else 0.0
        cut_out = min(b + (next_start - b) * 0.6, b + 0.3) if j1 < len(ws) else d
        # snap both cuts to the quietest point of the real audio in the gap between the words
        if j0: cut_in = self.quietest(n, prev_end - 0.08, a + 0.04, cut_in)
        if j1 < len(ws): cut_out = self.quietest(n, b - 0.04, next_start + 0.08, cut_out)
        return a, b, cut_in, cut_out


# ---------- music ----------
class Music:
    def __init__(self, path=None):
        self.d = json.load(open(path or os.path.join(SKILL, 'reference', 'music_track.json')))
        self.bar = self.d['bar']; self.first = self.d['first']; self.hit = self.d['hit']; self.end = self.d['end']

    def t_out(self, jump_bars):
        return fr(self.hit - jump_bars * self.bar - 4.8)

    def choose(self, target_t_out, min_cut=25.0):
        """Pick (jump, cut) so the end-card transition (4.8s before the final hit) lands closest to target_t_out.
        The splice sits on a 4-bar phrase boundary after min_cut seconds (under narration, music ducked)."""
        best = None
        for jb in range(-48, 49, 4):
            to = self.t_out(jb)
            if jb == 0:
                cands = [(0.0, None)]
            else:
                cands = [(c, i) for i, n, c in self.d['splices'] if n == jb and min_cut <= self.first + i * self.bar <= to - 8]
            for cost, i in cands:
                score = abs(to - target_t_out) + 6.0 * cost
                if best is None or score < best[0]:
                    best = (score, jb, i, to, cost)
        _, jb, i, to, cost = best
        jump = jb * self.bar
        cut = fr(self.first + i * self.bar) if i is not None else 0.0
        return dict(jump=jump, jump_bars=jb, cut=cut, head_bar=i or 0, tail_bar=(i or 0) + jb, hit=self.hit - jump,
                    end=self.end - jump, bar=self.bar, t_out=to, splice_cost=cost)


# ---------- the plan ----------
class Plan:
    def __init__(self, vo, k=1.0, t_out=999.0):
        self.V = vo; self.k = k; self.t_out = t_out
        self.T = 6.1                     # the window rises at 6.1s; footage starts there
        self.shots, self.vo, self.zooms, self.hls, self.marks, self.lift_k, self.qcards = [], {}, [], [], [], [], []
        self.segs, self.overlays, self.patches = [], [], []
        self.cam = REST; self.cam_free = 0.0
        self.outro_in = None
        self.warn = []

    # -- footage --
    def play(self, name, f0, f1, speed, xin=0, scale=True):
        """Play recording F f0..f1 at `speed`x (divided by k unless scale=False). xin = crossfade-in frames."""
        sp = speed / self.k if scale else speed
        tin = fr(self.T); tout = fr(tin + (f1 - f0) / sp)
        self.shots.append(dict(name=name, type='play', tin=tin, tout=tout, f0=f0, f1=f1, speed=sp, xin=xin))
        self.T = tout
        return tin, tout, sp

    def freeze(self, name, f, until, xin=0):
        """Hold recording frame F f until comp time `until`."""
        tin, tout = fr(self.T), fr(until)
        self.shots.append(dict(name=name, type='freeze', tin=tin, tout=tout, f0=f, f1=f, speed=0, xin=xin))
        self.T = tout
        return tin, tout

    def hold_under(self, name, f, n):
        """Freeze F f (the last frame before a page load) under the NEXT shot's n-frame crossfade. Use it to skip
        loading/blank screens: next shot must start at the loaded page with xin=n."""
        tin = fr(self.T)
        self.shots.append(dict(name=name, type='freeze', tin=tin, tout=fr(tin + n / FPS), f0=f, f1=f, speed=0, xin=0, under=True))

    @staticmethod
    def at(tin, sp, f0, F):
        """Comp time at which recording time F plays inside a shot that started at tin from f0 at speed sp."""
        return tin + (F - f0) / sp

    # -- camera --
    def move(self, t0, state, dur=MOVE):
        """30f brand-eased camera move starting at t0 from the current state to `state` (Z(...) or REST)."""
        t0 = fr(t0)
        if t0 < self.cam_free - 1e-6:
            self.warn.append('camera move at %.3f overlaps the previous move (ends %.3f)' % (t0, self.cam_free))
        self.zooms.append((t0, self.cam)); self.zooms.append((fr(t0 + dur), state))
        self.cam = state; self.cam_free = fr(t0 + dur)

    def cut(self, t, state, ease=0.8, lead=0.15):
        """The page changes at comp time t (a click: the recording itself cuts there). The FOOTAGE cuts, the CAMERA
        does not jump: it stays where it was on the click and eases out to `state` over `ease` seconds on the new
        page (the user's v1 hand edit, Dec 2026: 0.7-1.0 s, brand ease). So the new page is revealed by a pull-out,
        then the camera moves in again with the cursor. Keep the next move at least `ease` after t.
        Alternative the user also used: pull out BEFORE the click, while the cursor travels down to the footer
        button - P.move(t_departure, REST) landing on the click - and then call nothing here (wide -> wide cut).
        ease=0 gives the old hard camera cut (jump on the same frame); avoid it."""
        t = fr(t)
        if ease:
            # the pull-out starts `lead` s BEFORE the page changes (user v1: 3-6 frames), so the camera is already
            # moving on the cut frame and the motion carries the eye across it; it never starts from a standstill
            # on the cut. The move onto the button must have landed by then (settle on the button >= 0.3 s).
            return self.move(max(t - lead, self.cam_free), state, dur=ease)
        if t < self.cam_free - 1e-6:
            self.warn.append('camera cut at %.3f lands inside the previous move (ends %.3f)' % (t, self.cam_free))
        self.zooms.append((fr(t - 1 / FPS), self.cam, True)); self.zooms.append((t, state))
        self.cam = state; self.cam_free = t

    def lift(self, f_up, f_down):
        """Raise the recording LIFT_PX between recording times f_up..f_down (brand-eased 30f-ish ramps happen
        between consecutive keys: give each as (start, end) pairs: lift((a0,a1),(b0,b1)))."""
        (a0, a1), (b0, b1) = f_up, f_down
        self.lift_k += [(a0, 0.0), (a1, LIFT_PX), (b0, LIFT_PX), (b1, 0.0)]

    # -- graphics --
    def highlight(self, name, t, box, pad=0, radius=None, stroke=None, draw=None):
        """Gradient sweep box around footage px box [x0,y0,x1,y1], kept inside the window.
        The user's v1 hand edit (Dec 2026): the box sits EXACTLY on the element's own border - measure the element's
        edges on a full-resolution frame and leave pad=0; a padded box looks like it floats around the element.
        radius: the element's own corner radius in footage px (a pill chip ~23, a card ~15; default = template 14).
        stroke: stroke width; the template's 12 for cards/rows, 8 for small elements such as chips and buttons
                (default: 8 when the box is under 140 px high, else 12).
        draw:   seconds the stroke takes to draw on; default 2.0 for small elements, else the template's 2.67."""
        x0, y0, x1, y1 = box
        x0 = max(x0 - pad, 24); y0 = max(y0 - pad, 24); x1 = min(x1 + pad, FC_W - 24); y1 = min(y1 + pad, FC_H - 24)
        small = (y1 - y0) < 140 and (x1 - x0) < 900
        self.hls.append(dict(name=name, t=fr(t), box=[x0, y0, x1, y1], radius=radius,
                             stroke=stroke if stroke is not None else (8 if small else 12),
                             draw=draw if draw is not None else (2.0 if small else None)))

    def qcard(self, text, t_in, t_out):
        """Question card: window dims (65% black) + blurs over 30f from t_in, white Satoshi 160 text reveals word by word
        0.3s later, all fade out over 20f ending at t_out. Use '\\r' for the line break (2 balanced lines)."""
        self.qcards.append(dict(text=text, t_in=fr(t_in), t_out=fr(t_out)))

    def patch(self, name, f_src, box, t_in, t_out, xin=0):
        """Paint-out: cover footage px box [x0,y0,x1,y1] from comp time t_in to t_out with the same area of recording
        frame F f_src (a frame where that area is clean). Use it to hide a stray tooltip, a browser autofill popup or
        a notification that would distract. The cursor must not cross the box while the patch is on."""
        self.patches.append(dict(name=name, f=f_src, box=list(box), tin=fr(t_in), tout=fr(t_out), xin=xin))

    def overlay(self, name, file, t, matte=True):
        """A custom scene placed at comp time t above the question-card dim/blur. `file` is a scene .jsx that builds
        the scene as NATIVE AE layers (see reference/example-account-review/opening_scene.jsx): the user must be able
        to edit it in AE. (A clip with alpha also works, but is baked - avoid.) matte=True keeps it inside the
        rounded window."""
        self.overlays.append(dict(name=name, file=file.replace(chr(92), '/'), t=fr(t), matte=matte))

    def marker(self, t, text):
        self.marks.append((fr(t), text))

    # -- VO --
    def vo_at(self, n, t):
        self.vo[n] = fr(t)

    def anchor(self, n, w, t_event, lead=0.2, i=0):
        """Place VO line n so its word w starts `lead` s before comp time t_event (e.g. the click it describes)."""
        self.vo[n] = fr(t_event - lead - self.V.word(n, w, i))

    def say(self, n, t, w0=None, w1=None, i0=0, i1=0):
        """Speak a PHRASE of line n (word w0 up to, not including, word w1; default the whole line) so that its first
        word starts at comp time t. Use it to pace a line to the cursor: say the phrase, let the action finish, then
        say the next phrase ("Name it," ... typing ... "assign an owner," ... the owner is picked ...).
        Returns (t_start, t_end): the comp times the phrase starts and ends."""
        a, b, ci, co = self.V.span(n, w0, w1, i0, i1)
        t = fr(t)
        self.segs.append(dict(line=n, t=fr(t - a), a=round(ci, 3), b=round(co, 3), speech=[round(t, 3), round(t - a + b, 3)]))
        return t, t - a + b

    def say_at(self, n, w, t_event, w0=None, w1=None, lead=0.2, i=0, i0=0, i1=0):
        """Like say(), but placed so that the word w inside the phrase w0..w1 (default: the phrase starts at w) starts
        `lead` s before comp time t_event (the click it names)."""
        if w0 is None: w0, i0 = w, i
        a = self.V.span(n, w0, w1, i0, i1)[0]
        return self.say(n, t_event - lead - (self.V.word(n, w, i) - a), w0, w1, i0, i1)

    def outro(self, tin):
        """Call with the comp time the outro shot starts; solve() fits k so the last line starts >= tin + 1.2s."""
        self.outro_in = tin


def _finalize(P, music, end_pad=0.02):
    V = P.V
    # VO collisions: keep each line's anchor but never start < 0.35s after the previous line's speech end
    # every VO layer is a segment: whole lines (vo_at / anchor) and phrases (say). ivals = (line, layer start,
    # speech start, speech end, trim in, trim out), in speaking order
    segs = [dict(g, whole=False) for g in P.segs]
    for n in sorted(P.vo):
        s, e, d = V.speech(n)
        segs.append(dict(line=n, t=P.vo[n], a=None, b=None, speech=[P.vo[n] + s, P.vo[n] + e], whole=True))
    segs.sort(key=lambda g: g['speech'][0])
    ivals = []
    for g in segs:
        gap = 0.35 if g['whole'] else 0.12
        if ivals and g['speech'][0] < ivals[-1][3] + gap:
            need = ivals[-1][3] + gap - g['speech'][0]
            if g['whole']:
                P.warn.append('L%d pushed %.2fs later to clear L%d' % (g['line'], need, ivals[-1][0]))
                d = fr(need + 1 / FPS); g['t'] = fr(g['t'] + d); g['speech'] = [g['speech'][0] + d, g['speech'][1] + d]
            else:
                P.warn.append('L%d phrase at %.2f starts %.2fs too close to the previous phrase (ends %.2f)'
                              % (g['line'], g['speech'][0], need, ivals[-1][3]))
        ivals.append((g['line'], g['t'], g['speech'][0], g['speech'][1], g['a'], g['b']))
    # shot continuity
    for a, b in zip(P.shots, P.shots[1:]):
        if a.get('under'):
            assert b['xin'] and abs(a['tin'] - b['tin']) < 1e-6, ('hold_under must be followed by a crossfaded shot', a['name'])
        else:
            assert abs(a['tout'] - b['tin']) < 1e-6 or b['xin'] or b.get('under'), ('gap between shots', a['name'], b['name'])
    for s in P.shots:
        assert s['tout'] > s['tin'], ('empty shot', s)
    # music ducking: -10 before VO, -30 under VO, back to -10 in gaps >= 2s, 20f linear ramps
    duck = [(0.0, -10.0)]
    first = ivals[0]
    duck += [(fr(first[2] - 0.1 - 20 / FPS), -10.0), (fr(first[2] - 0.1), -30.0)]
    for a, b in zip(ivals, ivals[1:]):
        e, s = a[3], b[2]
        if s - e >= 2.0:
            duck += [(fr(e + 0.1), -30.0), (fr(e + 0.1 + 20 / FPS), -10.0), (fr(s - 0.1 - 20 / FPS), -10.0), (fr(s - 0.1), -30.0)]
    last = ivals[-1]
    duck += [(fr(last[3] + 0.1), -30.0), (fr(last[3] + 0.1 + 20 / FPS), -10.0)]
    # camera keys
    zk = []
    for z in P.zooms:
        t, s = z[0], z[1]
        zk.append(dict(t=t, pos=s['pos'], scale=s['scale'], hold=len(z) > 2))
    zk.sort(key=lambda z: z['t'])
    dd = []
    for z in zk:
        if dd and abs(dd[-1]['t'] - z['t']) < 1e-6:
            if dd[-1]['pos'] != z['pos'] or dd[-1]['scale'] != z['scale']:
                P.warn.append('camera keys clash at %.3f' % z['t'])
            dd[-1]['hold'] = dd[-1]['hold'] or z['hold']
            continue
        dd.append(z)
    hls = []
    for h in P.hls:
        x0, y0, x1, y1 = h['box']; q0 = q_of((x0, y0))
        hls.append(dict(name=h['name'], t=h['t'], pos=[round(q0[0], 3), round(q0[1], 3)],
                        size=[round((x1 - x0) * FC_SCALE, 3), round((y1 - y0) * FC_SCALE, 3)],
                        round=round(h['radius'] * FC_SCALE, 2) if h.get('radius') else None,
                        stroke=h.get('stroke'), draw=h.get('draw')))
    lift = sorted(P.lift_k)
    end = fr(music['end'] - end_pad)
    return dict(fps=FPS, end=end, t_out=P.t_out, k=P.k, music=music, shots=P.shots, zoom=dd, rest=REST,
                highlights=hls, qcards=P.qcards, overlays=P.overlays, patches=P.patches, lift=[[a, b] for a, b in lift],
                vo=[dict(line=n, t=t, speech=[round(s_, 3), round(e_, 3)], **({'a': a_, 'b': b_} if a_ is not None else {}))
                    for n, t, s_, e_, a_, b_ in ivals],
                duck=duck, markers=[dict(t=fr(t), c=c) for t, c in sorted(P.marks)], warnings=P.warn)


def solve(build, project, last_line=None, last_lead=2.25, k_range=(0.8, 1.25), music=None, k=None, jump_bars=None,
          min_cut=25.0):
    """1) build at k=1 to find where the outro naturally starts, 2) choose the music edit whose end-card transition
    fits, 3) bisect k (footage speed scale) so the closing line starts last_lead s before the end card and >= 1.2s
    into the outro, 4) write <project>/_claude/plan.json and print a summary. The closing VO line (default: the
    highest line number) is placed by solve(); build() must not place it.
    Overrides: k= fixes the speed scale (no bisection); jump_bars= forces the music jump (multiple of 4)."""
    V = VO(project)
    M = Music(music)
    last_line = last_line or max(int(x) for x in V.tim)
    P1 = Plan(V, 1.0); build(P1)
    assert P1.outro_in is not None, 'build() must call P.outro(tin)'
    if jump_bars is not None:
        M.d['splices'] = [s for s in M.d['splices'] if s[1] == jump_bars] or M.d['splices']
        mus = M.choose(M.t_out(jump_bars), min_cut)
    else:
        mus = M.choose(P1.outro_in + 1.2 + last_lead, min_cut)
    T_OUT = mus['t_out']
    if k is None:
        lo, hi = k_range
        for _ in range(40):
            k = (lo + hi) / 2
            P = Plan(V, k, T_OUT); build(P)
            slack = (T_OUT - last_lead) - (P.outro_in + 1.2)
            if slack > 0: lo = k
            else: hi = k
        k = lo
    P = Plan(V, k, T_OUT); build(P)
    if (T_OUT - last_lead) < P.outro_in + 1.2 - 1e-6:
        P.warn.append('closing line starts before the outro has settled (%.2fs short)' % (P.outro_in + 1.2 - T_OUT + last_lead))
    if k <= k_range[0] + 1e-3 or k >= k_range[1] - 1e-3:
        P.warn.append('k hit its limit (%.3f): the footage is too long/short for this music edit; trim or extend shots' % k)
    P.vo_at(last_line, T_OUT - last_lead)
    plan = _finalize(P, mus)
    out = os.path.join(project, '_claude', 'plan.json')
    json.dump(plan, open(out, 'w'), indent=1)
    summary(plan)
    print('wrote', out)
    return plan


def summary(plan):
    sys.stdout.reconfigure(encoding='utf-8')
    m = plan['music']
    print('k %.3f  end card %.3f  END %.3f (%d f)  music: jump %+d bars, cut %.3f (bar %d -> %d), hit %.3f, splice cost %.3f'
          % (plan['k'], plan['t_out'], plan['end'], round(plan['end'] * FPS), m['jump_bars'], m['cut'], m['head_bar'],
             m['tail_bar'], m['hit'], m['splice_cost']))
    for s in plan['shots']:
        print('  %-30s T %6.3f-%6.3f  F %7.2f-%7.2f  %s%s%s' % (s['name'], s['tin'], s['tout'], s['f0'], s['f1'],
              'freeze' if s['type'] == 'freeze' else 'x%.2f' % s['speed'], '  xfade %df' % s['xin'] if s['xin'] else '',
              '  (under)' if s.get('under') else ''))
    for v in plan['vo']:
        print('  VO L%-2d at %6.3f  speech %6.3f-%6.3f%s' % (v['line'], v['t'], v['speech'][0], v['speech'][1],
              '  (phrase, file %.2f-%.2f)' % (v['a'], v['b']) if 'a' in v else ''))
    for z in plan['zoom']:
        print('  cam %6.3f  %3d%%  centre px %s%s' % (z['t'], z['scale'], tuple(round(c) for c in px_of(z['pos'], z['scale'])),
              '  CUT' if z.get('hold') else ''))
    for q in plan.get('patches', []):
        print('  patch %s %.3f-%.3f  F %.2f  box %s' % (q['name'], q['tin'], q['tout'], q['f'], q['box']))
    for o in plan.get('overlays', []):
        print('  overlay %s at %.3f' % (o['name'], o['t']))
    for q in plan['qcards']:
        print('  Q-card %.3f-%.3f %r' % (q['t_in'], q['t_out'], q['text']))
    for h in plan['highlights']:
        print('  HL %s at %.3f' % (h['name'], h['t']))
    for w in plan['warnings']:
        print('  !!', w)

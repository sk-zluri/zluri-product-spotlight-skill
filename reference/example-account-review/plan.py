"""Zluri Product Spotlight - "Account Review in Access Reviews" - edit plan matching the user-approved v1
(v0.5-v0.7 rebuilt from the user's notes on v0.4; then the user's own hand edits of Save-13 folded in, marked "user v1").

What changed against v0.4 (the user's review, Dec 2026):
  1/2  Opening: a designed scene (Assets/Opening/opening.html, Zluri design system, real app logos) built as native AE layers
       (opening_scene.jsx) over the dimmed window. It now starts on "configuring every app one by one".
  3/6  VO lines are spoken in PHRASES paced to the cursor (P.say): "Name it," -> typing -> "assign an owner," -> owner
       picked -> "and this time, select Account as the entity type." Typing runs 4x (was 14x), drawers 1.8-2x (was 2.5x),
       date pickers 4x (was 12x).
  4/5  The cursor leads. A click that changes the page CUTS to the new page (P.cut: the recording itself cuts there),
       and the camera EASES out to wide on the new page (user v1: never a hard camera jump), then moves in together
       with the cursor's next journey. Highlights sit exactly on the element's border (user v1).
  7    Ending rebuilt: created list -> open the certification -> Review -> Insights. The camera follows the cursor to
       the bar, each chip is highlighted on its word, External is clicked on "One external account", and the shot
       pulls out wide for the closing line.

FOOTAGE: Footage/AccountReview_combined.mp4 (3792x2160, 60 fps, 141.2 s) = part1 (F < 98.35) + part2 (F = 98.35 + part2 F).
The recording is 2187 px tall once scaled to 3840 wide, so the bottom 147 px (the footer: Next / Update / Create) are
below the 2040 px Footage Comp: every footer click lifts the footage 147 px (LIFT_PX). The hand cursor on those buttons
is cut by the recording's own bottom edge; nothing more of it exists.

EVENTS (F = recording seconds, px = Footage Comp px; from cursor_track.py, clicks confirmed on dense sheets):
  Form       1.0 empty form | 1.7 click Name | 2.87-11.2 typing | 11.2-14.27 idle | 14.3-15.6 typing
             15.93-16.53 cursor -> Owner (1326,931) | 16.57 dropdown | 18.10 pick Aaron Meeks
             18.23-19.23 cursor -> Description | 19.87 text in | 20.87-21.9 cursor -> Entity Type (page scrolls 21.93)
             22.8 dropdown | 23.9 pick Applications | 24.87 pick Known Accounts | 25.27-27.0 cursor -> Next | 27.03 PAGE
  Scope apps 27.2-28.13 idle | 28.17-29.13 cursor up | 29.4-30.83 cursor -> Add Specific Applications (1224,1029)
             30.87 search field | 30.9-34.67 typing | 35.27 list | 36.37 pick Salesforce | 36.4-37.63 cursor -> Preview
             37.67 click (spinner to 39.0) | 39.05 preview loaded | 39.07-40.77 cursor -> Next | 40.80 PAGE
  Accounts   40.97-42.83 idle | 42.87-43.73 cursor -> Add Filter (1065,1484) | 43.77 popover | 47.07 Has Privileged Role
             ~48.9 True | 49.8 Apply Filter | 51.8 Refresh Preview (spinner to 53.2) | 53.4 preview: 3 accounts
             54.5-56.2 preview scrolls sideways | 56.43-57.33 cursor -> Next | 57.37 PAGE
  Defaults   58.27-59.7 cursor -> Set Up (reviewers) | 59.73 drawer | 62.17 App IT Owner | 65.1 reviewer picked
             65.13-66.8 cursor -> Update | 66.83 drawer closes | 67.9-68.43 cursor -> Set Up (remediation) | 68.47 drawer
             70.5 / 71.67 playbooks | 71.7-72.93 cursor -> Update | 72.97 closes | 74.03-75.4 cursor -> Next | 75.43 click
             (spinner) 76.17 Configure Overrides | 78.93 checkbox | 79.43-80.63 cursor -> Validate | 80.93 PAGE
  Setup      80.97-81.9 idle | 83.37-92.3 date pickers | 92.73-93.7 page scrolls | 93.83-94.67 cursor -> Create | 95.6 click
  Created    97.3-98.33 list + toast "Certification Creation Started" (new row on top)
  Part 2     100.17-100.77 idle | 100.8-102.1 cursor -> the certification | 102.13 click (skeleton to ~106)
             106.5-108.83 cursor -> Review (3408,1698) | 108.87 click (loading to 111.5)
             111.57-113.0 cursor -> External Accounts chip | ~113.0 click | 113.4 table reloads | 113.8 chip checked
             113.1-114.8 a tooltip clipped by the app's left edge ("...uri recommends you approve access") -> painted out
Insights chips: External [720,495,1360,650] Privileged [1390,495,2040,650] Orphaned [2065,495,2690,650]
                Inactive [2720,495,3380,650]
"""
import os, sys, json
sys.path.insert(0, r'D:\Zluri Files\Skills\zluri-product-spotlight\scripts')
import zps_plan
from zps_plan import *

zps_plan.LIFT_PX = 147.0   # every px the recording has below the 2040 crop
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPENING = os.path.join(PROJECT, 'Assets', 'Opening', 'opening_scene.jsx')   # native AE layers (editable)
O = 98.35                  # part2.mp4 time -> combined recording time


def B(f):
    return O + f


# camera states (125% everywhere: a working area, never a single field)
FORM_A = Z(1850, 1000, 125)       # name / owner / description
FORM_B = Z(1700, 1225, 125)       # entity type + radios (page scrolled)
C3A = Z(1532, 1000, 125)          # scope applications: link, search, list
PREV = Z(2308, 900, 125)          # Preview button + preview panel
FILT = Z(1532, 900, 125)          # Add Filter + filter popover
LOW = Z(2308, 1225, 125)          # footer buttons (with the footage lifted)
DRAWER = Z(2300, 1050, 125)       # Set Defaults rows + drawer forms
DATES = Z(1700, 1000, 125)        # schedule fields + calendars
INS = Z(1790, 900, 125)           # Zluri Insights label + four chips + table

NOTES = []
T_INS = []


def note(name, t):
    NOTES.append((t, name))


def build(P):
    V, at = P.V, P.at

    # ---------------- Intro + problem statement (opening animation) ----------------
    P.marker(0.0, 'Intro - Title card')
    P.vo_at(1, 4.0)
    P.marker(6.1, 'Start screen')
    P.marker(7.0, 'Opening animation (problem statement)')
    P.qcard('', 7.0, 27.1)                                   # dim + blur only: the animation sits on it
    P.overlay('Opening animation', OPENING, 7.0)
    s1 = V.speech(1)
    t2 = fr(P.vo[1] + s1[1] + 1.1)                           # line 2 starts ~1 s after line 1, the window clear again
    a, b = P.say(2, t2, None, 'name')                        # "Head to Access Reviews and create a new certification."
    P.highlight('HL-Create-Button', t2 + 1.2, [3144, 354, 3600, 456], pad=20)
    P.freeze('List still', B(2.0), b - 0.1)

    # ---------------- Step 1: create certification form ----------------
    P.marker(P.T, 'Step 1 - Create certification')
    tin, _, sp = P.play('S1 cursor to name', 1.0, 2.4, 1.0, xin=12)
    P.move(tin + 0.25, FORM_A)
    t_name = at(tin, sp, 1.0, 1.7)
    P.say(2, t_name - 0.1, 'name', 'assign')                 # "Name it," on the click; then the typing plays out
    note('name click', t_name)
    P.play('S1 typing name', 2.4, 11.2, 4.0)
    P.play('S1 typing name 2', 14.27, 15.9, 4.0)             # 11.2-14.27: nothing moves, cut
    tin, _, sp = P.play('S1 owner', 15.9, 18.25, 1.3)
    P.say(2, tin + 0.05, 'assign', 'and', i1=1)                    # "assign an owner," as the cursor leaves for Owner
    note('owner picked', at(tin, sp, 15.9, 18.1))
    P.play('S1 description', 18.25, 20.85, 1.6)
    tin, _, sp = P.play('S1 to entity type', 20.85, 22.8, 1.5)
    P.move(tin, FORM_B)
    tin, _, sp = P.play('S1 entity + known accounts', 22.8, 25.25, 1.2)
    t_known = at(tin, sp, 22.8, 24.87)
    P.say_at(2, 'account', t_known, w0='and', i0=1, lead=0.25)     # "...select Account" lands on Known Accounts
    note('known accounts click', t_known)
    tin, _, sp = P.play('S1 to Next', 25.25, 27.02, 1.3)
    P.move(tin, LOW, dur=0.667)      # user v1: 20f move so it settles on Next well before the click
    P.lift((25.6, 26.6), (27.02, 27.04))
    note('Next click 1', P.T)
    P.cut(P.T, REST, ease=0.7, lead=0.2)   # user v1: camera starts easing out 6f BEFORE the page changes

    # ---------------- Step 2: scope to Salesforce ----------------
    P.marker(P.T, 'Step 2 - Scope to Salesforce')
    t_cut = P.T
    P.play('S2 scope page', 27.05, 27.2, 0.5)
    P.play('S2 cursor comes up', 28.1, 29.4, 1.3)
    P.say(3, t_cut + 0.35, None, 'pick')                     # "We're scoping this to Salesforce."
    tin, _, sp = P.play('S2 to add applications', 29.4, 30.9, 1.2)
    P.move(tin, C3A)                                         # camera travels with the cursor
    P.play('S2 typing search', 30.9, 35.3, 3.0)
    tin, _, sp = P.play('S2 pick salesforce', 35.3, 36.45, 1.0)
    t_sf = at(tin, sp, 35.3, 36.37)
    P.say_at(3, 'app', t_sf, w0='pick', w1='and', lead=0.1)  # "Pick the app," ends on the click
    note('salesforce click', t_sf)
    tin, _, sp = P.play('S2 to preview', 36.45, 37.66, 1.1)
    P.move(tin, PREV)
    t_prev = P.T
    P.hold_under('S2 hold (preview loading)', 37.66, 10)
    a, b = P.say(3, t_prev + 0.15, 'and')                    # "and Zluri pulls in every account associated with it."
    tin, _ = P.freeze('S2 preview loaded', 39.06, b - 0.7, xin=10)
    P.highlight('HL-Preview-Salesforce', tin + 0.4, [2440, 520, 3760, 1010], pad=20)
    tin, _, sp = P.play('S2 to Next', 39.06, 40.78, 1.3)
    P.move(tin, LOW)
    P.lift((39.5, 40.4), (40.78, 40.84))
    note('Next click 2', P.T)
    P.cut(P.T, REST, ease=1.0, lead=0.167)   # user v1

    # ---------------- Step 3: privileged filter ----------------
    P.marker(P.T, 'Step 3 - Filter privileged accounts')
    t_cut = P.T
    P.play('S3 accounts page', 40.85, 41.0, 0.5)
    tin, _, sp = P.play('S3 to add filter', 42.8, 43.78, 1.0)   # 41.0-42.8: cursor parked under the crop, cut
    P.move(max(tin, P.cam_free), FILT)   # user v1: the move in follows straight on from the pull-out
    P.say(4, t_cut + 0.3, None, 'we')                        # "Now filter by account type."
    tin, _, sp = P.play('S3 filter menu', 43.78, 47.1, 1.3)
    t_priv = at(tin, sp, 43.78, 47.07)
    P.say_at(4, 'privileged', t_priv, w0='we', w1='the')     # "We want to flag privileged accounts specifically."
    note('has privileged role click', t_priv)
    P.play('S3 true + apply', 47.1, 49.85, 1.3)
    tin, _, sp = P.play('S3 criteria to refresh', 49.85, 51.45, 1.3)   # 51.47: loading dots start
    # user v1: removed the HL-Criteria highlight (it overlapped the preview highlight that the VO is about)
    P.move(at(tin, sp, 49.85, 50.6), PREV)
    t_ref = P.T
    P.hold_under('S3 hold (preview loading)', 51.43, 10)
    a, b = P.say(4, t_ref + 0.1, 'the', 'three')             # "The preview shows exactly who qualifies."
    tin, _ = P.freeze('S3 preview loaded', 53.45, b + 0.1, xin=10)
    P.highlight('HL-Preview-3-accounts', tin + 0.4, [2450, 540, 3750, 1200], pad=20)
    note('preview 3 accounts', tin)
    P.say(4, b + 0.3, 'three')                               # "3 accounts flagged for review."
    P.play('S3 preview scroll', 54.45, 56.42, 1.5)
    tin, _, sp = P.play('S3 to Next', 56.42, 57.35, 1.0)
    P.move(tin - 0.15, REST)         # user v1: pull out to wide WHILE the cursor goes down to Next; the click and
    P.lift((56.5, 57.2), (57.35, 57.39))   # the page cut then happen on the wide view (no camera change at the cut)
    note('Next click 3', P.T)

    # ---------------- Step 4: reviewers, visibility, remediation ("speed through", but readable) ----------------
    P.marker(P.T, 'Step 4 - Reviewers + remediation')
    P.play('S4 defaults page', 57.42, 58.25, 1.5)
    tin, _, sp = P.play('S4 to set up', 58.25, 59.72, 1.2)
    P.move(tin, DRAWER)
    P.say(5, P.T - 0.5, None, 'configure')                   # "Assign your reviewers," on the Set Up click
    note('set up reviewers click', P.T)
    P.play('S4 reviewer drawer', 59.72, 65.1, 2.0)
    tin, _, sp = P.play('S4 to update', 65.1, 66.82, 1.5)
    P.move(tin, LOW)
    P.lift((65.5, 66.5), (66.9, 67.3))
    tin, _, sp = P.play('S4 update, drawer closes', 66.82, 67.9, 1.2)
    P.move(tin + 0.15, DRAWER)
    a, b = P.say(5, tin + 0.35, 'configure', 'and')          # "configure what they see,"
    P.highlight('HL-Data-Visibility', tin + 0.13, [842, 910, 2828, 1086], draw=2.2)   # user v1: exact fit, starts as the drawer closes
    P.freeze('S4 visibility hold', 67.9, b + 0.1)
    tin, _, sp = P.play('S4 to set up 2', 67.9, 68.46, 1.0)
    P.say(5, tin + 0.1, 'and', 'same')                       # "and set the remediation actions."
    P.play('S4 remediation drawer', 68.46, 71.7, 1.8)
    tin, _, sp = P.play('S4 to update 2', 71.7, 72.96, 1.4)
    P.move(tin, LOW)
    P.lift((71.9, 72.8), (75.45, 75.6))
    P.play('S4 update 2 to Next', 72.96, 75.42, 1.6)
    note('Next click 4', P.T)
    P.cut(P.T, REST, ease=1.0, lead=0)       # user v1: this one starts on the cut frame
    t_cut = P.T
    P.play('S4 overrides page', 76.98, 77.8, 1.0)            # 75.43-76.95 is spinners: cut over them
    P.say(5, t_cut + 0.3, 'same', 'nothing')                 # "Same setup you've seen before,"
    P.play('S4 select app', 77.8, 79.4, 1.5)
    P.play('S4 to validate', 79.4, 80.9, 1.5)
    P.lift((79.6, 80.4), (80.9, 80.97))
    note('Validate click', P.T)

    P.marker(P.T, 'Step 5 - Schedule + create')
    t_cut = P.T
    P.play('S5 complete setup', 80.98, 81.2, 0.5)
    tin, _, sp = P.play('S5 to dates', 81.9, 83.37, 1.5)
    P.move(tin, DATES)
    P.say(5, t_cut + 0.35, 'nothing')                        # "nothing changes here."
    P.play('S5 dates', 83.37, 92.3, 4.0)
    P.play('S5 self review', 92.3, 93.8, 2.0)
    tin, _, sp = P.play('S5 to create', 93.8, 95.6, 1.3)
    P.move(tin - 0.167, LOW)
    P.lift((93.9, 94.6), (95.62, 95.7))
    t_create = P.T
    note('Create click', t_create)
    P.cut(P.T, REST, ease=0.667, lead=0.1)   # user v1

    # ---------------- Step 6: certification created -> Zluri Insights ----------------
    P.marker(P.T, 'Step 6 - Created, Zluri Insights')
    P.play('S6 created list', 97.3, 98.3, 1.0)
    P.say(6, t_create + 0.25, None, 'zluri')                 # "Once the certification is created,"
    P.highlight('HL-New-Cert-Row', t_create + 0.45, [871, 623, 3724, 754])   # user v1: exact fit
    P.freeze('S6 created hold', 98.3, t_create + 2.2)
    P.play('S6 open certification', B(2.3), B(3.76), 1.0, xin=10)
    P.play('S6 detail to review', B(8.1), B(10.5), 1.4)      # the click opens the detail page (skeleton skipped)
    t_ins = P.T
    note('Review click -> Insights', t_ins)
    P.say_at(6, 'insights', t_ins, w0='zluri', w1='you', lead=0.1)   # "Zluri Insights gets to work." on the page
    # user v1: highlight the whole Insights bar (label + all chips), starting on the cut to the page
    P.highlight('HL-Insights-Label', t_ins, [245, 460, 3720, 662])
    P.freeze('S6 insights wide', B(13.117), t_ins + 1.45)    # user v1 picked this frame
    T_INS.append(t_ins)
    tin, _, sp = P.play('S6 to External chip', B(13.21), B(14.6), 1.0)
    P.move(tin, INS)                                         # camera travels with the cursor to the bar
    a, b = P.say(6, tin + 0.15, 'you', 'privileged')         # "You can see flagged accounts broken down,"
    t_w = fr(b + 0.4)
    c0 = V.word(6, 'privileged')
    a2, b2 = P.say(6, t_w, 'privileged', 'one')              # "privileged, external, orphaned, inactive."
    # user v1: boxes sit exactly on each chip's border, with the chip's own corner radius, thinner stroke, 2 s draw
    for nm, w, box in (('Privileged', 'privileged', [1389, 502, 2025, 624]), ('External', 'external', [721, 503, 1354, 626]),
                       ('Orphaned', 'orphaned', [2059, 503, 2693, 626]), ('Inactive', 'inactive', [2728, 504, 3361, 627])):
        P.highlight('HL-Chip-' + nm, t_w + V.word(6, w) - c0 - 0.1, box, radius=23, stroke=8, draw=2.0)   # all four chips stroke 8
    t_click = fr(b2 + 0.75)
    P.freeze('S6 hover External', B(14.6), t_click)
    note('External click', t_click)
    a3, b3 = P.say(6, t_click - 0.2, 'one', 'that')          # "One external account already flagged."
    P.hold_under('S6 click External', B(14.6), 8)
    tin, _ = P.freeze('S6 External checked', B(15.197), b3 + 0.85, xin=8)   # user v1 picked this frame
    P.highlight('HL-Chip-External 2', tin + 0.45, [721, 503, 1354, 626], radius=23, stroke=8, draw=2.0)
    a4, b4 = P.say(6, b3 + 0.38, 'that')                     # "That's your signal to act."
    # the header strip is still a loading skeleton until after the click: cover it with the loaded one
    P.patch('Header loaded', B(15.45), [250, 285, 3790, 396], T_INS[-1], tin + 0.4)
    P.patch('Paint-out clipped tooltip', B(17.15), [0, 840, 790, 1095], tin, P.t_out + 1.2)

    # ---------------- Outro: pull out, stay wide ----------------
    t_o = fr(b3 + 0.85)                                      # pull out on "...signal to act"
    P.marker(t_o, 'Outro')
    P.move(t_o + 0.3, REST)
    P.outro(t_o + 0.3)
    P.freeze('Outro hold', B(15.197), P.t_out + 1.2)


if __name__ == '__main__':
    solve(build, PROJECT)
    print('EVENT TIMES (final)')
    for t, n in NOTES[-16:]:
        print('    @ %7.3f  %s' % (t, n))

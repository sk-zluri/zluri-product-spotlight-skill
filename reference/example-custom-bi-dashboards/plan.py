"""WORKED EXAMPLE - the approved Oct 2026 "Custom Widgets in BI Dashboards" edit (v5, including the user's own
fixes), expressed with zps_plan. Copy this file to <project>/_claude/plan.py for a new video and rewrite build()
from the new recording's events; keep the patterns (they are what the user approved).

Recording: 60 fps, 3840x2096. F = recording seconds. Px = Footage Comp px.
Source events used below (read off contact sheets + src_scan.py):
  F0.05 Overview dashboard (KPI tiles y~200-590) | F2.7 cursor in sidebar | F6.39 click Widgets (page loads)
  F6.62 widgets list loaded | F7.95 cursor leaves for "Create new widget" (top right) | F9.47 click (page loads)
  F10.5 dataset picker | F16.3-18.5 chart type, line chart picked at F17.8 | F18.5-19.69 cursor down to
  "Create new widget" at the very bottom edge (needs the 56px lift) | F20.4 builder loaded | F22.1 cursor heads to
  X-axis | F31.2 "Week" picked | F31.4-40.4 metric COUNT (Task Id) | F40.4-47 scroll to limits (idle 44-47)
  F47-49.6 row limit | F49.6-53.85 "Create chart" at the bottom edge | F53.85 chart renders | F54.45 cursor leaves
  the button | F60.65 cursor heads down to the results table | F63.6-66.2 cursor up to Save | F66.2-68.85 Save
  click, dialog dims the page | F70.6-78.6 typing the name | F78.6-80.6 Save | F80.6-89.45 saving (skipped)
  F89.45 widgets list with the new widget | F95.6 cursor heads to its row | F96.8 click (loads) | F100.15 reopened
"""
import os, sys
sys.path.insert(0, r'D:\Zluri Files\Templates\Zluri Product Spotlight Skill\scripts')
from zps_plan import *

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # <project>/_claude/plan.py


def build(P):
    V, at = P.V, P.at
    P.marker(0.0, 'Intro - Title card')
    P.vo_at(1, 4.0)                                          # breathing room: VO starts ~4s over the title card
    s1 = V.speech(1)
    P.vo_at(2, P.vo[1] + s1[1] + 1.0)

    # What it is: dashboard still + KPI highlight (no zoom: a highlight alone is enough on a still)
    P.marker(7.8, 'What it is')
    P.highlight('HL-KPI-Tiles', P.vo[2] + 2.2, [697, 209, 3763, 570])
    t_teaser = fr(P.vo[2] + 7.2)
    P.freeze('Dashboard freeze', 0.05, t_teaser)
    s2 = V.speech(2)
    P.vo_at(3, P.vo[2] + s2[1] + 0.35)
    t_back = fr(P.vo[3] + 0.1)                              # fade back starts on "Let's build one together"
    teaser_out = t_back + XF_SCENE / FPS
    tin, _, _ = P.play('Teaser - saved chart', 83.9, 86.8, (86.8 - 83.9) / (teaser_out - t_teaser), xin=XF_SCENE, scale=False)
    P.move(tin + XF_SCENE / FPS + 0.1, Z(3070, 850, 150))     # onto the finished chart once it has faded in
    P.move(P.vo[3] - 1.1, REST)

    # Today's example: question card over the dimmed dashboard
    P.T = t_back
    P.marker(t_back, "Today's example")
    s3 = V.speech(3)
    q_in = fr(P.vo[3] + 1.74 - 0.05)                         # on "Say you want to know..."
    q_out = fr(P.vo[3] + s3[1] + 1.15)
    P.qcard('How are access requests\rtrending each week?', q_in, q_out)
    P.freeze('Dashboard freeze 2', 0.05, q_out - 0.2, xin=XF_SCENE)

    # Step 1: Analytics > Widgets > Create new widget (loading pages skipped with hold_under + crossfade)
    P.marker(P.T, 'Step 1 - Analytics > Widgets')
    P.play('S1 cursor to sidebar', 0.05, 2.7, 2.5)
    tin, _, sp = P.play('S1 sidebar to widgets', 2.7, 6.39, 2.2)
    P.anchor(4, 'widgets', at(tin, sp, 2.7, 6.39))           # "open Widgets" lands on the click
    P.hold_under('S1 hold (widgets loading)', 6.39, 8)
    P.play('S1 widgets list', 6.62, 7.95, 1.5, xin=8)
    tin, _, sp = P.play('S1 cursor to create', 7.95, 9.47, 1.0)
    P.move(tin, Z(3600, 100, 150))                           # camera leaves with the cursor
    P.hold_under('S1 hold (add widget loading)', 9.47, 12)

    # Step 2: dataset + chart type, camera follows the cursor down to "Create new widget"
    P.marker(P.T, 'Step 2 - Dataset + chart type')
    STEP2 = Z(1700, 700, 125)
    P.move(P.T, STEP2)
    P.play('S2 dataset', 10.5, 16.3, 1.5, xin=12)
    tin, _, sp = P.play('S2 chart type', 16.3, 18.5, 0.8)
    P.anchor(5, 'line', at(tin, sp, 16.3, 17.8))
    tin, _, sp = P.play('S2 create widget click', 18.5, 19.69, 1.0)
    P.move(tin, Z(3840, 2040, 125))
    P.hold_under('S2 hold (builder loading)', 19.69, 12)

    # Step 3: new page -> ESTABLISH it (zoom out to the whole builder, hold 1s), then go to the X-axis
    P.marker(P.T, 'Step 3 - X-axis + time grain')
    tin, _, sp = P.play('S3 x-axis + time grain', 20.4, 31.4, 2.0, xin=12)
    P.lift((18.5, 19.1), (22.1, 22.1 + sp))                  # bottom-edge click lifted, dropped back as we leave
    P.move(tin + 0.233, REST)
    P.move(tin + 2.233, Z(2290, 1165, 150))
    P.anchor(6, 'week', at(tin, sp, 20.4, 31.2))

    # Step 4: metric (idle cursor moments trimmed), quick scroll to the limits (idle scroll cut inside the motion)
    P.marker(P.T, 'Step 4 - Metric')
    P.move(P.T, Z(2290, 1300, 150))
    P.play('S4 metric', 31.69, 33.13, 2.0)
    tin, _, sp = P.play('S4 metric 2', 33.56, 40.4, 1.77)
    P.anchor(7, 'count', at(tin, sp, 33.56, 39.3))
    tin, tout, _ = P.play('S4 scroll to limits', 40.4, 44.03, 4.0)
    P.move(tout - 0.533, Z(2000, 1360, 150))

    # Step 5: row limit + Create chart at the bottom edge (lifted)
    P.marker(P.T, 'Step 5 - Limits + create')
    P.play('S5 row limit', 47.02, 49.6, 2.0)
    tin, _, sp = P.play('S5 create chart', 49.6, 53.85, 1.5)
    P.vo_at(8, at(tin, sp, 49.6, 52.8) - 1.9)

    # Step 6: chart + hover + table (camera waits for the cursor's departures)
    P.marker(P.T, 'Step 6 - Chart + results')
    tin, tout, sp = P.play('S6 chart + results', 53.85, 63.6, 1.0)
    P.lift((51.6, 52.3), (54.45, 54.45 + sp))
    P.move(at(tin, sp, 53.85, 54.45), Z(3070, 850, 150))
    t_down = at(tin, sp, 53.85, 60.65)
    P.vo_at(9, t_down - 5.94)                                # "...with the raw data right below" as the cursor heads down
    P.move(t_down, Z(3070, 1700, 150))
    P.move(tout - 0.5, REST)
    P.play('S6 cursor to save', 63.6, 66.2, 3.0)

    # Step 7: Save -> camera frames the Save button, then pans with the cursor into the dialog it opens
    P.marker(P.T, 'Step 7 - Name + save')
    tin, _, sp = P.play('S7 save click', 66.2, 68.85, 2.0)
    P.move(at(tin, sp, 66.2, 66.4), Z(2553, 787, 150))
    P.hold_under('S7 hold (dialog dim)', 68.85, 4)
    t_dlg, _, _ = P.play('S7 dialog opens', 68.867, 70.6, 2.0, xin=4)
    P.move(t_dlg + 0.567, Z(2173, 787, 150))
    tin, _, _ = P.play('S7 typing', 70.6, 78.6, 5.0)
    P.vo_at(10, tin + 0.6)
    P.play('S7 save', 78.6, 80.60, 2.5)
    P.hold_under('S7 hold (saving)', 80.60, XF_SCENE)
    P.move(P.T, REST)                                        # zoom out during the crossfade to the list

    # Step 8: widgets list, new row highlighted, cursor opens it
    P.marker(P.T, 'Step 8 - Widgets list')
    P.vo_at(11, P.T + XF_SCENE / FPS + 0.2)
    tin, _, sp = P.play('S8 list + open widget', 89.45, 96.80, 1.0, xin=XF_SCENE)
    P.highlight('HL-New-Widget-Row', P.vo[11] + 0.6, [218, 472, 3745, 552])
    P.move(at(tin, sp, 89.45, 95.6), Z(0, 0, 150))
    P.hold_under('S8 hold (widget loading)', 96.80, XF_SHORT)

    # Outro: reopened widget, camera pulls out after the crossfade and STAYS wide into the end card
    P.marker(P.T, 'Outro')
    tin, _, _ = P.play('Outro reopened widget', 100.15, 101.5, 0.5, xin=XF_SHORT, scale=False)
    P.move(tin + 0.333, REST)
    P.outro(tin)
    P.freeze('Outro hold', 101.5, P.t_out + 1.2)


if __name__ == '__main__':
    # k/jump pinned to reproduce the approved v5 exactly; for a new video just call solve(build, PROJECT).
    solve(build, PROJECT, k=0.9181034482749055, jump_bars=16)

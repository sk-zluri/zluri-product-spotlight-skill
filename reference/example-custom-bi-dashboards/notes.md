# Example: "Custom Widgets in BI Dashboards" (Oct 2026), the approved reference video

- **Project:** `D:\Zluri Files\Oct 2026\Feature Spotlight - Custom BI Dashboards`
- **Approved files:**
  - `AE Files\Product-Spotlight-14thOct-Save-5.aep` (the user's final hand edits are in it).
  - `Renders\Zluri-Product-Spotlight-Custom-BI-Dashboards-14thOct-v5.mp4`: 89.73s, about −19 LUFS.
- `plan.py` in this folder reproduces that edit with the skill's tools. It was checked by rebuilding it from the
  template into a scratch project and comparing it with v5.

## Script (12 VO lines, one per "Voice over" cell)

| # | Part | Time-stamp | VO |
|---|---|---|---|
| 1 | Intro, feature intro | – | In this week's Product Spotlight, we're looking at custom widgets in Zluri's BI Dashboards. |
| 2 | Intro, what it is | 0:00–0:02 | Zluri's dashboards already show you the standard numbers. But sometimes you've got a very specific question. That's where custom widgets come in. Build your own chart in just a few clicks. |
| 3 | Intro, today's example | – | Let's build one together. Say you want to know how access requests have been trending each week. |
| 4 | Step 1 | 0:04–0:10 | Head to Analytics, open Widgets, and create a new one. |
| 5 | Step 2 | 0:10–0:20 | Pick the Access Request dataset. Since we want a trend, go with a line chart. |
| 6 | Step 3 | 0:20–0:32 | Put the request date on the X-axis and group it by week. |
| 7 | Step 4 | 0:32–0:42 | For the metric, simply count the requests. |
| 8 | Step 5 | 0:42–0:53 | Set your limits, and create the chart. |
| 9 | Step 6 | 0:53–1:05 | And there it is. Every week's requests, plotted. Hover on any point for the exact count, with the raw data right below. |
| 10 | Step 7 | 1:06–1:18 | Give it a name and save. |
| 11 | Step 8 | 1:26–1:35 | It shows up in your widgets list, ready to add to any dashboard. |
| 12 | Outro | 1:38–end | Your questions, your charts. Custom widgets in Zluri BI Dashboards. |

Doc comment on the Part column: "the durations are just a starting point. speed up or slow-down if needed."

## How it evolved (what each round taught)

**v1:** the first build. The user's 10 notes and their general guidance:
1. VO started too soon. Give the title card 3–4s.
2. The KPI highlight spilled to the border. Matte it inside the screen.
3. Don't zoom at 9s; the highlight alone is enough.
4. Jump cut at about 15s. Use a smooth fade.
5. Cut back to the dashboard at about 20s. Fade instead, starting on "Let's build one together".
6. Blank frames for 1–2 frames at 30s, 41s and 62s. These were float in/out points; now there is an overlap plus
   a coverage check.
7. The click at 37s was not shown. Follow the cursor and show the action. (Bottom-edge button: camera follow plus
   a 56px lift.)
8. The camera moved down before "raw data right below". Move it when the cursor starts down.
9. "Your questions, your charts" zoomed onto a blank screen.
10. The click on the new widget row was not shown, and the cut looked off.

Their general rule: *the cursor is the hero; zooms and highlights only assist.*

**v2–v4:** fresh reviews (a Claude subagent and Codex) found more problems, all fixed:
- hard cuts into loading pages: skipped with `hold_under` and a crossfade;
- a camera move leading the cursor;
- VO lagging its click: anchored key words 0.2s before the click;
- the camera cropping the cursor: moves now start on the cursor's departure.

**v5:** the user's own edits in AE, which approved the rest:
- The question pill became a dim+blur question card.
- The builder page is shown wide first.
- The Save dialog gets two-step framing.
- The outro stays wide (no push-in).
- Idle time trimmed in steps 4–5.
- The KPI highlight got more padding.
- New lockup logo on the intro and end card.

## Final timeline (v5)

| Comp time | What happens |
|---|---|
| 0–6.1 | Title card. VO1 at 4.0. |
| 6.1 | Window up on the dashboard still. KPI highlight at 13.37. |
| 18.4 | Crossfade to the teaser (finished chart). Zoom 20.1–23.2. Fade back at 24.4 on L3. |
| 25.97–31.03 | Question card. |
| 30.8 | Step 1 (Analytics > Widgets > Create). |
| 35.5 | Step 2. |
| 42.7 | Step 3: wide establish 42.9–44.9, then the X-axis. |
| 47.7 | Step 4. |
| 52.8 | Step 5. |
| 56.6 | Step 6: chart, then the table at 62.8. |
| 66.4 | Step 7: Save, the dialog, typing. |
| 70.6 | Step 8: list, row highlight at 72.0, row click. |
| 77.3 | Outro: wide from 78.6. |
| 80.77 | End card. |
| 85.58 | Music hit. |
| 89.73 | END |

**Music:** head to bar 20 (41.77s), jump +16 bars.

**Make template job:** `make_template_job.json` (src was the approved Save-5).

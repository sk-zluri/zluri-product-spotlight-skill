---
name: zluri-product-spotlight
description: Create a Zluri "Product Spotlight" video (branded After Effects screen-recording explainer, ~90s, 4K) end to end - project folders, script from the Google Doc via the browser, ElevenLabs "Amanda" VO, cursor-led edit built in AE from the brand template, music cut to length, render, independent motion review. Use when the user asks for a new Product Spotlight / Feature Spotlight / Feature Friday video, or to revise one.
---

# Zluri Product Spotlight Creation

You are making a Zluri **Product Spotlight** video. It shows one product feature through a screen recording, with:
- a branded title card;
- a rounded app window over an animated blue background;
- a virtual camera, highlights, a question card, voice-over and music;
- an end card.

The way the video is made, and the rules for it, come from finished videos the user approved. Follow them closely.

**Skill folder:** `D:\Zluri Files\Skills\zluri-product-spotlight` (called `SKILL` below). It is a git repo
(`github.com/sk-zluri/zluri-product-spotlight-skill`): commit and push when you improve the skill.
- `template/`: the AE brand template plus music and logos.
- `scripts/`: every tool.
- `reference/`: the rules, docs and a worked example.

Read these before planning:
1. `reference/editing-rules.md`. **This is the most important file.** It holds the user's approved editing rules
   and their own fixes.
2. `reference/template-and-pipeline.md`. The template layer map, tools, music and gotchas.
3. `reference/script-and-vo.md`. How to read the script, and the ElevenLabs settings and steps.
4. `reference/example-custom-bi-dashboards/plan.py`. The approved v5 edit as code. It is the pattern to copy.
5. `reference/example-account-review/`. `plan.py` shows the Dec 2026 techniques (phrase-paced VO, cuts on
   page-changing clicks, camera travelling with the cursor, a custom opening scene, a paint-out patch);
   `opening_scene.jsx` is the pattern for a custom scene built as native AE layers.

**Two rules that apply to everything:**
- **All work lives in the AE project as editable layers.** The user changes things later in AE. Never deliver a
  baked clip for something that could be layers.
- **Render versions are decimal** (`v0.1`, `v0.2`, …) until the user approves one; only then `zps.py approve` gives
  it a whole number (`v1`), and later revisions are `v1.1`, `v1.2`, … Never give a render a whole number yourself.

**Working folder:** the user starts the chat in the new video's folder, e.g.
`D:\Zluri Files\<Mon YYYY>\Feature Spotlight - <Feature>`. That folder is the **project**.

**Invocation:** this skill is installed as the `/zluri-product-spotlight` command (a junction in
`~/.claude/skills/` points at this folder, so edits here take effect immediately). Any text after the command is
the user's brief: usually the script tab's title, plus any notes. With no text, find the tab from the folder name.

**Tools you rely on:**
- Run Python scripts with `python <SKILL>\scripts\...`.
- AE is driven through `scripts/run_ae.py` (which `zps.py` calls for you). AE 2026 must be running.
- Chrome is used through the `browser-harness` skill.
- Use windows-mcp `Screenshot`/`Click` whenever AE seems stuck.
- Write long files with the Write tool, never bash heredocs: the shell mangles backslashes and long heredocs.

**When to talk to the user:** ask clarifying questions *at the start, all at once*, or say there are none and carry
on on your own. Report progress briefly. Ask before spending ElevenLabs credits only if the line count is far more
than the script implies.

---

## Phase 1: Project setup

1. Work out the **feature title** from the script tab (Phase 2 can run first) and the **date tag**: ordinal day +
   month, e.g. `14thOct`. Use the release date if the script or user gives one, otherwise today.
2. Run `python <SKILL>\scripts\zps.py --project "<project>" setup --title "<Feature Title>" [--date 14thOct]`.
   - It creates `AE Files/ Assets/ BG Music/ Footage/ PP Project/ Renders/ VOs/Alt Takes/ _claude/`.
   - It copies the template to `AE Files/Product-Spotlight-<date>-Save-1.aep`, which is never modified after this.
   - It copies the music and logos, and writes `_claude/project.json`: names, a 2-line intro title (override with
     `--title-intro "Line one|Line two"`) and the build history.
   - It is safe to re-run: it never overwrites Save-1.
3. **Recording:** the user's screen recording goes in `Footage/`.
   - It is usually already there. If it is not, ask for it now.
   - It is a Chrome capture, typically 3840x2096 at 60 fps.

## Phase 2: Script (browser)

Follow `reference/script-and-vo.md`:
1. Connect browser-harness to the user's Chrome. Find the open Google Doc tab, or open the scripts doc's
   `/mobilebasic` view, and read the text.
2. Locate this video's tab. Extract its rows: Part, Time-stamp, Duration, Flow, Voice over, Comments.
3. Save `_claude/script_all.txt` and `_claude/script.json`. Apply resolved comment threads.
4. VO line N = the Nth "Voice over" cell, wording exact. Note every **Flow** and **Comments** requirement: they are
   checks on the edit.

## Phase 3: Voice-over (ElevenLabs, browser)

1. Generate one file per line with "Amanda - Warm, Polished and Engaging", using the exact settings in
   `script-and-vo.md` and `scripts/elevenlabs_vo.py`.
   - Take 1 → `VOs/Amanda-Warm-VO-Line-N.mp3`.
   - Take 2 → `VOs/Alt Takes/`.
2. Run `python <SKILL>\scripts\vo_analyze.py "<project>"`. It writes `_claude/vo_timing.json` and `vo_words.json`
   and flags takes whose words differ from the script. Regenerate flagged lines, or swap in take 2.

## Phase 4: Read the recording (do this carefully: it decides the quality)

1. Run `python <SKILL>\scripts\src_scan.py "<project>\Footage\<rec>.mp4" > "<project>\_claude\src_scan.txt"`. It finds:
   - loading/blank stretches (skip them);
   - page changes and dialogs, with px boxes;
   - per-second activity (idle = candidate to speed up or trim).
2. Make contact sheets of the whole recording. Run
   `python <SKILL>\scripts\sheet.py <rec> <project>\_claude\src\sheet_000.jpg 0 30 0.5 5 640`
   for each 30s chunk, then denser sheets (0.1–0.2s) around every click.
3. Run `python <SKILL>\scripts\cursor_track.py <rec> > "<project>\_claude\track.txt"`. It lists, in order, where
   the cursor is idle, where it travels (from → to), local changes (typing, menus) and page changes. Use it with
   the sheets to find the exact departure and click frames and the dead time.
4. Write an **event list** (F = recording seconds, px = Footage Comp px, 3840 wide) in the docstring of `plan.py`,
   like the example has. For each step, record:
   - when the cursor starts moving to each target;
   - where and when it clicks;
   - when the page reacts or finishes loading;
   - idle stretches;
   - clicks on the bottom edge: anything below y≈2000 is under the trimmed strip and needs `P.lift`;
   - what the script's Flow/Comments say must be seen.
5. Map the script's Time-stamp ranges onto these events. The edit follows the script's order.

## Phase 5: Plan the edit (`_claude/plan.py`)

Copy `reference/example-custom-bi-dashboards/plan.py` to `<project>/_claude/plan.py` and rewrite `build(P)` for
this recording. Keep the approved structure:

1. **Intro.** VO 1 at 4.0s over the title card. The window rises at 6.1s.
2. **"What it is".** A still of the start screen with a highlight on the key element (no zoom). Then a short
   **teaser**: crossfade to the finished result, zoom onto it once it has faded in, back to rest, and fade back on
   the "Let's…" line.
3. **"Today's example".** `P.qcard(question, t_in, t_out)` over the dimmed and blurred start screen. The question
   comes from the script line, on 2 balanced lines with `\r`.
   - If the script opens with a **problem statement** instead (no footage for it), build a custom scene:
     `P.qcard('', t_in, t_out)` for the dim + `P.overlay(name, '<project>/Assets/<Scene>/scene.jsx', t_in)`.
     See editing-rules.md → "Custom scenes": design system, real logos, beats on VO words, native AE layers.
4. **Steps.** Continuous, sped-up footage that follows the cursor:
   - `P.play`, `P.hold_under` + crossfade (`xin`) to skip loading pages.
   - Camera moves with `P.move(t, Z(px, py, 125|150))` that start on cursor departures and travel with the cursor.
   - A click that changes the page: end the shot on the last old-page frame, start the next on the first
     new-page frame, and `P.cut(P.T, REST)`: the footage cuts, the camera eases out to wide over ~0.8 s starting a few frames before the cut (never a hard camera jump), and the next move in waits for the pull-out to finish. Or pull out before the click as the cursor heads for the footer button. Then move in with the cursor.
   - Speeds: travel and clicks 1.0–1.5x, drawers and menus 1.5–2x, typing and date pickers 3–4x. Trim idle time.
   - VO in phrases: `P.say(n, t, w0, w1)` / `P.say_at(n, word, t_click, w0, w1)`: each phrase on its own action.
   - `P.patch(name, F_clean, box, t_in, t_out)` paints out a stray tooltip or browser popup with a clean frame.
   - Two-step framing when a click opens a dialog elsewhere.
   - `P.anchor(line, 'keyword', t_click)` for VO sync.
   - `P.highlight` for the element the VO points at: box measured to the element's exact edges on a full-res frame (no padding), its own corner `radius`, one highlight per narrated idea (few, never two at once).
   - `P.marker` for every step.
5. **Result and list steps.** The same rules apply. Zoom out during crossfades to new pages.
6. **Outro.** Crossfade to the final state, then `P.move(tin + 0.333, REST)`. Stay wide; there is no final push-in.
   Then call `P.outro(tin)` and `P.freeze('Outro hold', <last F>, P.t_out + 1.2)`.
7. **Solve.** Call `solve(build, PROJECT)`. It:
   - chooses the music edit, so the end card lands 4.8s before the hit;
   - fits the footage speed scale k;
   - places the closing VO line 2.25s before the end card;
   - pushes colliding VO lines;
   - computes the ducking.

Run `python plan.py`. Read the summary and fix every `!!` warning (overlapping phrases, a camera cut that lands
inside a move, pushed lines). Keep k between about 0.85 and 1.15; if it isn't,
trim or extend shots. Then sanity-check:
- every click is visible;
- no camera move starts before its cursor departure;
- no zoom lands on a loading screen;
- no lines overlap.

## Phase 6: Build, render, verify

1. Run `python <SKILL>\scripts\zps.py build`. It produces the next `Save-N` from the template copy and `plan.json`,
   prints a step log and checks coverage ("empty frames: none"). Any `FAIL` line must be fixed.
2. Run `python <SKILL>\scripts\zps.py exprcheck`. It must report `0 expression errors`. AE shows errors as an orange
   bar in the viewer.
3. Run `python <SKILL>\scripts\zps.py render`. It renders `Renders/Zluri-Product-Spotlight-<Title>-<date>-vX.Y.mp4`
   (the next decimal working version); a 90s 4K video takes a few minutes. Run it in the background.
   - It also writes the subtitles `...-vN.srt` beside the mp4 (needs `_claude/vo_words.json` from Phase 3).
   - The cues come from where the VO layers actually sit in that save, so the user's own moves and trims carry
     through. The wording is what Amanda says, with names spelled as in the script.
   - Read the printed cues. If whisper misheard a word, put the line's corrected text in `_claude/srt_text.json`
     (`{"7": "..."}`, same word count) and run `zps.py srt --v X.Y`.
   - When the user edits a save by hand and renders it themselves, make subtitles for their render the same way:
     render nothing; write `_claude/vo_layers-vN.json` from a dump of their save (VO layer start/in/out/stretch, in
     work-area time), then run `zps.py srt --v N`.
4. Verify it yourself:
   - `python <SKILL>\scripts\glitch_scan.py <render>` must find no blips.
   - Make contact sheets of the render: every 1s overall, and 0.1–0.2s around each move, crossfade and click.
   - Check loudness: `ffmpeg -i <render> -af ebur128 -f null -`. The approved videos are around −18 to −19 LUFS.
5. **Independent review** (the user requires it):
   - Fill in `reference/review-brief.md` and give it to a fresh-context Claude subagent and/or Codex CLI. Do not
     include your own notes.
   - Verify each finding on frames, fix the plan, rebuild (new Save, new render) and review again until it is clean.
6. Report to the user with:
   - the save and render paths;
   - what was done for each script requirement;
   - the review results, and anything left that you could not fix (with the reason).

## Revisions (the user reviews and gives notes, or edits in AE themselves)

- **Approval:** when the user says a render is approved ("make v0.4 the v1"), run `zps.py approve --v 0.4`.
- **Notes:** change `plan.py`, run `zps.py build` (it always builds fresh from Save-1 into the next Save-N), then
  render, check and review as above. Number the changes in your reply the way the user numbered their notes.
- **The user edited a save by hand** (`zps.py status` shows it; `build` refuses to overwrite their work):
  1. Run `zps.py dump --save <ours>` and `zps.py dump --save <theirs>`, then `zps.py diff <ours> <theirs>`. If they saved over our build, diff against the previous save and against `plan.json` to tell their changes from ours. The dump shows the value under each expression (e.g. a highlight's gradient points).
  2. Watch those moments in their render (`sheet.py`).
  3. Work out *why* they made each change, and fold it into `plan.py`. For things the plan cannot express (new
     layers, design tweaks), patch on top of their save with `zps.py build --from <theirs>`, or a small custom jsx
     that copies `build.jsx`'s patterns. Never discard their edit.
  4. Append the lesson to `reference/editing-rules.md` → "Learned from the user's edits". This is how the skill
     improves.
- **The template itself changed** (new logo, new card design): rebuild it with `scripts/make_template.jsx`; see its
  header and the job used for the Oct 2026 template in `reference/example-custom-bi-dashboards/notes.md`.

## Checklist before you call it done
- [ ] VO 1 at about 4s; every line in sync with its click; no overlaps; the tagline over the outro and end card.
- [ ] Every click visible; the cursor never cropped; no loading or blank frames. Page-changing clicks cut on the
      click; skips crossfade.
- [ ] Every new page starts wide, then the camera moves in with the cursor; 30f brand ease.
- [ ] Nothing faster than 4x on screen; multi-action VO lines split into phrases that sit on their actions.
- [ ] Everything is editable in the AE project (no baked clips). Render named as a decimal version.
- [ ] Highlights sit exactly on the element's border with its corner radius, show mint and purple, never two at once, inside the window, no extra zoom on stills.
- [ ] No hard camera jump at a page-changing click: the camera eases out on the new page or is already wide. The question card reads in 2 lines.
- [ ] The outro stays wide; the end card is 4.8s before the music hit; the music splice is inaudible (listen around
      the cut).
- [ ] `empty frames: none`, `0 expression errors`, glitch scan clean, loudness checked.
- [ ] `.srt` beside every delivered render; cue text checked against the script (names, misheard words).
- [ ] Fresh review done and findings resolved. Saves and renders numbered incrementally; Save-1 untouched.

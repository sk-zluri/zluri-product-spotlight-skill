# Template, tools and gotchas

## Template: `template/Product-Spotlight-Template.aep`

The template was made from the approved v5 project by `scripts/make_template.jsx`. It keeps every brand element and
strips the video-specific parts: footage shots, VO, camera keys and markers.

**Main comp:** `Zluri-Product-Spotlight-TEMPLATE-v1`, renamed per video. It is 3840x2160 at 30 fps, 190s long; the
work area sets the length.

| Layer | What it is |
|---|---|
| `Q-Card-Text`, `Q-Card-Blur`, `Q-Card-Dim` | Question card. Dim/blur are adjustment/solid layers matted to `Matte`. Text uses TextEvo, a pseudo-effect from the TextEvo ScriptUI panel; only copy or duplicate this layer, never recreate it. |
| `Top-Title` | Top-right title (Inter 40, right-aligned). Fades in at 7s and out at the end card. |
| `zluri-logo-top` | Top-left small logo (the old mark). |
| `Zoom-Null` | The camera. Every footage shot and highlight is parented to it. Rest pos (-3.9355, 77.7), scale 100. |
| `Matte` | Rounded-window alpha matte (disabled = used as matte only). |
| `HL-Prototype` | Gradient sweep highlight (stroke trims, gradient ramp, light fill). The builder duplicates it once per highlight, then deletes it. |
| `Boxes-Null-1` | VO layers are stacked above it. |
| `Footage placeholder` | Removed by the builder; it adds one layer per shot (precomp `Footage Comp`). |
| `BG-Window` | Translucent window. Rises at 6.1s and drops at the end card (keys 3/4). |
| `www.zluri.com`, `End-Logo` | End card: typewriter URL in a TextBox 2 pill, plus the new lockup at 136%. |
| `Transition-Null-1` | Intro group. Pushes up at 6.1s. Children: `Intro-Title` (Satoshi 160, TextEvo), `Product Spotlight` pill text + `Ft-Wk-Text-Box-1`, and its matte and `Intro-Logo`. |
| `Noise`, `Grid`, `Animated-Gradient-BG` | Background (fractal noise + blur + tint). |
| `BG-Music-Edit` | Precomp: `Music - Head` / `Music - Tail` layers of the same track, spliced with a 1-frame −4 dB crossfade. |

**Footage Comp:** 3840x2040 at 60 fps. The recording is scaled to 3840 wide and top-aligned; the bottom 56px of a
3840x2096 Chrome capture (padding plus the link bar) is trimmed. The footage layer's Position Y keys are the "lift".

**Geometry:** the constants are in `zps_plan.py`. `Z(px, py, scale)` frames footage px at the window centre (clamped
so the window stays filled); `px_of(pos, scale)` is its inverse, for reading the user's hand-made camera keys.

**Brand motion:**
- Camera, window and grid moves: 30f, bezier, speed 0, influence out 34% / in 89%.
- Opacity fades: 33/33. Scene crossfade 20f, click crossfade 8–12f.
- TextEvo reveals: strength 100→0 over 30f, ease 30%/90%.
- Intro: logo blur 50→0 and up 200px; pill box grows; title TextEvo; the window rises at 6.1s.
- Outro: the window drops at the end card; top title and logo fade 7f later; URL types on.

## Tools (all in `scripts/`)

| Script | Use |
|---|---|
| `zps.py setup / build / render / approve / srt / dump / diff / exprcheck / status` | Project CLI (see SKILL.md). Saves auto-increment; renders are decimal working versions (`v0.1`, `v0.2`…) until `approve` turns the one the user approved into the next whole version. `build` refuses to run if the newest save was edited by hand, and level-matches the VO lines (`VOs/_wav/gains.json`). |
| `zps_plan.py` | Planning library: `Plan`, `Z`, `REST`, `solve`. Beyond play/freeze/move/highlight: `say` / `say_at` (a phrase of a VO line paced to the cursor), `cut` (a page-changing click: the footage cuts and the camera eases out to wide; `ease=0` for a hard camera cut), `overlay` (a custom scene `.jsx`, built as native layers above the question-card dim), `patch` (masked freeze that paints out a stray tooltip or autofill popup). |
| `cursor_track.py` | Frame-diff timeline of the recording: where the cursor is idle, moving (from → to, in Footage Comp px), where something changes locally, where the PAGE changes. Read it next to the contact sheets to find departures, clicks and dead time. |
| `html_anim_render.py` | Stills (or an alpha clip) of an HTML scene prototype. For design previews only: the delivered scene is native AE layers. |
| `run_ae.py` | Runs a skill `.jsx` in the running AE (`AfterFX.exe -r`) and waits for its log. |
| `build.jsx` | Template copy + `plan.json` → next save. Swaps footage, sets titles, Q-cards, overlays (scene `.jsx`), VO (whole lines and trimmed phrases), highlights, shots, paint-out patches, lift, camera (moves and cuts), music, ducking, outro and markers; checks coverage; saves. |
| `render.jsx` | Work area → H.264 (40 Mbps output-module template). Also records each VO layer's start/in/out/stretch (`_claude/vo_layers-vN.json`) for subtitles. |
| `make_srt.py` | Subtitles: VO layer positions + whisper word timings → `.srt` (sentence cues, 2 × 42 chars, script spelling, `_claude/srt_text.json` overrides). `zps.py render` runs it; `zps.py srt --v N` re-runs it. |
| `dump.jsx` + `aep_dump_text.py` | Full project dump (layers, keys, eases, expressions and the values under them) for diffing. |
| `expr_check.jsx` | Lists expression errors. AE shows them as an orange bar in the viewer. |
| `make_template.jsx` | Maintenance: rebuild the template from a newer approved project. |
| `src_scan.py` | Recording map: loading stretches, big changes with px boxes, per-second activity. |
| `sheet.py` | Labelled contact sheets of any video (`t0 t1 step cols width`). Use it on the recording to read cursor positions and on renders to check moves. |
| `glitch_scan.py` | Flags 1–2-frame blips (blank or flash frames) in a render. |
| `compare_renders.py` | Frame-by-frame difference between two renders. Use it as a regression check after changing the template or the builder; the BI example rebuilt from the template matched the approved v5 apart from intended 1-frame shifts. |
| `vo_analyze.py` | VO speech/pause timing and whisper word timings; flags takes that differ from the script. |
| `music_analyze.py` | Beat grid and splice costs for a new music track. |
| `elevenlabs_vo.py` | ElevenLabs generate/download helpers for browser-harness. |

## Music (`reference/music_track.json`)

- **Track:** "mornings-swoop" at 115 BPM. Bar = 2.0869s, first beat 0.0138s, final hit 118.968s, end 123.13s.
- **End card:** sits 4.8s before the hit.
- **Shortening:** play the head to a 4-bar phrase boundary, then jump forward a multiple of 4 bars. A negative jump
  repeats a section to make the track longer. `Music.choose()` picks the jump whose end card lands nearest the
  content's natural end, plus the cheapest-sounding splice after 25s, which is under ducked VO.
- **Approved edit:** head to bar 20 (41.77s), jump +16 bars (to bar 36).
- **Editing it later:** the music stays editable in AE — move the tail layer by whole bars.

## Gotchas (each cost real time)

**Driving AE**
1. If AE has no project open, `-r` scripts can fail with a modal "null is not an object". Every skill script opens
   its own file.
2. AE blocks on modal dialogs: an expression error, "file exists, overwrite?" or a missing-font notice. If
   `run_ae.py` times out:
   - Take a windows-mcp Screenshot.
   - Dismiss the dialog (Click).
   - Re-run.
3. `rq.render()` stops on "overwrite?" if the output exists. `render.jsx` deletes the file first.

**Building the comp**
4. Stretched layers get float in/out points such as 30.500000064, so back-to-back cuts can leave one empty frame.
   The builder overlaps every cut by 2 frames and runs a per-frame `activeAtTime` coverage check.
5. Changing a layer's `startTime` moves its keyframes with it. Re-key anything that must stay at fixed comp times
   (the music splice; the builder does this).
6. Renaming a comp by script does NOT update expressions that name it (`comp("old name")`), so they break. Example:
   `Ft-Wk-Text-Box-1-Matte` has 29 of them. `fixSelfCompRefs` rewrites them to `thisComp`, and the builder runs it
   after renaming.
7. Importing another `.aep` to copy a layer leaves its whole folder behind (`folder.remove()` can silently fail).
   Its comps can then shadow ours in name lookups. Find comps by content (`findMainComp`, `findFootageComp`) and
   avoid importing projects.
8. `copyToComp` renames a layer if the name already exists.

**Text, VO and media tools**
9. TextEvo is a pseudo-effect from a ScriptUI panel (installed in every AE version on this PC). Duplicate an
   existing TextEvo layer rather than adding the effect by script.
10. ffmpeg here has no drawtext/fontconfig, so label frames with PIL (`sheet.py`).
11. Whisper: use `medium.en`, because `small.en` drops words. Get timing from silencedetect and word timestamps
    from whisper.
12. ElevenLabs downloads: see `elevenlabs_vo.py`. Both takes share one filename, stale buttons and the flaky
    search box are covered there.
13. Bash heredocs choke on very long scripts. The shell also collapses `\\` to `\` inside commands, which silently
    breaks escape sequences in generated Python and JSX. Write and edit files with the Write/Edit tools instead.

**AE sessions**
14. After a script ends, AE needs a moment to unwind. Launching the next `-r` script too soon gives a modal: "Attempt
    was made to run a second script while one was already running". `run_ae.py` waits 4s after each script; if the
    modal still appears, click OK and re-run.
15. Skill scripts refuse to open a project while AE holds **unsaved changes** (with dialogs suppressed, AE could
    discard the user's work silently). Ask the user to save or close. `render.jsx` closes its project without saving
    after rendering, because the render queue entry marks it dirty.
16. When you finish, leave AE as the user had it: reopen their latest save if your scripts replaced it.

**Paths, audio and scenes (Dec 2026)**
17. Folder names with `[ ]` (e.g. `[PS] Account Review`): Python `glob` treats them as a character class
    (`glob.escape` the folder), AE's `$.evalFile` fails on them (read the file and `eval` it, or run a copy from
    Temp), and Git Bash rewrites `$PWD`. Pass the Windows path to `--project`.
18. AE can refuse or mis-time ElevenLabs mp3s. `zps.py build` conforms every line to 48 kHz mono WAV in `VOs/_wav`
    and brings all lines to the loudness of the loudest one (peak ≤ −1 dBFS).
19. Shape layers by script: after `addProperty` on a group, older references to its siblings are invalid. Re-fetch
    by name. The first group in a shape layer draws on top. A new shape layer sits at the comp centre: set its
    position, then draw around 0,0.
20. CSS `cubic-bezier(x1,y1,x2,y2)` as an AE ease: out-influence `x1·100` with speed `Δ/Δt·y1/x1`, in-influence
    `(1−x2)·100` with speed `Δ/Δt·(1−y2)/(1−x2)`.
21. Fonts: only Satoshi is installed for AE on this PC (Inter is not). Use `Satoshi-Medium` / `Satoshi-Regular`.
22. Playwright's bundled Chromium is not installed; launch with `channel='chrome'`.
23. Buttons on the recording's bottom edge: the recorded cursor itself is clipped there. `zps_plan.LIFT_PX` can be
    raised to the full hidden strip (recording height scaled to 3840 wide, minus 2040), but the cursor's lower half
    is still missing. When the user records again, ask for a little space below footer buttons.

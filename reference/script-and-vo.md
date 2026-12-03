# Script and voice-over

## Where the script lives

- The scripts are in the Google Doc **"Feature Friday Scripts - 2026"**
  (`https://docs.google.com/document/d/1UcA1bG2ZI4r529Q4TgUpcMD1MtM39PqPrT9D_RTl-No`), one tab per video.
- The user usually also has the right tab open in Chrome.
- Read it with browser-harness. The user's Chrome session is already signed in.
- The doc's export endpoint fails from the page, but the `/mobilebasic` view gives all tabs as plain text:

```bash
browser-harness <<'PY'
for t in list_tabs(): print(t)          # find the open doc tab (note its tab id ?tab=t.xxx if present)
new_tab('https://docs.google.com/document/d/1UcA1bG2ZI4r529Q4TgUpcMD1MtM39PqPrT9D_RTl-No/mobilebasic')
wait_for_load()
t = js("document.body.innerText")
open(r'<project>\_claude\script_all.txt', 'w', encoding='utf-8').write(t)
print(len(t))
PY
```

If the user names a different doc, or the open Chrome tab is a different doc, use that doc's id the same way.

**Finding the right video's tab in the text:**
- Each tab starts with the tab title (e.g. "Custom BI Dashboards"), then a table with the columns
  **Part | Time-stamp | Duration | Flow | Voice over | Comments**. Cells are separated by tabs and blank lines.
- Find it by the title the user gives, or by the newest tab without a finished video.
- Confirm with the user only if it is ambiguous.

**What each column means:**
- **Voice over:** one VO line per row, in order. Line N is the file `Amanda-Warm-VO-Line-N.mp3`.
  - Keep the wording exactly. Use curly apostrophes (’) as written.
  - The first line names the feature: "In this week's Product Spotlight, we're looking at <feature>."
  - The last row is the tagline ("Your questions, your charts. Custom widgets in Zluri BI Dashboards.").
- **Time-stamp:** where that part is in the raw recording (mm:ss). Treat it as a guide: the real events come from
  the recording itself.
- **Duration:** a starting point only. The doc comment says "speed up or slow down if needed".
- **Flow and Comments:** what must be visible. For example "Make sure the default -> custom label change is clearly
  visible" means do not speed past it, and highlight it if it is small.
- **Comment threads** at the end ([a], [b]…) can change lines. Use the resolved wording. If a thread is unresolved,
  ask.

**Files to write:**
- `_claude/script.json`: `{"title": ..., "lines": [...], "rows": [{part, timestamp, duration, flow, vo, comments}]}`.
  `vo_analyze.py` checks the takes against it.
- The intro title (`Intro-Title`) is the feature name on 2 balanced lines (e.g. "Custom Widgets in\rBI Dashboards").
  Set it in `_claude/project.json` as `title_intro`.
- `Top-Title` is the feature name on one line.

## Voice-over: ElevenLabs "Amanda"

**Voice settings (brand):**
- Voice: **Amanda - Warm, Polished and Engaging**, model **Eleven Multilingual v2**.
- Speed 0.90, Stability 50%, Similarity 75%, Style Exaggeration 10%, Speaker boost ON.
- Output MP3 44.1 kHz 192 kbps.

**One file per script line.** It is cheap to redo one bad line. Each Generate gives 2 takes:
- Take 1 → `VOs/Amanda-Warm-VO-Line-N.mp3`.
- Take 2 → `VOs/Alt Takes/Amanda-Warm-VO-Line-N-take2.mp3`.

**Steps:**
1. In browser-harness, open `https://elevenlabs.io/app/speech-synthesis/text-to-speech` (signed in).
2. Run `exec(open(r'...\scripts\elevenlabs_vo.py').read())` with `PROJECT` set.
3. Run `setup_downloads()`, then `check_settings()`. Make the voice and sliders match the brand settings before
   spending credits; if the UI changed, screenshot and set them by hand.
4. For each line, run `gen_line(n, text, first_words)`. It skips generation if History already has 2 rows for
   that text.
5. Run `python scripts/vo_analyze.py <project>`. It transcribes every take with whisper medium.en and flags any
   wording mismatch.
6. Listen-check anything flagged; regenerate a bad line, or use take 2 if it is better. To swap takes, rename the
   files so the main file is always `...-Line-N.mp3`.

**If the user generated the VO themselves**, just put the files under those names and run `vo_analyze.py`.

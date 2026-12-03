# Motion review brief (template)

Copy this file to `<project>/_claude/review/brief.md` and fill in the `<…>` parts. Give it to a fresh reviewer
that has no context:
- a Claude subagent whose prompt is only this brief, plus its output folder; and/or
- Codex CLI: `codex exec -s workspace-write "Read <brief path> and follow it. Write your report to <out>/report.md."`
  The user says Codex is free to use; supervise what it reports.

Run two reviewers on the first full render. Afterwards, one reviewer per revision is enough.

Don't tell the reviewer what you changed or what you suspect: that anchors it. Verify each finding yourself on
frames before acting on it. Reviewers can be wrong. One known false positive: the cursor is baked into the
recording, so it can jump across a crossfade between two pages.

---

# Motion review brief: Zluri "Product Spotlight" screen-recording explainer

You are a fresh, independent motion-design reviewer. Review ONE rendered video for **animation, transitions,
timing and glitches only**. Do NOT review the content: the wording, script, voice, product claims, the product's
UI design and the branding copy are all out of scope.

## The video
`<render path>`. It is 3840x2160, 30 fps, about <N> s, with AAC stereo audio. Treat it as read-only, and don't
modify any file outside your output folder `<out folder>`.

**Structure:**
- A branded title card.
- A product screen recording inside a rounded "window" over an animated blue background, with:
  - a virtual camera (zoom and pan moves);
  - gradient highlight boxes;
  - a question card (the screen dims and blurs, white text reveals);
  - voice-over and music.
- At the end, the window drops away to an end card (logo plus a typed URL).

## The editor's standards (judge against these)
1. **The cursor is the hero.** It guides the viewer's eye through each action, and zooms and highlights only
   assist. Every click or action the cursor performs should be visibly shown, and the cursor should never be
   cropped or teleport.
2. **Cuts follow the cursor.** When a click opens a new page, the picture cuts to the new page on that click
   (that is intended). The camera must not jump on that frame as well: it eases out to the wide view over about
   0.7-1 s, starting a few frames before the cut, or is already wide when the click lands. Anywhere else, a change of page or a skip in time should crossfade, not hard-cut. Continuous
   footage that is just sped up is fine.
3. **Camera moves follow the action.**
   - They start when the cursor starts moving toward the thing being shown.
   - A new page is first shown wide, then the camera moves in together with the cursor (not before it, not
     after it has arrived).
   - They land on something meaningful, never an empty or loading screen.
4. **Highlights are exact.** Each box sits on the border of the element it marks (same size, same corner
   radius, no floating gap), shows a mint-to-purple gradient, and stays inside the screen window. Two highlights are
   never on screen at once.
5. **No glitches:** no blank or missing frames, flashes, pops, jitter, frames from unrelated footage, or audio
   clicks and drops.
6. **Breathing room:** the title card gets a few seconds before the voice-over starts.
7. **Brand camera move:** 30-frame moves with a strong ease (fast start, long gentle settle).
8. **Sync:** voice-over and on-screen action match. The narration describes what the cursor is doing at that
   moment. Lines are split into phrases; each phrase should sit on its own action, and no phrase should sound
   clipped or cut off mid-word.
9. **Absorbable pace:** sped-up typing or form filling must still be followable (nothing that looks like a blur);
   no stretch where nothing moves and nothing is said for more than about 1.5s.
10. **Flow:** every shot should follow from the previous one. Flag any place where the picture jumps somewhere the
    cursor did not lead.

## Voice-over lines (for sync checking only, not for content review)
<numbered list of the VO lines>

## How to work
- **Tools on this machine:**
  - `ffmpeg`/`ffprobe`. There is no drawtext/fontconfig, so label frames with Python PIL instead.
  - Python 3 with numpy, PIL, librosa and `openai-whisper` (use `medium.en`).
  - Helper scripts: `D:\Zluri Files\Skills\zluri-product-spotlight\scripts\sheet.py` (contact sheets) and
    `glitch_scan.py`.
- **Sampling:**
  - Sample the whole video with contact sheets every 0.5–1 s.
  - Then go through every frame around each transition, camera move, highlight and page change you find.
  - Check programmatically for blank, duplicated or foreign frames.
- **Audio:** check the music bed for clicks, dropouts or abrupt level jumps.

## Report format
A list of findings, most severe first. For each finding, give:
- the timestamp (in seconds and as a frame number);
- the category: glitch / transition / camera / cursor-visibility / highlight / sync / audio / easing;
- what you see, and why it breaks the standards above;
- a concrete suggested fix;
- how confident you are.

Mark anything you could not verify. Also list briefly what you checked and found to be fine. Be concrete and
skeptical, and leave out nitpicks you are not confident about.

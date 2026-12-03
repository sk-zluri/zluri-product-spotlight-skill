# Editing rules (what the user approves)

These come from the user's review of the first Product Spotlight (Custom BI Dashboards, Oct 2026) and from
the fixes they made by hand in AE for the final v5. Treat them as hard requirements. They outrank the script's
suggested durations: the script says "the durations are just a starting point. speed up or slow down if needed".

## The core idea

> "The cursor is the hero that guides a viewer's eye to the actions; all the zooms and highlights are just
> assisting the viewer to see the journey/flow better."

Plan every shot around **cursor events in the recording**: where the cursor starts moving, where it clicks, and
when the page reacts. Only after that, place the camera moves and the VO on those events.

## Footage and cuts

- **Show every click.** Never cut away before a click lands, and never let the camera crop the cursor. If a button
  sits on the recording's bottom edge, follow it down with the camera. If the cursor is in the trimmed bottom strip,
  lift the footage 56px (`P.lift`) for that moment, then drop it back during the next camera move.
- **A click that changes the page is a cut** (user, Dec 2026: "when Next is clicked, it can cut to the new screen").
  The recording itself cuts there, so end the shot on the last frame of the old page and start the next shot on the
  first frame of the new one. Do not hold on the button and crossfade.
- **The footage cuts, the camera never jumps** (the user's own v1 edit, Dec 2026: "the transitions just after
  clicks"). A hard camera cut from the zoomed button to the wide page on the same frame is two changes at once and
  reads as a jolt. The user replaced it with one of these, and said it made the cuts "way better":
  - **Ease out across the cut** (the default; the user confirmed it): the camera settles on the button, then starts
    easing out to the wide view **3–6 frames before the page changes** and finishes 0.5–0.9 s into the new page
    (0.7–1.0 s in all, brand ease). The camera is already moving on the cut frame, so the motion carries the eye
    across it and the new page is revealed by the pull-out. `P.cut(P.T, REST)` does this (0.8 s, starting 0.15 s
    early). Land the move onto the button early enough that it rests there about 0.3 s first; shorten that move to
    20 frames if needed.
  - **Pull out before the click**: when the cursor travels a long way down to the footer button, start the move to
    the wide view as the cursor departs, so it lands wide on the click; the page then cuts wide → wide with no
    camera change (`P.move(t_departure, REST)` and no `P.cut`).
  - **Finish the pull-out first** (user's answer): the next move in starts when the pull-out ends, straight away,
    with no hold on the wide view needed, even if that puts the camera slightly behind the cursor. Never cut a
    pull-out short to chase the cursor.
- **Crossfade only when you skip something**: a loading page, or a jump to another part of the recording
  (20f, 33/33 ease; 8–12f when a click starts it). Never a hard cut between two unrelated moments.
- **Skip app loading screens.** Freeze the last pre-click frame (`hold_under`) under a crossfade into the loaded
  page. Never show a white or blank loading frame, and never zoom into one.
- **Prefer continuous, sped-up footage** to cutting dead time, so the cursor never teleports.
- **Speeds the user accepts** (Dec 2026: 14x typing and 12x date picking looked like "The Flash is using the
  computer"):
  - cursor travel to a target and the click itself: 1.0–1.5x;
  - drawers, menus and forms the script says to "speed through": 1.5–2x;
  - typing and other repetitive entry (date pickers): 3–4x. "A tad slower" than a blur, never normal speed;
  - anything longer than that is trimmed (idle stretches) or skipped with a crossfade, not sped up further.
- **Trimming idle time *within* a page is allowed** where the motion hides it (from the user's v5 edits):
  - They cut 0.4s where the cursor sat still between two metric-dropdown actions.
  - They cut 3s out of a slow scroll, cutting while the page was still scrolling so the motion masks the jump.
  - They then rebalanced speeds (about 1.8–2.2x) so the following click landed at the same moment as before.
  - Only cut when the cursor is idle, or when the whole page is moving. Never cut mid-cursor-travel.
- A layer must never leave an empty frame. The builder overlaps every cut by 2 frames and checks coverage on
  every frame. Run `glitch_scan.py` on each render as well.

## Camera (Zoom-Null)

- Every move is 30 frames with the brand ease: speed 0, out 34% → in 89%. Use 150% for fields and buttons, and
  125% for a wider working area.
- **A move starts when the cursor starts heading for the target**, not before it (it would lead the action) and not
  after it (it would lag). Find the departure frame on a contact sheet. Let the move land just before the click.
- **Establish every new page** (user v5 fix):
  - A new page reaches the full view (`REST`) within its first second: by the eased pull-out when a click opens
    it (see "The footage cuts, the camera never jumps"), or by pulling out during the crossfade when you skipped
    to it.
  - Hold it wide until the cursor sets off (about 1s).
  - **Then move in together with the cursor** (user, Dec 2026: "the zoom can happen in tandem with the cursor, as
    the user expects the cursor is guiding the flow"). Start the move on the frame the cursor departs, so both
    arrive at the work area together. The camera never goes anywhere the cursor is not going.
- **Two-step framing for a dialog that opens elsewhere** (user v5 fix, Save button → Save dialog):
  - First frame the button being clicked (zoom lands as the cursor reaches it).
  - When the dialog appears, pan to the dialog's field about 0.5s after it opens, at the same scale.
  - Hold through the typing and the confirming click.
  - Pull out to `REST` *during* the crossfade to the next page.
- **Don't zoom into the outro.**
  - The user removed the last push-in. The outro shot pulls out to the full view after its crossfade and stays
    wide into the end card.
  - The closing line plays over the wide shot and the end card.
- Never zoom onto blank, loading or empty areas. Never keep a framing that crops the cursor.

## Highlights

The user reworked every important highlight by hand for the Account Review v1 (Dec 2026). What they did:

- **Fit the element exactly.** The stroke sits on the element's own border: same width, same height, same corner
  radius. Measure the element's edges on a full-resolution frame of the recording (not a contact sheet) to within
  2–3 px, and use `P.highlight(name, t, box)` with no padding. A padded box (my earlier 10–20 px) floats around the
  element and looks approximate. They tightened chips, a table row and a settings row this way.
  - Corner radius: pass the element's own (`radius=` in recording px): a pill chip was 23, the template default
    suits cards. A square-cornered box on a rounded chip is wrong.
  - Exception they left alone: a loose group with no border of its own (a preview panel, the KPI tiles in the BI
    video) keeps about 20 px of breathing room (`pad=20`).
- **The gradient must show both colours.** Mint (top-left) to purple (bottom-right) along a diagonal that starts
  outside the top-left corner and ends outside the bottom-right one, so the stroke changes colour as it travels.
  The builder now sets this per box; before, the ramp sat far below the box and every highlight came out flat mint.
  After a build, look at one highlight at full size and check you can see mint and purple.
- **Small elements get a lighter touch** (user's answer: 8 for small elements, 12 stays for cards, rows and
  panels): stroke 8 and a 2.0 s draw-on instead of 2.67 s for chips and buttons (the builder does this for boxes
  under 140 px high; `stroke=`, `draw=` override). Every highlight in a set (the four chips) gets the same stroke.
- **Highlight what the narration is about, at the size of the idea.** "Zluri Insights gets to work" → they
  stretched the box from the "Zluri Insights" label to the whole Insights bar (label and all chips); the chips then
  get their own boxes as each is named.
- **Fewer highlights.** They switched off the highlight on the filter criteria; their reason: "too many
  highlights". Use one per narrated idea, on the thing the line is about (there, the preview result), and skip
  highlights on intermediate steps the cursor already shows. Never two on screen at once.
- **Start it with the thing it points at**: on the cut to the page, or the moment the element appears (they moved
  two highlights 0.15–0.45 s earlier to sit on the cut / the drawer closing), not after a pause.
- A repeat highlight on the same element (the External chip after it is clicked) is a duplicate of the first one:
  same box, same radius, same stroke.
- Keep it inside the screen window. It is track-matted to the window, so it never reaches the border.
- A highlight on a still frame is enough on its own. Don't zoom as well.

## Question card ("Today's example")

The question card replaced v1's yellow pill (user v5):
- The window dims to 65% black and blurs (Fast Box Blur 13) over 30f. Both overlays are matted to the window.
- 0.3s later, the question appears as white Satoshi Medium 160, centred on two balanced lines. It reveals word by
  word with the TextEvo animator (strength 100→0 over 30f, delay 1.2).
- Everything fades out over 20f.
- Timing: it starts on the words that pose the question ("Say you want to know…") and ends about 1.15s after
  the line finishes.
- The screen behind it is a freeze of the dashboard, which ends about 0.2s before the card has faded.
- `P.qcard(text, t_in, t_out)` builds all of this from the template layers.

## Timing and VO

- **Intro breathing room.** VO line 1 starts at about 4.0s over the title card. The window rises at 6.1s.
- **Line spacing.**
  - Line 2 starts 1.0s after line 1 ends.
  - Other lines start at least 0.35s after the previous line's speech ends; the plan pushes a line later if not.
- **Pace the VO to the action, phrase by phrase** (user, Dec 2026). A line that names several actions is split at
  its commas and each phrase is placed on its own action, so the viewer can absorb each one:
  - "Name it," on the click into the name field → the sped-up typing finishes → "assign an owner," as the cursor
    leaves for the owner field → the owner is picked → "and this time, select Account…" lands on that click.
  - `P.say(n, t, w0, w1)` places the words w0…(before w1) of line n at t; `P.say_at(n, word, t_click, w0, w1)`
    puts a word of the phrase on a click. The builder trims the VO layer inside the silences and fades the cuts.
  - Listen to every split. If a phrase sounds cut off, regenerate that line with a pause at the comma.
  - Do not let narration run ahead of the screen: if the action needs longer than the phrase, the next phrase waits.
- **Anchor VO lines to clicks.**
  - Put the key word about 0.2s before the click it describes (`P.anchor(n, 'word', t_click)`).
  - Examples: "open **Widgets**" lands on the Widgets click; "**line** chart" lands as Line is picked.
  - Narration that describes a movement ("with the raw data right below") lands as the cursor starts moving.
- **Scene fades follow the VO.** For example, the fade back from the teaser starts on "Let's build one together".
- **Teaser.** Before the steps, a short look at the finished result, faded in and out over 20f. The camera zooms
  onto it after it has faded in.
- **Closing line.** The last line (the tagline) starts 2.25s before the end-card transition; `solve()` places it.
- **End card.** It comes in 4.8s before the music's final hit.
- **Music level.** −10 dB before the VO, −30 dB under the VO, and back to −10 dB in gaps of 2s or more, with 20f
  linear ramps. The music is cut on 4-bar phrase boundaries (see template-and-pipeline.md).

## Process the user expects

- **Incremental saves.** Every change goes into a new `...-Save-N+1.aep`. Never touch Save-1 or any save the user
  edited.
- **Render versions are decimal until the user approves** (user rule, Dec 2026). Everything the agent renders is a
  working version: `v0.1`, `v0.2`, … Only a render the user has reviewed and approved gets a whole number: when
  they say "make v0.4 the v1", run `zps.py approve --v 0.4`. Feedback after that continues as `v1.1`, `v1.2`, …
  until they approve again (`v2`). Never give a render a whole number yourself.
- **Everything is built inside the AE project** (user, Dec 2026: "I want every work to be done in AE, so I can
  change things later"). No baked clips: a custom animation is native shape, text and image layers in its own
  precomp (see "Custom scenes" below), fixes are layers (`P.patch`), VO phrases are trimmed layers.
- **Independent review after each build.** Before showing anything:
  - Get a fresh reviewer with no context (a Claude subagent with only the brief, and/or Codex CLI) to review
    **animation, transitions, timing and glitches only** — not the content. Brief: `review-brief.md`.
  - Fix what they find, then show the user. Codex is free for the user; delegate to it freely, but supervise it.
- **If the user edits a save by hand, learn from it.**
  - `zps.py dump` both saves and `zps.py diff` them.
  - View those moments in their render.
  - Fold the changes into the plan and into this file (append to "Learned from the user's edits" below).
  - Never rebuild over their edits.
- **Ask clarifying questions immediately**, or say there are none and continue autonomously. Use windows-mcp
  screenshots whenever After Effects seems stuck: it is usually a modal dialog.

## Learned from the user's edits (append new lessons here)

- 2026-10-29 (BI Dashboards v5):
  - Question pill → dim+blur question card.
  - Establish new pages wide before zooming in.
  - Two-step Save framing (button, then pan to the dialog).
  - No final push-in on the outro; the zoom-out is delayed until after the outro crossfade.
  - Trimmed idle cursor/scroll time inside S4/S5.
  - Bigger padding on the KPI highlight.
  - New Zluri lockup logo ("AN INFOTECH COMPANY", `Assets/Zluri Final Logos/Zluri Lockup-Knockout&Colour.png`)
    on the intro (80%) and the end card (136%). The top-left in-video logo stays the old mark.
- 2026-12-03 (Account Review, the user's review of v0.4):
  - "The cursor is what the viewer follows visually, so the cursor is the hero. The video needs to flow
    accordingly." Camera moves travel with the cursor; page-changing clicks cut; nothing happens off the cursor's
    path.
  - Typing at 14x and dates at 12x were far too fast → the speed table above. VO lines are split into phrases and
    paced to the actions.
  - The ending "didn't feel like it has a flow": it jumped between list, detail page, wide Insights view and back.
    Now one continuous path: created row → open it → Review → Insights page wide → camera goes to the chips with the
    cursor → each chip is highlighted on its word → the click on the one the VO names → pull out for the closing
    line on the same page. Do not cut back to an earlier screen for the outro.
  - The opening animation used letter icons on dark cards → real app logos, Zluri design system (cream cards,
    Satoshi, status chips), built as native AE layers.
  - VO lines generated on different days differed by 4–6 dB → `zps.py build` now level-matches them.

- 2026-12-03 (Account Review, the user's hand edit of Save-13 → approved as v1). They changed three things and
  nothing else (VO phrase cuts, speeds, shot order and the opening stayed as built):
  - **Camera at page-changing clicks**: hard camera cuts → eased pull-outs (0.7 s and 1.0 s, starting on the cut)
    or a pull-out that lands on the click. See "The footage cuts, the camera never jumps". In a second pass they
    eased the remaining two (Next 2, Create) and moved the pull-outs to start 3–6 frames before the cut; asked
    which is the default, they chose "start just before the cut". All four chip highlights got stroke 8.
  - **Highlights**: exact fit, element's corner radius, working two-colour gradient, thinner/faster on chips, one
    at a time, sized to what the VO is about. See "Highlights".
  - **Freeze frames**: they re-picked two held frames a few frames earlier (Insights wide, External checked).
    When a shot is a freeze, step through the neighbouring frames and hold the cleanest one (cursor settled, no
    half-drawn hover or tooltip state) rather than the first frame that works.
  - Taste, in one line: precision over approximation. Boxes land exactly on edges, the camera always eases, and
    nothing decorative competes with the one thing the narration is pointing at.

## Custom scenes (problem statements, concept animations)

When the script's opening is a problem statement with no footage, build a designed scene over the dimmed window
(`P.qcard('', t_in, t_out)` gives the dim + blur without text; `P.overlay(name, scene.jsx, t_in)` puts the scene on it):

- Design it with the Zluri design system (`/zluri-design-system`): cream cards, Satoshi, linen borders, status chips,
  ease-out moves, no bounces. Never invent people's names; use neutral bars for text.
- **Real app logos**: take them from the product in the user's Chrome (browser-harness) or a logo source such as
  svgl.app, as SVG; rasterise to 512px PNGs for AE. Never letter placeholders.
- Every beat sits on a word of the VO (`vo_words.json`): cards land on "one by one", checks on "all at once",
  chips on the word they name.
- Prototype the layout in HTML if that is quicker (`html_anim_render.py --still` gives stills over a frame of the
  background), but **deliver it as a scene `.jsx` that builds native AE layers**:
  `reference/example-account-review/opening_scene.jsx` is the pattern (one precomp per card, shape/text/logo layers,
  keyframes eased like the CSS curve). The user can then change any word, colour or timing in AE.

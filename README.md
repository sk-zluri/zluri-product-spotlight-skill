# Zluri Product Spotlight skill

A Claude Code skill that makes a Zluri **Product Spotlight** video end to end: a branded After Effects
screen-recording explainer (about 90–120 s, 4K) built from the brand template, with a cursor-led edit, "Amanda"
voice-over, music cut to length, subtitles and an independent motion review.

## Install

The skill is used from this folder. Link it into Claude Code's skills folder once (PowerShell):

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\zluri-product-spotlight" -Target "D:\Zluri Files\Skills\zluri-product-spotlight"
```

Then start Claude Code in the new video's folder and run `/zluri-product-spotlight <script tab title>`.

Needs: After Effects 2026 (running), Python 3 with `opencv-python`, `numpy`, `Pillow`, `openai-whisper`, ffmpeg on
PATH, Chrome with the `browser-harness` skill (script doc and ElevenLabs), the Satoshi font.

## What is where

| Path | What |
|---|---|
| `SKILL.md` | The workflow the agent follows, phase by phase. |
| `reference/editing-rules.md` | The editing rules, taken from the user's reviews and hand edits. The most important file. |
| `reference/template-and-pipeline.md` | Template layer map, tools, music, gotchas. |
| `reference/script-and-vo.md` | Reading the script doc; ElevenLabs settings. |
| `reference/review-brief.md` | Brief for the fresh-context reviewer. |
| `reference/example-custom-bi-dashboards/` | The approved Oct 2026 edit as code. |
| `reference/example-account-review/` | The Dec 2026 edit: phrase-paced VO, cuts on clicks, a custom opening scene as native AE layers. |
| `scripts/` | `zps.py` (project CLI), `zps_plan.py` (planning library), the AE `.jsx` builders, analysis tools. |
| `template/` | The AE brand template, music and logos. |

## Rules that never change

- Everything is built inside the AE project as editable layers. No baked clips.
- The agent's renders are decimal versions (`v0.1`, `v0.2`, …). Only a render the user approved gets a whole
  number (`zps.py approve`), and revisions after that are `v1.1`, `v1.2`, …
- Saves are incremental; `Save-1` and any save the user edited are never overwritten.
- Each lesson from a user review goes into `reference/editing-rules.md`, then gets committed and pushed.

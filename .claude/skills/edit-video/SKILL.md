---
name: edit-video
description: Orchestrator. Use when the creator says "edit this video" or hands over raw footage. Runs the full pipeline end to end, from intake to review, then export after approval.
---
# Edit video (orchestrator)

Run every step in order. Each step has its own skill: read it and follow it. Don't skip steps unless the preset or the creator says so.

1. **intake**: create `projects/<date>-<slug>/project.md`, locate footage, pick preset
2. **rough-cut**: transcribe with WhisperX, build EDL, render `rough_cut.mp4`
3. **audio-polish**, plus **audio-enhance** first if you hear buzz, hiss or room noise
4. **color-grade**: per preset
5. **graphics-plan**, then **graphics-build**: plan first, build second, QA each graphic
6. **captions**: per preset (overlay .mov for CapCut, or burned in)
7. **sfx**: on every graphic, transition and caption pop, per preset rules
8. **music**: bed under the voice, ducked
9. **review**: STOP. Deliver the draft (`capcut-handoff` if CapCut, else a preview mp4) and wait for notes
10. Apply revisions. After each note, update the relevant skill or preset (see `bake-in`)
11. **export**: only after approval. Then offer **shorts** and **thumbnails**

Keep `project.md` updated with what you did at each step (paths, decisions), so a new session can pick up where you left off.

Work through all of it without asking questions the preset already answers. Report at the end: what you made, where it is, and anything you weren't sure about.

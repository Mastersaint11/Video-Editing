---
name: bake-in
description: After a video the creator is happy with, or after any revision round, reverse-engineer what changed and write it into the presets and skills so the next video comes out right the first time.
---
# Bake in
The creator's key prompt (from the source course): *"Go over this entire conversation and build everything into the preset. Reverse-engineer what we have on the timeline, and update our skills so it would have come out like that first try on our next video."*

Do exactly that:
1. List every note, revision and manual fix from this project (conversation + project.md).
2. For each one, decide: **preset** (taste: style, colors, fonts, frequency, levels) or **skill** (process: how to cut, what to check, tooling fixes)?
3. Edit those files with concrete, testable rules ("captions y=0.80, never over full-screen graphics"), not vague ones ("make captions better").
4. Add a line to the preset's **Changelog** with the date and project.
5. Commit and push: `git add -A && git commit -m "bake-in: <project>" && git push`.

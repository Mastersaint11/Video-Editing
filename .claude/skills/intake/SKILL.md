---
name: intake
description: Start a new video project. Finds the raw footage, creates the project folder and project.md, and picks the preset.
---
# Intake

1. Find the footage. The creator gives a path, a folder, or says something like "the newest file in Downloads". If it's vague, look (`ls -t ~/Downloads | head`, or the folder named). Never ask them to drag big files into chat.
2. Probe each file: `ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact <file>`. Note resolution, fps, duration and audio.
3. Create `projects/<YYYY-MM-DD>-<slug>/project.md` from `projects/_template/project.md`. Media goes in `projects/<...>/media/`, `renders/` and `handoff/`; these are git-ignored. Store the original footage paths; don't copy huge files unless needed.
4. Pick the preset: long-form → `default-youtube`, vertical/short → `shorts-punchy`, unless the creator names another. Write it in project.md.
5. Multiple clips: list them in recording order (file time or name). The rough cut treats them as one continuous take list.

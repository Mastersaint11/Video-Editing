---
name: rough-cut
description: Cut the A-roll. Transcribes with WhisperX (word-level timestamps), keeps the best take of every line, removes retakes, ums, false starts and silences, and renders the rough cut.
---
# Rough cut

## Steps
1. Transcribe each clip:
   `python3 scripts/transcribe.py <clip> projects/<p>/cache/<clip-name>/`
   This gives `words.json` (indexed words) and `transcript.txt` (sentences with `#first-#last` word indices).
   On CPU (no GPU), use `--model small.en` for anything over ~10 min (55 min takes ~10 min on 4 cores). If WhisperX errors about `punkt_tab`, run `scripts/check_setup.sh` for the fix.
   For several clips, concatenate them first with ffmpeg concat, then transcribe once.
2. Read `transcript.txt` top to bottom and work out the script the creator *meant* to say.
3. Write `projects/<p>/edl.json`, a list of kept word ranges in order:
   `[{"from_word": 0, "to_word": 41, "note": "intro, take 3"}, ...]`
4. Render: `python3 scripts/cut.py <clip> edl.json words.json projects/<p>/renders/rough_cut.mp4`
   This also writes `rough_cut.words.json` (timestamps on the new timeline), used by captions, graphics, SFX and shorts.

## Cutting rules (refine these from the creator's corrections)
- **Repeated line = keep the LAST complete take.** Creators restart a sentence when they flub it. Watch for a sentence that starts the same way twice ("So by this point… So by this point in time…"): drop the earlier one completely, including the partial words.
- Drop filler-only words when they stand alone between phrases: um, uh, er, "like" used as filler, "you know" as filler. Keep them if removing them changes the meaning.
- Drop false starts (a sentence abandoned partway), stray "okay let me redo that", off-script chatter, and anything said to the camera operator.
- Silences: `cut.py` removes internal gaps over `--max-gap` (default 0.35 s) and pads words by 0.06 s. Snappier preset → `--max-gap 0.25`. More relaxed → 0.5.
- Never cut mid-word. Use word indices, not guessed seconds.
- If a line is wrong but there's no retake, keep it and flag it in project.md.

## After the creator fixes the cut by hand
Compare their version to `edl.json` (ask them to describe the fix, or diff a re-export) and add the pattern to the rules above.

# Project: James interview
- Date: 2026-12-04
- Preset: default-youtube
- Footage (originals, not in git):
  - Frame.io share https://f.io/80QjDPZb (James interview.mp4, original 1280x720 387 MB)
  - Working copy: /home/user/media/james-interview/james_interview.mp4 (HLS 720p pull; Frame.io Download button doesn't work headless)
- Specs: 1280x720 @ 29.97, 54:41
- Status: **rough-cut** (intake | rough-cut | polish | grade | graphics | captions | sfx | music | REVIEW | export | done

## Decisions / log
- Preset: default-youtube for long-form + shorts-punchy for clips. Deliverables: **clips only** (Shorts/Reels). Long-form YT video is already done by the creator. Style: waiting for Instagram reference Reels -> new preset via style-sampling.
- Transcribing with WhisperX small.en on CPU (4 cores, no GPU in cloud session).

## Revision notes from the creator
- 

## Outputs
- Rough cut: renders/rough_cut.mp4
- Handoff: handoff/
- Final: ~/Downloads/
- Shorts: 
- Thumbnails: 

## Clip 01: "$0 to $647K in 5 weeks" (v1 delivered)
- EDL: clip01_edl.json (words 7342-7535, 35.3 s). Style: ig-clean-authority.
- Vertical: scripts/podcast_vertical.py (split = host top / James bottom; full = face crop).
- Graphics: g01 question card 0-2.75 s (also covers the source's blurred "Part 8" chapter card), g02 $647K 7.4-11.4 s, g03 "12-15 calls per day" 19.7-23.4 s (covers the source's own green callout, which the crop cut in half).
- Lessons: **the source is the finished YT edit**; it has chapter cards (blurred bg + "Part N") and green callouts. Check every clip for them and cover them with our own cards.

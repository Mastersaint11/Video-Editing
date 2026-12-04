---
name: higgsfield
description: Use Higgsfield (connected MCP, Team plan, paid credits) for the AI-heavy parts of an edit - subject cut-outs (text behind subject, silhouettes), AI upscaling of low-res footage, AI reframing, B-roll and image generation, sound effects, virality scoring of finished clips. Read before spending credits.
---
# Higgsfield

Higgsfield is connected as an MCP server (`mcp__Higgsfield__*`). It costs **credits** (check with `balance`). Local tools (ffmpeg, scripts/) are free; use Higgsfield only where it clearly beats them.

## Upload → use → download
1. `media_upload` (filename) → returns an upload_url → `curl -X PUT -T <file> "<upload_url>"` → `media_confirm`. You get a `media_id`.
   Upload **trimmed clips** (e.g. one 30–45 s short), never the whole raw interview.
2. Call the tool with the media_id. Long jobs: `jobs_wait` (timeout ≤ 15 s per call, repeat).
3. Download the result URL with curl into `projects/<p>/cache/hf/` and log the job id and credits in project.md.

## When to use what
| Need | Tool | Notes |
|------|------|-------|
| Text **behind** the person, silhouette cut-aways (`ig-kinetic-editorial`) | `remove_background` (media_type video) | Gives the subject alone. Composite: background → text/graphic → subject on top |
| Source is low-res (e.g. 720p cropped to 9:16 is only ~405 px wide) | `upscale_video` | Upscale the vertical crop before captions. Always estimate cost first |
| Make 16:9 vertical *without cropping* (two people, wide shots) | `reframe` (aspect 9:16) | AI fills the new edges. Max 60 s; `get_cost=true` first |
| B-roll the creator doesn't have | `generate_video` / `generate_image` | Only when asked or the preset calls for it. Keep it realistic and on-topic |
| Thumbnail backgrounds/elements | `generate_image`, `remove_background` (image), `upscale_image` | Face cut-outs for thumbnails |
| SFX not in the library | `search_sound_effects` → `download_sound_effect` | Save to assets/sfx and describe in its README |
| Which clips will perform | `virality_predictor` (create) | Run on finished shorts. Use the scores to rank, and report hook strength and retention risk to the creator |

## Rules
- **Always estimate first** (`get_cost=true` or the `estimate_*_cost` tools). Tell the creator the total when one step costs more than ~100 credits, or a batch more than ~300.
- Prefer one test clip, get approval, then batch.
- Never upload anything the creator hasn't cleared for a third party (private or client footage). Ask once per project, note the answer in project.md.
- Generated content: no real people's likeness except the creator/guest in their own footage.

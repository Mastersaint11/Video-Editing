---
name: color-grade
description: Apply the preset's color grade (LUT at an intensity plus saturation/contrast).
---
# Color grade
`scripts/grade.sh <in> <out> <lut.cube|none> <intensity> <saturation> <contrast>`, with values from the preset's **color** section.
- LUTs live in `assets/luts/` (.cube). The video creator's own grade: "autumn" LUT at 80% intensity, saturation 120%.
- Check one frame before and after (`-ss 10 -frames:v 1`). Skin should look natural; if faces go orange, lower the intensity.
- In the CapCut workflow you can also leave color to CapCut: write the LUT name and values in the handoff notes instead.

#!/usr/bin/env bash
# Checks every dependency the video editor needs and prints how to install what's missing.
# Usage: scripts/check_setup.sh
ok=0; miss=0
check() { # name, command, install hint
  if command -v "$2" >/dev/null 2>&1; then printf "  ✅ %-12s %s\n" "$1" "$(command -v "$2")"; ok=$((ok+1))
  else printf "  ❌ %-12s install: %s\n" "$1" "$3"; miss=$((miss+1)); fi
}
os="$(uname -s)"
if [ "$os" = "Darwin" ]; then pm="brew install"; else pm="(winget/apt) install"; fi
echo "Video editor setup check ($os)"
[ "$os" = "Darwin" ] && check homebrew brew '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
check ffmpeg   ffmpeg  "$pm ffmpeg"
check ffprobe  ffprobe "comes with ffmpeg"
check python3  python3 "$pm python"
check uv       uv      "$pm uv   (or: pip install uv)"
check git      git     "$pm git"
check node     node    "$pm node"
check yt-dlp   yt-dlp  "uv tool install yt-dlp   (or: pip install yt-dlp)"
check whisperx whisperx "uv tool install whisperx  (or: pip install whisperx)"
# WhisperX word alignment needs NLTK punkt_tab data
if ls ~/nltk_data/tokenizers/punkt_tab >/dev/null 2>&1 || ls /usr/share/nltk_data/tokenizers/punkt_tab >/dev/null 2>&1; then echo "  ✅ nltk punkt_tab"
else echo "  ❌ nltk punkt_tab  install: mkdir -p ~/nltk_data/tokenizers && curl -L https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip -o /tmp/p.zip && python3 -m zipfile -e /tmp/p.zip ~/nltk_data/tokenizers/"; miss=$((miss+1)); fi
if python3 -c "import numpy" 2>/dev/null; then echo "  ✅ numpy"; else echo "  ❌ numpy        install: pip install numpy"; miss=$((miss+1)); fi
if node -e "require('playwright')" 2>/dev/null; then echo "  ✅ playwright (thumbnails)"; else echo "  ⚠️  playwright   install: npm i -g playwright && npx playwright install chromium"; fi
if command -v hyperframes >/dev/null 2>&1 || [ -d .claude/skills/hyperframes ]; then echo "  ✅ hyperframes"; else echo "  ⚠️  hyperframes  see graphics-build skill (install project-scoped)"; fi
echo "$ok found, $miss missing"
[ "$miss" -eq 0 ]

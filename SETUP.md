# Setup

1. In the repo `kavya-sree-9/kavya-sree-9`, copy these into the root, keeping the folders:
   `README.md`, `assets/` (11 SVGs), `.github/workflows/github-snake.yml`
2. Commit and push to `main`.
3. Settings → Actions → General → Workflow permissions → **Read and write permissions**.
4. Actions → "Generate Snake Animation" → **Run workflow** once (creates the `output` branch the snake loads from).
5. Delete the old `banner*.svg`, `lanyard.svg`, `stats.svg`, `langs.svg`, `trophies.svg`, `profile-card.svg` from the repo root if you no longer use them.

Notes
- GitHub strips CSS/JS from READMEs, so each panel is an SVG image. To change text, edit `build.py` and re-run `python3 build.py`.
- Stats, languages and streak cards come from public services and can be briefly rate-limited.
- Project cards are not linked yet; add public URLs only for work you are allowed to share.

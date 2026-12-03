# Setup (replace everything — do not mix with older versions)

1. In the repo `kavya-sree-9/kavya-sree-9`, DELETE the old profile files: old `README.md`, `banner*.svg`, `lanyard.svg`, `stats.svg`, `langs.svg`, `trophies.svg`, `profile-card.svg`, old `assets/`, and every old file in `.github/workflows/` (including the GitStats one).
2. Copy in from this folder: `README.md`, `assets/`, `scripts/`, `.github/workflows/` (2 files). Optional: `build.py`, `src/`, `reference.png` (only needed to regenerate the images).
3. Commit and push to `main`.
4. Settings -> Actions -> General -> Workflow permissions -> **Read and write permissions**.
5. Actions tab -> run **Generate Snake Animation** and **Update profile stats** once each; wait for green ticks.
6. Hard-refresh your profile (Ctrl+F5).

Why the sidebar was cut off: older READMEs forced the sidebar image to a fixed height (985px) but the sidebar is now 1102px tall. The new README has no fixed heights — the whole top section is one image (`assets/profile.svg`).

Edit text/layout: change `build.py`, run `python3 build.py`, commit `assets/`.
Hide/show languages: edit `GH_HIDE_LANGS` in `.github/workflows/profile-stats.yml`.

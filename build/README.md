# Build

- **Build everything:** from the repo root run `python3 build/build.py`. First run creates `build/.venv` and installs `markdown`; if that fails a built-in converter is used.
- **Outputs:** `dist/kaamchor-protocol.html` (single self-contained file), `dist/kaamchor-protocol.pdf`, `dist/kaamchor-protocol-poster.html` and `.pdf`.
- **HTML only:** `python3 build/build.py --no-pdf`.
- **Regenerate the PDFs:** rerun the build; it prints both HTML files with headless Google Chrome (`/Applications/Google Chrome.app`, or set `KP_CHROME=/path/to/chrome`). No Chrome means a warning and no PDF.
- **Version and date** come from the first `## ` heading of `CHANGELOG.md` (e.g. `## v0.2 — 2027-01-15`).
- **Add a diagram:** save `build/diagrams/<name>.svg` (viewBox, `currentColor`, no external fonts), then put `<!-- diagram: <name> -->` on its own line in any source file. Register a figure number and caption in `DIAGRAMS` in `build.py`.
- **Default positions:** `stack` after B1's first paragraph, `two-paths` at the top of B3, `tier-ladder` at the top of B4, unless a marker places them.
- **Poster layout** lives in `build/poster.html`; the build fills its `{{PLACEHOLDERS}}` from A0 (first sentence), A4 (values) and A5 (principles).
- **Deep links:** each file is `#<lowercased-file-stem>` (e.g. `#a5-principles`); principles are `#p1` to `#p8`.

# MebliBook video guides
Shot from the built app, frame by frame (no screen recording), Ukrainian only.
1. Serve a clone of `meblibook` (or `meblibook-src/dist/site`) on :8765, `docs/` on :8766, the fixed build with «Докупити» on :8767.
2. `npm i @fontsource/caveat` into `fn/`, put `off-1.png` (client PDF, page 1) next to the scripts.
3. `node guide.mjs <id>` films one guide into `g_<id>/`; `FAST=1` is a quick dry run into `t_<id>/`. `python3 gcomp.py <id>` makes `g_<id>/tmp.mp4` (1080×1920).
4. For the site: 720×1280, no sound, poster at 1.55 s, to `docs/img/mebli/video/`; lengths go to `gen/guides.json`.
Steps and texts: `guides.mjs`. Overview film: `cap.mjs` + `art.mjs` + `comp.py`.
Retake when the app changes. `buy` shows the price ($79, first 20 licences): retake at $99. In `key` the «куплено назавжди» line is put on the page by the script.

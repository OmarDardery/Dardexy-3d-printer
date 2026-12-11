# 3D scroll build manual (work in progress)

Standalone page `site/manual/`, built with `npm run manual` (from `viewer/`). It does not touch the site pages or nav.

- `gen_<part>.py` writes `data/<part>.json` (scenes + objects with poses and timed `acts`). Done: `frame`, `z` (needs `cad/z_axis.py`; exports the printed-part STLs to `_assets/`, which is gitignored). Planned: toolhead, gantry (blocked on the ZeroG manual), board.
- `build_manual.py` merges the parts into `site/manual/index.html`; `manual.js` (three.js) loops each step by itself (pause and scrubber under the canvas, space toggles); scrolling only picks the step. `REPEATS` in `build_manual.py` folds identical steps (same fasteners, checked at build) into one step with a "Repeat ×N" line; the other spots pulse as ghosts.
- Hardware (2020 profile, SHCS screws, T-nuts, brackets) is generated in code; printed parts will come from `stl/`.
- Scene text, fasteners and checks come from `BUILD_KIT.md` / `PARTS_LIST.md`. Fastener counts per scene are shown on the card.

Frame hardware (confirmed by omar): each corner bracket takes 2 × M5×8 + 2 T-nuts (14 brackets, 28 screws); the two top-rear X/Y joints are tapped-end with 1 × M5×30. Added to `PARTS_LIST.md`.

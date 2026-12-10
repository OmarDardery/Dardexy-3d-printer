# 3D scroll build manual (work in progress)

Standalone page `site/manual/`, built with `npm run manual` (from `viewer/`). It does not touch the site pages or nav.

- `gen_<part>.py` writes `data/<part>.json` (scenes + objects with poses and timed `acts`). Done: `frame`. Planned: gantry, z, board, toolhead.
- `build_manual.py` merges the parts into `site/manual/index.html`; `manual.js` (three.js) turns scroll position into poses (pure function, so scrolling back reverses the assembly).
- Hardware (2020 profile, SHCS screws, T-nuts, brackets) is generated in code; printed parts will come from `stl/`.
- Scene text, fasteners and checks come from `BUILD_KIT.md` / `PARTS_LIST.md`. Fastener counts per scene are shown on the card.

Frame assumptions to confirm with omar: corner brackets take 2 × M5×8 + 2 T-nuts each (14 brackets, 28 screws); the two top-rear X/Y joints are tapped-end with 1 × M5×30 (length assumed). None of this is in `PARTS_LIST.md` yet.

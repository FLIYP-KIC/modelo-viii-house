# Session: S13 step 3, the exterior looks and lights

## Identity

- Date/time/timezone: 2026-11-17, from about 14:30 AST (UTC−4), the same session as S13 steps 1–2.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5); Unreal 5.8.4 with the owner pasting each `py` line.
- Human request and authorized scope: the owner answered "Start step 3" and then decided six looks one at a time
  (D041), including a texture download ("Download a texture", then "D, Concrete 034").
- Branch: `agent/claude-s13-exterior-2026-11-17` (draft PR #23), worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Files/claims owned: `unreal/ModelVIII/Content` (main checkout), claimed in WORK_IN_PROGRESS.md for this step.

## Changes

- **The owner's decisions (D041):**

| # | Look | Owner's answer |
| --- | --- | --- |
| 1 | Polished concrete (carport, storage closet): a no-download smooth grey, or a downloaded texture | **Download a texture**; then, of four ambientCG previews (048, 047 A, 016, 034), **D, Concrete 034** |
| 2 | The exposed-concrete panel: keep the formed look, or smoother and lighter | **Smoother and lighter** |
| 3 | The facade tile (RFI-008): 60 × 120 cm light grey, keep 30 × 60 beige, or dark charcoal | **60 × 120 cm light grey** |
| 4 | The roof coating: white reflective, or keep light grey | **White reflective** |
| 5 | The garage door: dark tint and black frame, dark tint and bronze frame, or clear | **Dark tint, black frame** |
| 6 | The five exterior lights: as inside (1,100 / 450 lm), or softer (800 / 300 lm) | **Match the inside** |

- **The download (TOOLING_SECURITY.md):** the four candidates' 512 px previews into
  `~/Tools/quarantine/2026-11-17-s13-ambientcg-previews/`; then only `Concrete034_2K-JPG.zip` into
  `~/Tools/quarantine/2026-11-17-s13-ambientcg/` (10,598,720 bytes, as the API states; SHA-256 recorded); only the colour
  and DirectX normal maps extracted (2048 × 1024 JPEGs); `scan_quarantine.py` clean (the 3 "binaries" are the two maps
  and the zip). Registered in ASSET_SOURCES.md and the TOOLING_SECURITY register; record
  `evidence/lookdev/2026-11-17-s13-texture-downloads.json`. Its linear mean, 0.482 grey, measured with Pillow.
- **`unreal/lookdev/materials.json`:** the texture set `Concrete034` (`covers_m` 1.1, `aspect` 0.5); `TextureAspect` in
  the opaque parameters; `MI_Concrete_Polished`, `MI_Concrete_Exposed`, `MI_FacadeTile_Proposed` and
  `MI_Roof_Waterproofing` rewritten; two room variants for the garage door, `MI_Glass_Tinted_GarageDoor` and
  `MI_Aluminium_Black_GarageDoor`, with their `object_overrides`. All stay `proposed` until step 4's approval.
- **`scripts/unreal/lookdev_graph.py`, `lookdev_build.py`:** the texture's V repeat is `TextureScale_m × TextureAspect`;
  the build fills `TextureAspect` from a texture set's `aspect`.
- **`unreal/lighting/lighting.json`:** E1-034, E1-035, E1-036, E1-024 (ceiling, 1,100 lm) and E1-037 (wall, 450 lm);
  `test_lighting.py` now requires every E-1 fixture to be lit.
- **`unreal/lookdev/views.json`:** four more `s13` spots (the carport floor, the garage door, the roof from above, the
  storage closet).

## Evidence

- To follow: the Unreal runs and pictures (`evidence/unreal/2026-11-17-s13-looks/`).

## Validation

- `test_lookdev_data.py`, `test_lookdev_graph.py`, `test_lighting.py`: OK; `check_project.py`: PASS.
- Code review (a read-only code-reviewer agent): no blocking defect; the UV axes, the build's fill, the roof's flat
  colour, the tile grid (in metres, independent of the photo), the variants' overrides and the outdoor fixtures'
  placement confirmed. One latent case fixed: with grain rotation (`M_Arch_Wood`) a non-square photo would have had its
  repeats swapped; the metres are now turned before the division (no wood set is non-square today).
- To follow: `lookdev_build.py`, `lookdev_assign.py --apply/--check`, `lighting_place.py`, `verify_house.py`, pictures.

## Open questions

- RFI-007 (fixture types) and RFI-008 (the facade tile) stay open; the looks are provisional until the owner approves
  the stills.

## Next action

In Unreal: build the materials, apply and check them, place the lights, the house check and the pictures; then the
owner's look at them (step 4).

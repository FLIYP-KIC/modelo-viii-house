# Changelog

## 2026-10-30 — PIPE-001 Blender-side FBX export

- Added a spec-driven, non-saving FBX export (`scripts/run_fbx_export.py`, `scripts/fbx_export.py`) that converts curve fixtures to mesh in memory, adds a 1 m reference and re-reads the written FBX.
- Exported the ground-floor powder room, ground slab and 1 m cube to `exports/pipe001-powder-room/` with a full export record. 10 checks passed: 100 cm unit factor, cube = 100 cm, all objects present, 30 meshes round-trip within 1 mm, master unchanged.
- No Unreal import yet; no geometry or model file changed.

## 2026-10-30 — publication verification

- Published the initial project and verified private visibility and matching local/remote main commits.
- Recorded the account's branch-protection limitation: CI checks and PR update rules exist, but a server-enforced merge gate is unavailable under the currently observed private-repository capability.
- Added remote verification commands so the next agent can check the current head and its CI result. No model files changed.

## 2026-10-30 — repository bootstrap

- Collected original drawings, editable reviewed v2 house, staged tour, video and previews into a private, portable repository layout.
- Preserved v1 outputs, original authoring snippets and drawing-review evidence with explicit historical labels.
- Added shared agent rules, provider entry files, current status, handoff, decision history, backlog, technical guides, source rights and contribution templates.
- Added standard-library repository checks, asset checksums and a non-mutating Blender audit entry point. GitHub Actions runs repository and PR handoff checks; Blender/Unreal visual review remains a separate step.
- Documented that Unreal setup/import/reimport is still pending. No geometry or visual design was intentionally changed during repository bootstrap.

## 2026-10-29 — reviewed model v2 (prior work)

- Corrected powder and primary toilet orientation; retained shared-bath direction and adjusted placement.
- Added bidet, second primary basin and laundry utility sink; corrected vanities, shower extents and kitchen sink/cooktop details.
- Rechecked slab levels, width and window module counts; regenerated affected floor previews and walkthrough shots.
- Retained door, stair, glazing, area and site-data questions. See archive/review-notes/revision-2-audit.md and evidence/v2/.

## 2026-10-29 — first house and marketing concept (prior work)

- Built a two-storey, four-bedroom, 2.5-bath visualization from the owner-confirmed plans.
- Added editable architectural systems, floor cutaways and a separate staged presentation scene.
- Produced a 60-second 720p concept tour with original synthesized music and room labels. Source frames were rendered at 6 fps and interpolated to 24 fps; this is not native 24 fps footage.

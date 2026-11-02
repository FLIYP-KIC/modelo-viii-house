# Session: plan S06b, engineer-sheet elements in v3

## Identity

- Date/time/timezone: 2026-11-01, night, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS ran in the background for the build, the audits, ray-cast placement and the close-up renders. The owner's open Blender session was not used.
- Human request and authorized scope: the owner chose "Start S06b" after S06a. The scope is to place the 169 tabulated E, P, M and A-2 elements in v3, with a ±5 cm position check.
- Branch and starting commit: `agent/claude-s06b-elements-2026-11-01`, cut from `agent/claude-s06a-v3-corrections-2026-11-01` at `04d731c` (PR #8). CI was green on PR #7 and #8 before starting.
- Files/claims owned: v3 was rebuilt by script in the same continuous session that built it in S06a. No other worker was active, and WORK_IN_PROGRESS.md lists no claims; no claim row was added this time. v2 was read only, and its SHA-256 `56ac8340…` is unchanged.

## Changes

- **New script:** `scripts/place_elements.py`, imported by `scripts/build_v3.py` as a new build step after the S06a corrections.
  - It creates one generic housing per table row, in four new collections:
    - `12 Lighting fixtures - E-sheets`;
    - `13 Plumbing - visible`;
    - `14 Electrical devices - E-sheets`;
    - `15 Mechanical - M-1 generic units`.
  - Surfaces are found from the geometry:
    - walls: the nearest wall piece at the item's height, on its long face;
    - ceilings: a ray cast upward;
    - floors and grade: a ray cast downward;
    - roof: a ray cast downward, inside the parapets.
  - Each object stores `element_id`, `element_type`, `label`, `drawn_xy_m`, `position_axes`, `mount_note` and any slide or shift.
  - Lights carry empty `ies_profile`, `lumens` and `cct` for S14.
  - A `proposed` solar water heater is added (RFI-010 default).
- **`scripts/build_v3.py`:** a new step `fix_porch_canopy` (F-23) and `fix_engineer_elements`; the record lists `elements_placed`.
- **`scripts/room_audit.py`:** a new measure, `element_positions`, used by the new check EP-01 (±5 cm on each object's checked axes).
- **Spec:** EP-01 and PR-20 (porch canopy) added, for 171 checks in all.
- **Rebuilt:** v3 (`output_sha256` in `evidence/v3/build-v3-record.json`; 249 changes), the review scenes and `assets/previews/house-*-floor-v3.png`.
- **Evidence refreshed:** `evidence/v3/room-audit-v3.json`, `room-audit-v2.json` and `master-audit.json`.
- **Docs:**
  - ACCURACY_FINDINGS.md: the S06b section, with F-23, the placement rules, the moved items and the results;
  - RFI-003 (canopy height provisional); BACKLOG;
  - MODEL_REFERENCE, VALIDATION, the README file table;
  - project.json stage;
  - the plan tracker, its change log and the phase-1 result;
  - STATUS, HANDOFF, CHANGELOG; the manifest.

## Evidence

- **Placement trials:** three trial builds into `work/` found problems that were fixed before the final build.
  - The porch light had no ceiling above it. That is how F-23 was found: A-2 draws a low roof there, drained by A2-015, and A-3's left corner option draws a band over the open porch at 8'-1"–9'-7".
  - The first wall search only accepted walls whose span covered the symbol. Items drawn over glazing or just past a wall end then landed on far walls.
  - The step drain landed on the main roof. It is now limited to the low roof.
- **Wall-rule replacement:** the nearest wall piece at the item's height, on its long face, clamped to fit. Any clamp over 5 cm is recorded, and that axis is dropped from the check.
- **Code-reviewer pass:** it confirmed the rotations, wall flushness and heights, and that a fresh build matches the evidence. It found five problems, all fixed before the final build:
  - roof items tested at their centre only, so some overlapped the front frame, the entry-bay cap, a sill wall or each other (a drain inside an A/C unit drawn at the same spot);
  - side-by-side devices stacked on one point;
  - EP-01 had no bound on offsets and did not catch duplicate IDs;
  - one sconce clipped the master WC wall, and another overlapped the shared-bath mirror;
  - the docs gave a wall-light height that did not match the code.

  The fixes:
  - footprint casts restricted to the roof finish (or the porch canopy), plus roof occupancy;
  - ganging along the wall;
  - EP-01 bounded at 0.9 m, with unique IDs and a recorded reason for any unchecked axis;
  - sconces 0.20 m wide at 2.2 m.
- **Final placement:** all 169 elements are placed.
  - 162 are checked on x, y or both and are within 5 cm.
  - 7 moved to fit and have no checked axis: E1-033, E1-070, E1-084, E1-087, E1-095, E1-098 and A2-015. Each is explained in ACCURACY_FINDINGS.md.
  - 5 roof items moved on one axis to clear the front frame, the cap, a parapet or a drain, and stay checked on their other axis.
  - 7 pairs of side-by-side devices are ganged within 4.1 cm of their drawn spot.
- **Visual review:** Workbench close-ups rendered from the final v3:
  - the roof (units, drains, vents, solar heater);
  - the porch (canopy and light);
  - the living room (A/C head, lights, plates);
  - the laundry (water heater, shelf, outlets);
  - the plan-view roof.

  These are review aids, not committed evidence.

## Validation

- `python3 scripts/run_build_v3.py --force --previews assets/previews`: BUILT, 249 changes, 170 element objects; the v2 hash is unchanged; no `.blend1` was written.
- `python3 scripts/run_room_audit.py --output evidence/v3/room-audit-v3.json`: RAN, {'ok': 169, 'missing': 1, 'wrong': 1}. EP-01 is ok.
- `python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v2.blend --output evidence/v3/room-audit-v2.json`: RAN, {'ok': 123, 'wrong': 27, 'missing': 21}.
- `python3 scripts/run_blender_audit.py --model assets/models/Modelo-VIII-reviewed-v3.blend --output evidence/v3/master-audit.json`: PASSED, 25.
- Against the S06a v3 report: 11 presence checks newly ok, and no row changed status or value.
- `ruff`, `check_project.py`, the tests and the continuity check: see the final run before commit.
- **Not done:**
  - E-3 mounting heights;
  - real fixture products (RFI-007, S14);
  - UVs (S07);
  - the tour-scene staging re-check;
  - an Unreal re-export.

## Open questions

- **Proposed heights:** all heights not on the sheets are `proposed`, pending the E-3 notes.
- **F-23:** the canopy's thickness is provisional and comes under RFI-003.
- **Solar heater:** the size and position are `proposed` until RFI-010 is answered.
- **A/C:** the six M-1 units are generic; RFI-012 asks about the circuits.
- **Stack:** PR #1–#8 are unmerged.

## Next action

S07, the export-readiness pass on v3, scripted as a further build stage:

- stable mesh-data names;
- UVs at 1 UV unit = 1 m;
- normals and walls under 10 cm;
- the material map;
- an FBX against USD test.

S02 waits on PR #1 being merged.

# Session: stair fixes from the owner's walkthrough (F-24…F-26, D024)

## Identity

- **Date/time/timezone:** 2026-11-04, about 15:00–23:45 AST. Unreal's reports, the log and the archive name use UTC, so they read 2026-11-05 (01:49–03:28 UTC); this record's dates are local.
- **Agent/tool:** Claude Code (Claude Opus 5.5), Blender 5.2.3 LTS headless, Unreal Editor 5.8.4 (owner-run Python lines).
- **Human request and authorized scope:**
  - Before S11, the owner reported two problems seen on the walkthroughs:
    - "an obstructed piece" on the stair landing before the second flight;
    - "an opening" on the left at the top of the second flight.
  - They asked: "Can you go and look at these". After the investigation (three errors, all from v2), the owner answered "Yes, fix all three".
  - Fixes follow `docs/UPDATE_RUNBOOK.md`. The owner pastes the Unreal lines.
- **Branch and starting commit:** `agent/claude-stair-fixes-2026-11-04`, stacked on the S10 branch at `c6fc827`; S10's PR is not merged yet.
- **Files/claims owned:** claimed in WORK_IN_PROGRESS.md for this session, and released at its end (the table is back to "None"):
  - the v3 and v3.1 masters;
  - the FBX exports;
  - the Unreal project (groups 06, 07, 08 and 14).

## Changes

- **`scripts/build_v3.py`:**
  - **`fix_closet_side_wall` (F-24):** lowers the storage closet's right wall from 5'-0" to 3'-7", under the landing (A-7 section A).
  - **`fix_stair_closet_wall` (F-25):** adds the missing 3'-2" piece of the stair / walk-in closet wall (A-1, A-7), as `Master closet rear partition | block wall at stair`. It runs before the engineer elements.
  - **`fix_stair_guard` (F-26):** adds `Stair guard wall | between flights`. It runs after the engineer elements and is built by a new `add_prism` helper:
    - a 4" plastered wall from the landing edge to the hall-end rail;
    - its top 3'-0 3/4" above the nosing line;
    - standing on the closet rear wall, which closes the closet from the first flight.
  - **New `require_name` guard:** a new object whose name the source file already uses now stops the build. v2 holds unused objects named `Master closet rear partition | wall.002`–`.005`, and the first trial silently got `wall.008`.
- **Rebuilt both masters:**
  - `assets/models/Modelo-VIII-reviewed-v3.blend` and `-v3.1.blend`;
  - the floor previews;
  - `evidence/v3/build-v3-record.json` (254 changes, 3 more than before);
  - `evidence/v3/export-prep-record.json` (2 more box-projected meshes).
- **Side effect, intended:** the stair 3-way switch E1-098 now sits on the new piece at its drawn spot (x 4.622 m) instead of the end of the 4" piece (RFI-015). No other element moved.
- **Room audit spec** (`evidence/v3/room-expectations.json`): 4 new checks, GF-43, UF-57, UF-58 and UF-59. The `not_checked` stair line now says the guard top is checked.
- **Exports:** all 14 groups were re-exported.
  - Groups to reimport in Unreal: **`['06', '07', '08', '14']`**: 06 (closet wall changed), 07 (wall piece added), 08 (guard added), 14 (E1-098 moved).
  - The house now has 630 meshes.
- **Unreal (owner-run lines, content not in Git):**
  - groups 06, 07, 08 and 14 reimported;
  - mesh rules on the 2 new meshes;
  - look-dev overrides on their 2 new slots.

  `exports/house-v3.1/unreal-import-check.json` is refreshed from the final check. `unreal/archives.json` has the new backup's entry, and `assets/manifest.json` is refreshed.
- **Docs:**
  - ACCURACY_FINDINGS.md: a stair review section;
  - DECISIONS.md: D024;
  - RFI.md: RFI-015 updated, RFI-016 added;
  - STATUS.md, HANDOFF.md (S11 starts from 630/631 slots), CHANGELOG.md;
  - WORK_IN_PROGRESS.md: claimed, then released.

## Evidence

- **Drawings:**
  - A-1 (PDF page 2): the upper floor and its dimension chain 4" + 3'-2" + 6'-6", with the 3'-2" piece in concrete block.
  - A-7 (PDF page 8):
    - the stair plans;
    - section A: the closet wall at 3'-7" to the landing slab, and the guard 3'-0 3/4" above the nosings;
    - section B: the divider rising from the landing.
- **Before/after pictures:** `evidence/v3/stair-review-2026-11-04/*-before-after.jpg`. These are Workbench renders, never saved into a model: left v3 before, right the fixed trial. They show:
  - the landing;
  - the top of the second flight on the left;
  - the second flight's open side;
  - the view from the upper hall.
- **The new checks against v2:** `evidence/v3/stair-review-2026-11-04/room-audit-v2-new-checks.json`.
  - GF-43 is wrong at 5'-0".
  - UF-57, UF-58 and UF-59 report errors, because the objects do not exist in v2.
  - The run exits 1 because of those errors; that is the expected result on v2, not a script failure.
- **Unreal reports:** `evidence/unreal/2026-11-04-stairs/`:
  - `1-reimport-06-07-08-14.json`;
  - `2-mesh-rules-apply.json`;
  - `3-overrides-apply.json`, `4-overrides-check.json`;
  - `5-verify-after.json`;
  - `editor-log-summary.txt`.
- **Guard height:** measured by ray casts on the trial at the nosings of treads 8–14: 0.934 m (3'-0 3/4") above each. At tread 15 the cast hit the existing top rail, 1 cm lower.

## Validation

- **Trial build:** `python3 scripts/run_build_v3.py --output work/stair-fixes/trial-v3.blend`. Compared with the committed record, the only differences were:
  - F-24's change;
  - F-25's and F-26's new objects;
  - E1-098's new position.
- **Real rebuild:**
  - `python3 scripts/run_build_v3.py --force --previews assets/previews`;
  - `python3 scripts/run_build_v3.py --stage export --force`.
- **Room audits:**
  - `python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.blend --output evidence/v3/room-audit-v3.json`, and the same on v3.1.
  - Result: 173 ok, 1 wrong, 1 missing, out of 175, both models (was 169/171).
  - The open items are unchanged: ST-02 (RFI-003) and PR-09 (S16).
  - No earlier row changed status or value.
- **Master audit:** `python3 scripts/run_blender_audit.py --output evidence/v3/master-audit.json` passed 25/25.
- **Export:** `python3 scripts/run_house_export.py` passed 14 groups and 630 meshes.
- **Unreal before-state check:** skipped as redundant. Unreal had not been opened since S10's final check (19/19) and its milestone archive `ModelVIII-20261104T152614Z.zip`, so the before state is that check.
- **Unreal, in the order the owner ran them:**

  | Step | Result |
  | --- | --- |
  | `import_house.py --reimport --only 06 07 08 14` | All 4 groups done, each sub-level on its own. 06: 14 meshes, the side wall changed, nothing added. 07: 116 → 117, added `Master_closet_rear_partition___block_wall_at_stair`. 08: 27 → 28, added `Stair_guard_wall___between_flights` and an imported `Warm_white_plaster` material (45 imported materials now). 14: 93 meshes, E1-098 changed. Nothing removed anywhere |
  | `apply_mesh_rules.py` | 630 meshes, 2 rule changes (complex-as-simple collision on the 2 new meshes), 0 breaking a rule |
  | `lookdev_assign.py --apply` | passed: 630/631 slots, 2 changed (the 2 new meshes' slots), 0 mismatched, no other overrides found |
  | `lookdev_assign.py --check` | passed: 630/631, 0 changed, 0 mismatched |
  | `verify_house.py` | 19/19, 630 mesh actors (654 actors in all) |

- **Editor log:** 0 Python errors, 0 shader errors, 0 "Unable to Check Out" lines, 0 Nanite material lines. The reimport logged nearly-zero normals and bi-normals on 210 meshes that already existed in those groups (doors, closet fronts, electrical devices, stair parts), as S09's reimports did (211 lines). The two new walls and the lowered side wall raised none. IMPORT-002 (S11) covers the normals check.
- **Backup:** `ModelVIII-20261105T032813Z.zip`, 1,376 files, 168.5 MB, made from the main checkout. Only its entry was copied into this branch's `unreal/archives.json`, and the main checkout's copy of that file was restored, so main is clean. `--verify` passed; `--prune` moved nothing.
- **Project checks:** `update_manifest.py`, `check_project.py`, the tests and `ruff` (see the code review section).

## Code review

**First pass**, after the rebuild and before the Unreal lines (no new Unreal scripts were written; the owner ran the existing ones). It found no CRITICAL or HIGH issue in `build_v3.py`'s three fixes, `add_prism`, `require_name` or the step order:

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | MEDIUM | STATUS, HANDOFF and CHANGELOG were not yet updated, and HANDOFF still said 628/629 slots | Updated at the end of the session; HANDOFF now says 630/631 |
| 2 | LOW | RFI-015 still said six symbols | "Six … (five since 2026-11-04)", with E1-098's resolution |
| 3 | LOW | The S06b table's E1-098 row read as current | Marked "Superseded 2026-11-04" |
| 4 | LOW | The guard's landing-end height was given as 2.316 m | 2.315 m, the measured value |
| 5 | LOW | The claim did not name group 14 | Added |
| 6 | LOW | The UF-59 wording did not say what it checks | It checks the guard's top level; the ray casts measured the height above each nosing |

**Pre-commit pass**, over the whole change and every number in the docs, checked against the reports. It found no CRITICAL or HIGH issue. It confirmed that `unreal/archives.json` gained only the new entry, the claim is released, and the v2 master and Unreal content are not in the change.

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | LOW | ACCURACY_FINDINGS' audit results table stopped at S06b (171 checks) | Added the row: 175 checks, 173 ok / 1 wrong / 1 missing |
| 2 | LOW | This record said the ray casts covered treads 8–15, the finding said 8–14 | Both say 8–14, and that the cast at tread 15 hit the top rail |
| 3 | LOW | This pass was marked pending | This table |
| 4 | LOW | `fix_stair_closet_wall` checks the 3'-2" gap but takes y and z from the right-hand piece only | Not changed: v2's two pieces line up (the audits pass), and a script change now would need another full rebuild. Noted for the next build change |
| 5 | LOW | `require_name` checks the object's name, not its mesh data's | Not changed, for the same reason: the export and the Unreal assets are named after objects, and both passed. Noted for the next build change |

## Open questions

- **RFI-016 (new):** are the stair guards solid or railings, and in what finish, with or without a handrail? Defaults until answered:
  - between the flights, a plastered 4" wall;
  - at the hall end, v2's bronze rail;
  - no handrail.
- **RFI-002 (unchanged):** the landing stays a solid block from the floor, so it still fills part of the storage closet, and the stair's soffit and waist stay schematic.
- **Record format:** the build record logs added objects' "after" bounds in their local space. This is an old quirk, present for every `add_box` object since S06a; the world bounds are in this record's evidence.

## Next action

Owner review of this branch's PR (stacked on S10's PR #18; merge #18 first). Then plan session S11, the living/kitchen reference room (LOOK-001), from the state in HANDOFF.md. If the owner walks the stairs again, the RFI-016 defaults (a plastered wall between the flights, the bronze rail at the hall end, no handrail) are the things to look at.

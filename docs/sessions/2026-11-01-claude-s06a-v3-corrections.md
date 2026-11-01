# Session: plan S06a, v3 master with the architectural corrections

## Identity

- Date/time/timezone: 2026-11-01, night, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS ran in the background for the build, the audits and the close-up renders. The Blender MCP was used read-only to inspect v2; the owner's open Blender session was not changed.
- Human request and authorized scope: after S05b the owner chose "Start S06". The scope is the build plan's S06. It was split, under the plan's change rules, into S06a (architectural corrections, this session) and S06b (engineer-sheet elements), so each binary change gets its own review.
- Branch and starting commit: `agent/claude-s06a-v3-corrections-2026-11-01`, cut from `agent/claude-s05b-room-audit-2026-11-01` at `a3320b7` (PR #7). The stack is #1→#7, all unmerged; S06a stacks on them as the earlier sessions did.
- Files/claims owned: `assets/models/Modelo-VIII-reviewed-v3.blend` was claimed in WORK_IN_PROGRESS.md during the work and released before the commit, so that file shows no net change; S06b re-claims it. v2 was read only, and its SHA-256 `56ac8340…` stayed the same throughout.

## Changes

- **New model:** `assets/models/Modelo-VIII-reviewed-v3.blend`, built by `python3 scripts/run_build_v3.py --previews assets/previews`. project.json now points at it: `current_revision` v3, `master_model`, `validation.master_audit`, `stage` and `status_updated`.
- **New scripts:**
  - `scripts/run_build_v3.py`, the launcher. It disables auto-run scripts, refuses to write to the source, checks the source hash and records both hashes.
  - `scripts/build_v3.py`, which runs inside Blender. Each fix is a named step, every changed object gets a `fix_ref`, the review scenes are rebuilt by a port of `archive/session-scripts/audit/render_review_v2.py`, and the previews are optional.
- **Corrections, by finding:**
  - **F-01:** return wall 4"; the counter top and the kitchen–stair wall now meet it.
  - **F-02:** closet front wall and door 4 back 1'-0"; side wall to x 6.781–6.882 m.
  - **F-03:** piers 10".
  - **F-04:** grade −0'-8".
  - **F-05 and F-22:**
    - central partition extended to y 11.914 m;
    - bedroom 1 door turned 90° into its hall-end opening (x 3.556–4.369 m);
    - bedroom 2 door added as its mirror image, hinges at the partition (A-1 arcs).
  - **F-06:** master WC wall cut to 2'-9" (A-5); door 7 copied from the powder room with the handle on the free end; 4" jamb return added.
  - **F-14:** master partition (wall.002) 75 mm back.
  - **F-15:**
    - right base to y 9.906 m;
    - tall appliance cabinet at y 9.906–10.668 m;
    - fridge resized to the 3'-2" space and 1.81 m high, below the 6'-0" over-fridge cabinet.
  - **F-16:** wall cabinets (5'-0"–7'-6", 1'-0" deep), cabinet over the refrigerator, 6" bulkheads, backsplash to 5'-0".
  - **F-17:** shared WC −1" in x, with its feet metadata updated; laundry sink −3"; master vanity 1'-10" deep.
  - **F-18:** shared-bath mirror (1'-9" × 4'-4", from 2'-6"); laundry wire shelf at 5'-0".
  - **F-19:** window G down 1", sill at 11'-5", plus a 1" head strip.
  - **F-20:** six parapets rebuilt as 6" boxes inside the outline, with butted corners.
  - **F-21:** front fascia rebuilt as the S-2 upturned edge, y −0.152–0 m, z 8'-0"–9'-4".
- **Spec:** UF-54, UF-55 and UF-56 added (169 checks in all).
- **Evidence:**
  - `evidence/v3/build-v3-record.json`;
  - `evidence/v3/room-audit-v3.json` and a refreshed `room-audit-v2.json`;
  - `evidence/v3/master-audit.json`;
  - `assets/previews/house-ground-floor-v3.png` and `house-upper-floor-v3.png`.
- **Docs:**
  - ACCURACY_FINDINGS.md: the S06a section, with F-22 and the F-06 extension;
  - MODEL_REFERENCE.md: the v3 corrections;
  - README file table;
  - STATUS, HANDOFF, CHANGELOG, BACKLOG and VALIDATION (the v3 build section);
  - the plan tracker (S06 split), its change log and the phase-1 result;
  - the manifest.

## Evidence

- **Sources:** the A-1 vectors (`assets/plans/plan-vectors.json`), read for:
  - the central partition: lines x 3.404 and 3.556 from y 11.914 m;
  - the bedroom door arcs and open-leaf lines, at x 3.33 and its mirror;
  - the master WC wall end (x 2.400 m) and the door 7 leaf line (x 2.979 m);
  - the storage closet walls;
  - the master partition, y 4.698–4.850 m.
- **Also used:**
  - A-5 plans and elevations 1, 2, 5, 9, 11 and 12, at 3/8";
  - A-3's right corner option, for window G;
  - A-2, for parapets drawn 6" inside the outline;
  - S-2 section 3, for the upturned edge.
- **A-5 against A-1 on the master WC wall end:** A-5's chain gives 2'-9" (x 2.260 m); A-1's vectors end the wall at x 2.400 m. The model follows A-5's dimension string, per the audit convention. The 14 cm difference is noted under UF-56.
- **Build:** 78 object changes, recorded with bounds before and after.
  - `input_sha256` 56ac8340…;
  - `output_sha256` 00e5d8b2… (the committed v3, after the review fixes);
  - 1,510 unused data blocks inherited from v2 (objects, meshes, curves and materials that no scene uses) were purged before saving. v3 is 677 KB against v2's 954 KB;
  - review scenes rebuilt with 108 (ground) and 285 (upper) clipped copies.
- **Code-reviewer pass** (code-reviewer agent): it rebuilt v3 independently and matched all 78 changes, and found no geometry errors. It did find five issues, all fixed and followed by a rebuild:
  - the master WC door had been linked into the ground-floor collection;
  - a differently-cased path could slip past the launcher's guard against writing to the source;
  - a stale record could be reported as a new build;
  - orphan data was being saved;
  - new boxes had their origin at the world origin.
- **Audit comparison** (a script over both reports): 33 checks went from wrong or missing to ok. No row that was ok on v2 changed status or measured value.
- **Visual review:** the v3 floor previews against v2's, plus Workbench close-ups rendered in the background from v3: the hall-end doors, master bath, storage closet, kitchen, master WC door, roof parapets and front facade. Each matched the drawings it was compared with. These images are review aids, not committed evidence.

## Validation

- `python3 scripts/run_build_v3.py --previews assets/previews`: BUILT, 78 changes; the v2 hash is unchanged.
- `python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.blend --output evidence/v3/room-audit-v3.json`: RAN, {'ok': 156, 'missing': 12, 'wrong': 1}.
- `python3 scripts/run_room_audit.py --output evidence/v3/room-audit-v2.json`, run while project.json still named v2: RAN, {'ok': 123, 'wrong': 27, 'missing': 19}.
- `python3 scripts/run_blender_audit.py --model assets/models/Modelo-VIII-reviewed-v3.blend --output evidence/v3/master-audit.json`: PASSED, 25 checks.
- `python3 scripts/check_project.py`, the tests and the PR continuity check: see the final run before commit.
- **CI correction:** the first push failed `project-checks`. The `--force` rebuild had left Blender's backup `Modelo-VIII-reviewed-v3.blend1` beside the model. Git ignores it, but `update_manifest.py` registered it. The backup was deleted and the manifest refreshed. `build_v3.py` now sets the save-versions preference to 0, so no backup is written; that preference is not stored in the .blend, so v3 is unchanged.
- **Not done:**
  - S06b's elements;
  - UV maps on the rebuilt parapets and new boxes (S07);
  - a staging re-check of the tour scene and the presentation file (stale);
  - an Unreal re-export.

## Open questions

- **ST-02** (carport opening) stays wrong until RFI-003 is answered.
- **UF-56:** A-5 and A-1 differ on where the master WC wall ends (2'-9" against 3'-2½"). A-5 is followed; the next RFI batch could add it.
- **Known limitation:** the stair landing is a solid block to the floor and fills part of the storage closet below it (RFI-002 schematic stair).
- **ACC-001:** S06b (F-07, F-09…F-13) and S16 (F-08 appliance models) remain.

## Next action

S06b: claim v3 and add the 169 elements of `evidence/v3/element-positions.json` as a scripted step, with IDs, `per <sheet>` labels and a ±5 cm position check. Then re-run the room and master audits and refresh the previews. No claim is held, and v2 is untouched.

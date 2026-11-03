# Session: merge of PR #1–#9 and plan S07a, export-ready v3.1

## Identity

- Date/time/timezone: 2026-11-01, night, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS ran in the background for the export stage, the audits and the format test. The Unreal MCP server (127.0.0.1:8100) was not reachable (ECONNREFUSED): the editor was not running.
- Human request and authorized scope: "Merge PR #1-9 if these are complete and store all current updates, changes, and knowledge. Then Start S07."
- Branch and starting commit: `agent/claude-s07-export-readiness-2026-11-01`, cut from origin/main at `0376476` (the merge of PR #9).
- Files/claims owned: v3.1 is new and was produced by script in this continuous session; no other worker was active and no claim row was added. v2 and v3 were read only, and their hashes are unchanged.

## Changes

- **Merges:** PR #1–#9 were all open, not draft, CI-green and mergeable. Each was merged in order with a merge commit; each later PR was retargeted to main just before its merge, and branches were kept. Afterwards main had the same tree as the S06b head, and CI on main passed.
- **Knowledge stored:**
  - the merge is recorded in STATUS, HANDOFF and the build plan;
  - durable notes went to the agent's private memory folder (owner working style, review-before-commit, build state);
  - the shared side-session hand-over note was updated.
- **New scripts:**
  - `scripts/prepare_export.py` (Blender side) and a `--stage export` option for `scripts/run_build_v3.py`;
  - `scripts/format_test.py` with its launcher `scripts/run_format_test.py`.
- **New model:** `assets/models/Modelo-VIII-reviewed-v3.1.blend`, now the master in project.json (`current_revision` v3.1, `stage`).
- **New evidence:**
  - `evidence/v3/export-prep-record.json`;
  - `evidence/v3/room-audit-v3.1.json`;
  - `evidence/v3/master-audit.json`, now for v3.1;
  - `evidence/v3/format-test-record.json`.
- **New export table:** `exports/material-map.json`.
- **Docs:**
  - DECISIONS D018 (provisional);
  - STATUS, HANDOFF, CHANGELOG, BACKLOG (PIPE-001);
  - MODEL_REFERENCE (v3.1), VALIDATION (export stage and format test), README;
  - the plan tracker (S07 split, S08 now depends on S07b, merge noted) and the phase-1 result;
  - the manifest.

## Evidence

- **Export stage, from the record:**
  - removed the empty meshes `Entrance door wall | wall` and `UF porch bay front | wall`;
  - 391 mesh-data names renamed, with 0 mismatches and no other mesh renamed to free a name;
  - 595 meshes box-projected (373 architecture, 222 others without UVs) and 26 fixture UV sets kept, leaving 0 meshes without UVs;
  - 0 faces flipped; the 2 kitchen sink bowls are left as cavity bodies; 0 non-manifold walls;
  - walls under 10 cm: `Carport back wall | wall.002` (0.0996 m, hidden inside the closet wall) and `Master shower glass base | wall` (0.0508 m, a curb);
  - 8 curves left for conversion at export.
- **Room audit of v3.1:** identical to v3's, in both status and value. Master audit: 25/25.
- **Format test** on collections 06 and 09 (92 meshes; 22 parented, 30 with custom properties):
  - FBX kept all object names, materials, UV values, parents, custom properties and bounds within 1 mm. It returned 38 bevel-modified meshes with `.001`-style mesh-data names, because the exporter's evaluated copies carry them.
  - USD kept UVs, parents, custom properties and bounds, but rewrote object, mesh and material names to letters, digits and underscores.

## Validation

- `python3 scripts/run_build_v3.py --stage export --force`: BUILT; v3 is unchanged.
- `python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.1.blend --output evidence/v3/room-audit-v3.1.json`: RAN, {'ok': 169, 'missing': 1, 'wrong': 1}.
- `python3 scripts/run_blender_audit.py --model assets/models/Modelo-VIII-reviewed-v3.1.blend --output evidence/v3/master-audit.json`: PASSED, 25.
- `python3 scripts/run_format_test.py --model assets/models/Modelo-VIII-reviewed-v3.1.blend`: RAN.
- **Code-reviewer pass:** it compared v3 and v3.1 across all objects and confirmed that only names, UVs and the two empty meshes changed. It also confirmed the UV projection and that the launcher guards protect v2. It found five issues, all fixed, followed by a rebuild and re-run:
  - the format test covered too little (no parented collection, UVs only counted, custom properties mostly absent);
  - the custom-properties setting differed from PIPE-001's without saying so;
  - the closed-mesh normals heuristic could flip cavity bodies;
  - the launcher's record path and name guard were loose;
  - the STATUS wording overstated which UVs were kept.
- `ruff`, `check_project.py`, the tests and the continuity check: see the final run before commit.
- **Not done:**
  - the Unreal-side import and reimport comparison (S07b, needs the editor);
  - applying modifiers under the original names, which belongs to S08's export;
  - lightmap UVs, not needed with Lumen.

## Open questions

- **D018 is provisional** until S07b. If USD reimports better in UE 5.8.4, the choice is revisited.
- **FBX evaluated meshes:** their `.001` names must not reach Unreal, so S08's export must assign evaluated meshes under the original names.
- **Wall stub:** `Carport back wall | wall.002` is 9.96 cm and redundant with the closet wall. Removing it could wait for a geometry session.

## Next action

S07b, with the Unreal editor open and the MCP server on 127.0.0.1:8100. Re-create `work/format-test/` with `run_format_test.py`, import both files into a scratch level, compare asset names, materials and scale, then reimport after a small edit. Confirm or revise D018. S02 (the Unreal project baseline) is unblocked and can run first.

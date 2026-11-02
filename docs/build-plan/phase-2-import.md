# Phase 2: full-house import (S08–S09)

Read the [plan overview](README.md) first. This phase scales the proven PIPE-001 loop to the whole house.

---

## S08: Full-house export, import and verification

**Goal:** the complete v3 house in Unreal, with every mesh matching Blender within ±0.5 cm, in a level structure that later sessions can light, dress and film without touching the imported geometry.

**Depends on:** S03 (proven reimport loop, stable names, generalized verify script) and S07 (export-ready master, format decision).

**Context brief:**

- **Export:** `scripts/run_fbx_export.py --spec <spec>` exports a selection from the master in background Blender without saving. It converts curves to meshes, adds a 1 m cube, re-reads the file and writes a record.
- **Import and verify in Unreal:** `scripts/unreal/pipe001_import.py` imports with Interchange scene import. `pipe001_verify.py` (generalized in S03) matches each record mesh to one actor and compares bounds with Blender's (Y negated).
- **Format:** S07 chose FBX or USD and the grouping.
- **Settings:** Unreal project settings are in docs/UNREAL_PROJECT.md (S02).

**Tasks:**

1. Write export specs for the full house, one per S07 group: for example, `exports/house-v3-shell/`, `exports/house-v3-openings/`, `exports/house-v3-interiors/`, `exports/house-v3-fixtures/`, `exports/house-v3-structure-mep/`.
   - Exclude presentation cameras, lights, review scenes and `10 Presentation`.
   - Keep the 1 m cube in exactly one group.
2. Generalize the import script to `scripts/unreal/import_house.py`:
   - takes a group list;
   - imports each group into its own sub-level or level instance under `/Game/House/Maps/L_House` (persistent level for lighting and staging, sub-levels for architecture);
   - sets Nanite per material family (off for glass and translucent);
   - generates simple collision for walls, floors and stairs, keeping doorways clear.
3. Generalize the verify script to `scripts/unreal/verify_house.py`. It must report:
   - per-group counts;
   - the max bound drift;
   - any mesh missing or duplicated;
   - the slab width and datums;
   - all three toilet facings: GF −Y, UF +Y and primary +X in Unreal (Blender +Y/−Y/+X with Y negated);
   - the window module counts (D 13, E 2, F 3).
4. Import and verify. Store the reports as `exports/<group>/unreal-import-check.json`.
5. Record the name mapping, the material slots that arrived, and any import warnings by category.
6. Take an overhead screenshot and one per floor, as evidence of completeness (not of appearance).

**Outputs:** export specs, FBX/USD files and records, the Unreal import and verify scripts, reports, docs/BLENDER_TO_UNREAL.md (full-house procedure).

**Verification:**

- `verify_house.py` passes: every mesh matched once, max drift ≤0.5 cm;
- the facings and window counts are correct;
- `pipe001_verify.py` still passes on the powder room, as a regression check.

**Exit criteria:** the whole house stands in `L_House`, the reports are committed (or archived per STORE-001), and project.json `stage` is updated.

**Risks:**

- **Memory:** 16 GB unified memory; watch the editor's memory during import.
- **Large files:** check them against STORE-001.
- **Sub-level complexity:** if sub-levels complicate the reimport, record the issue and fall back to one level with outliner folders.

**Agent setup:** default model; Unreal MCP (S01) strongly preferred over console typing.

---

## S09: Full-house update loop proof and runbook

**Goal:** prove that a design change in Blender reaches Unreal without losing presentation work, and write the runbook every later session will follow.

**Depends on:** S08.

**Context brief:** S03 proved the loop on one room. With a whole house, presentation overrides (material instances, light actors, staging) now live in Unreal. A reimport must update geometry while keeping those overrides.

**Tasks:**

1. In Unreal, apply representative overrides:
   - material instances on walls and floors;
   - a light actor in the persistent level;
   - a staging prop.
2. In a test revision copy of the master, make three recorded edits:
   - move a door;
   - change a wall length;
   - add one object.
3. Re-export only the affected groups and reimport them.
4. Verify:
   - `verify_house.py` passes against the new records;
   - the overrides survive;
   - the new object appears with a stable name;
   - no orphaned or duplicate assets exist.
5. Discard the test revision. Write docs/UPDATE_RUNBOOK.md: the exact steps, commands, checks and rollback (restore the archived level/assets) for a real design change.

**Outputs:** docs/UPDATE_RUNBOOK.md; evidence of the before/after reports.

**Verification:** the runbook is followed literally by the agent in this session, and every step works.

**Exit criteria:** docs/BACKLOG.md PIPE-002 (portable pipeline) is updated with what is now reproducible.

**Agent setup:** default model.

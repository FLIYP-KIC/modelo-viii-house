# Phase 1: plan accuracy (S04–S07)

Read the [plan overview](README.md) first. This phase makes the Blender master a faithful 1:1 model of the drawings before anything is made pretty. Blender owns geometry (D004), so every correction happens here, never in Unreal.

---

## S04: Drawing register and RFI list

**Goal:** a complete, page-by-page index of all 19 drawing pages, including the engineers' sheets, and a list of questions (RFIs) for the architect or engineer where the drawings conflict.

**Depends on:** S00. Can run in parallel with S01–S03.

**Context brief:**

- **Source:** `assets/plans/Modelo VIII PDF - Santa Isabel.pdf`, immutable. Title blocks read Montecentro, Carolina, September 2024; D001 records why this design is used.
- **What has been used:** v1/v2 used only A-1 (PDF page 2), A-3/A-4 (pages 4/5), A-5 (page 6), A-6 (page 7) and A-7 (page 8).
- **What the text holds:** sheet labels A-1…A-7, S-1…S-4, E-1…E-3 and P-1…P-9. Some P labels may be cross-references, not pages.
- **Titles in the text:**
  - structural: foundation, second floor and roof plans;
  - electrical: first and second floor, plus low voltage;
  - plumbing plan and roof drainage plan;
  - tile selection, planting, and schedules.
- **Open conflicts** stay in docs/BACKLOG.md: DRAW-001 doors, DRAW-002 stairs, DRAW-003 front glazing/roof, DRAW-004 areas.

**Tasks:**

1. Render each PDF page to an image under ignored `work/` and identify its sheet ID, title and scale.
   - Done in S04 with `swift scripts/render_pdf_pages.swift <pdf> work/drawings 2400`, which uses macOS's built-in PDFKit, so nothing is downloaded.
2. Write docs/DRAWING_REGISTER.md, one row per page. Columns:
   - PDF page;
   - sheet ID;
   - title;
   - discipline;
   - scale;
   - what it controls in the model;
   - used so far (yes/no);
   - review status.
3. For each S, E and P sheet, list the elements that would be **visible** in a finished house:
   - structural: exposed columns/beams, slab edges, roof overhangs;
   - electrical: light fixtures by type and position, switches, outlets, fans;
   - plumbing: fixture positions, floor drains, roof drains, hose bibs, water heater;
   - finishes: tile sheet selections.
   Note the S00 scope decision for each item.
4. Compile docs/RFI.md: numbered questions for the architect or engineer, each citing sheet IDs and pages and the conflicting values. Carry over DRAW-001..004 and add new conflicts found. Each RFI states the default the build will use until answered, labelled `provisional`.
5. Save small review crops under `evidence/drawing-crops/` only when they back a specific claim; register them in the manifest.

**Outputs:** docs/DRAWING_REGISTER.md, docs/RFI.md, optional crops, docs/MODEL_REFERENCE.md (sheet map updated).

**Verification:** 19 rows, one per page, with no gaps. Every RFI cites sheet and page. check_project passes, so links and the manifest are valid.

**Exit criteria:** an agent can answer "which sheet controls element X?" from the register alone. The RFI list is ready to send to the owner, who forwards it to the architect.

**Agent setup:** strongest model; this is detailed drawing reading.

---

## S05: Room-by-room accuracy audit

**Goal:** measure the v2 master against the drawings room by room and record every discrepancy, without editing anything yet.

**Depends on:** S04.

**Context brief:**

- **Model:** the v2 master has 445 objects in ten collections.
- **Conventions:** coordinates in metres; +X left→right on the plans; +Y front→rear; +Z up.
- **Plan mapping (A-1):** 18 PDF points = 1 ft. The ground origin is at PDF x 555.2 and the upper floor at x 1290.92; `y_ft = (1186.76 − PDF_y) / 18` (MODEL_REFERENCE.md).
- **Existing checks:** `scripts/run_blender_audit.py` checks 25 regression points (slabs, WC directions, basins, window module counts, dependencies).
- **Vectors:** plan-vectors.json holds extracted rects, curves and lines from A-1.

**Tasks:**

1. Extend the audit into a room-level checker, `scripts/room_audit.py`, driven by a JSON table, `evidence/v3/room-expectations.json`. For each room, list:
   - the sheet reference;
   - expected interior clear dimensions;
   - door and window openings (from A-6 schedule IDs);
   - fixture positions and facings;
   - floor finish level.
   The checker reads the master in background Blender (no save, auto-exec off) and reports measured vs expected.
2. Cover every room on both floors:
   - **ground floor:** living, dining, kitchen, laundry, powder room, carport, stair;
   - **upper floor:** four bedrooms, shared bath, primary bath, closets, hall;
   - **roof:** parapets, drainage points;
   - **exterior:** facade elements per A-3/A-4.
3. Check the engineer-sheet elements in scope (S00), both whether each exists and where: structural, light-fixture and plumbing positions.
4. For each discrepancy, record:
   - expected vs measured value;
   - drawing reference;
   - severity: `wrong`, `missing`, `extra`, `conflict-in-drawings`;
   - proposed fix, or the RFI number if the drawings disagree.

**Outputs:** `scripts/room_audit.py`, `evidence/v3/room-expectations.json`, `evidence/v3/room-audit-v2.json` (results against v2), and docs/ACCURACY_FINDINGS.md (human-readable table).

**Verification:** the checker runs on the unchanged v2 master and reproduces the known-good values (slab 7.6708 m, datums, WC facings). check_project passes.

**Exit criteria:** every room has a row, and every discrepancy has a severity and a planned fix or RFI. Nothing is marked fixed in this session.

**Agent setup:** strongest model for interpreting the drawings; Blender background runs.

**Result (2026-11-01), part a:** done.

- **Tools:** `scripts/room_audit.py`, run through `scripts/run_room_audit.py`, with 117 checks in `evidence/v3/room-expectations.json`.
- **Outcome:** 95 ok, 8 wrong (6 issues) and 14 missing (12 E/P/M, roof or appliance items, plus 2 door leaves). Details are in docs/ACCURACY_FINDINGS.md and `evidence/v3/room-audit-v2.json`.
- **Remaining work:** moved to S05b.

---

## S05b: Room audit, part b

**Goal:** finish the audit items that need detail-sheet reading. They are listed in the spec's `not_checked` and in docs/ACCURACY_FINDINGS.md.

**Depends on:** S05 (part a).

**Context brief:** the checker, the spec format and the A-1 coverage already exist.

- **Render tools:** `scripts/render_pdf_region.swift` renders any sheet rectangle at high resolution. Use 3 px/pt; the A-1 plans sit at PDF x 470–1080 (ground) and 1200–1800 (upper).
- **Coordinate mapping:** `assets/plans/plan-vectors.json` holds A-1 vectors in pdfplumber top-origin coordinates. Map ground-floor points with `x_m = (x − 555.2) / 18 × 0.3048` and `y_m = (1186.76 − top) / 18 × 0.3048`; the upper floor uses x origin 1290.92.

**Tasks:**

1. Add checks for:
   - the master bedroom depth;
   - the A-5 cabinet, counter, fixture and backsplash positions;
   - A-3/A-4 window heads and parapet steps;
   - visible beam soffits and columns (S-1…S-3);
   - the side facades against the A-3 corner options (RFI-005).
2. Tabulate the E/P/M element positions and per-room counts from E-1, E-2, P-1, M-1 and A-2, for S06 to place. Use the `per <sheet>` label and the ±5 cm tolerance.
3. Re-run the audit on v2 and append the results to docs/ACCURACY_FINDINGS.md.

**Outputs:** an extended spec, `evidence/v3/room-audit-v2.json` refreshed, `evidence/v3/element-positions.json`, and updated findings.

**Exit criteria:** `not_checked` is empty, or each remaining item has a reason. S06 has a complete fix list.

**Agent setup:** strongest model; Blender in the background.

**Result (2026-11-01):** done.

- **Checks:** 49 added, for 166 in all: 123 ok, 24 wrong, 19 missing, no errors. The 117 part a rows gave identical results. New findings F-14…F-21 (docs/ACCURACY_FINDINGS.md, part b).
- **Positions:** 169 visible elements from E-1, E-2, P-1, M-1 and A-2 in `evidence/v3/element-positions.json`, regenerated with `scripts/extract_pdf_vectors.swift` and `scripts/tabulate_sheet_elements.py`. The E, P and M plans register on A-1 to the point.
- **Corner options:** v2's side facades match both A-3 corner-option elevations; RFI-005 stays open for an interior lot.
- **Remaining `not_checked`:** each item has a reason: RFI-002, RFI-003, RFI-005, S-3 beams and the E-3 notes.
- **New RFIs:** RFI-012 (A/C units vs circuits) and RFI-013 (kitchen–stair wall).

---

## S06: Blender v3 corrections and engineer-sheet elements

**Goal:** a v3 master that resolves the S05 `wrong` and `missing` findings and adds the in-scope engineer-sheet elements.

**Depends on:** S05. RFI answers are needed only for `conflict-in-drawings` items; the rest proceed.

**Context brief:**

- **v3 start:** copy the v2 master to `assets/models/Modelo-VIII-reviewed-v3.blend` and point project.json at it only when this session's PR merges.
- **Naming:** preserve object names, collections and material slots (AGENTS.md); document every rename.
- **Engineer-sheet elements** go in new collections:
  - `11 Structure - visible` (S-sheets);
  - `12 Lighting fixtures - E-sheets` (fixture housings placed per E-1/E-2, with an `ies_profile` / `lumens` / `cct` custom property left empty until S14);
  - `13 Plumbing - visible` (P-sheets).

**Tasks:**

1. Claim the new revision file in docs/WORK_IN_PROGRESS.md.
2. Fix each S05 finding in order of severity, noting the S05 row ID in the object's custom properties (`fix_ref`).
3. Model in-scope engineer elements at the drawn sizes. Use simple accurate housings now; detail comes in S12–S14.
4. Re-run `scripts/room_audit.py` against v3 → `evidence/v3/room-audit-v3.json`. Re-run `scripts/run_blender_audit.py` → `evidence/v3/master-audit.json`, updating its expectations only with a source reference.
5. Regenerate the floor previews and clipped review scenes (MODEL_REFERENCE.md).
6. Update project.json `current_revision` to v3, `master_model`, the validation pointers and `stage`.

**Outputs:** the v3 .blend, evidence/v3/*, previews, project.json, MODEL_REFERENCE.md, CHANGELOG with a list of corrections.

**Verification:**

- room audit: no `wrong` or `missing` rows left except ones blocked on an RFI;
- master audit passes;
- side-by-side preview against A-1 reviewed visually.

**Exit criteria:** v3 is the current master in project.json, all evidence is registered, and the presentation .blend is marked stale in STATUS (refreshing it is out of scope).

**Agent setup:** default model with Blender MCP for interactive modelling; strongest model to review diffs.

**Split (2026-11-01):** S06 is split into S06a (architectural corrections) and S06b (engineer-sheet elements), both working on the v3 file.

**Result, S06a (2026-11-01):** done.

- **Build:** `python3 scripts/run_build_v3.py --previews assets/previews` builds `assets/models/Modelo-VIII-reviewed-v3.blend` from the unchanged v2 master. `scripts/build_v3.py` applies each fix as a named step. It writes `evidence/v3/build-v3-record.json` (78 object changes, each with bounds before and after and a `fix_ref`), rebuilds both review scenes and renders the v3 floor previews.
- **Fixed:** F-01…F-06, F-14…F-21 and the new F-22 (bedroom 1 door and central partition). The 3 new checks UF-54…UF-56 cover F-22 and the master WC wall.
- **Audits:** room audit of v3: 156 ok, 1 wrong, 12 missing, against v2's 123 / 27 / 19 over the same 169 checks. No row that was ok on v2 regressed. Master audit of v3: 25/25 passed.
- **What is left:**
  - ST-02 waits on RFI-003;
  - the 11 engineer-sheet presence checks and F-07, F-09…F-13 go to S06b;
  - the appliance models (F-08) go to S16.
- **project.json** now points at v3, and the presentation file is stale.

**Result, S06b (2026-11-01):** done.

- **Placement:** `scripts/place_elements.py`, called by the v3 build, places all 169 elements of `evidence/v3/element-positions.json` plus a `proposed` solar water heater. Collections: `12 Lighting fixtures - E-sheets`, `13 Plumbing - visible`, `14 Electrical devices - E-sheets` and `15 Mechanical - M-1 generic units`. Collection 11 was not needed, because no structure is exposed beyond F-21's edge.
- **Position check:** EP-01 compares each element with its row within ±5 cm. All 169 are placed. 162 are checked on at least one axis; 7 moved to fit and are listed.
- **New finding F-23:** the porch canopy that A-2 drains was missing (the E-1 porch light had no ceiling). It is added.
- **Audits:** room audit of v3: 169 ok, 1 wrong (ST-02, RFI-003), 1 missing (PR-09, appliance models for S16) over 171 checks. Master audit: 25/25.

---

## S07: Export-readiness pass

**Goal:** make v3 clean to export at full scale: stable names, UVs at real-world scale, correct normals, organised materials and an export grouping that suits reimport.

**Depends on:** S06 (or S05 if S06 was skipped because nothing needed fixing).

**Context brief:** v2 data shows what to fix:

- 381 meshes whose mesh-data name differs from the object name, which Unreal turns into unstable asset names;
- 77 meshes without UVs;
- 268 Bevel modifiers;
- 15 simple materials;
- 8 curve objects, converted to mesh at export (as in PIPE-001).

PIPE-001 also logged degenerate-tangent warnings on meshes without good UVs.

**Tasks:**

1. Claim the master file in docs/WORK_IN_PROGRESS.md. If v3 is already merged, work in a new `v3.1` copy. Then, in a script rather than by hand, rename mesh data to object names (an allowed rename, so document it).
2. Add a UV map to every mesh: box/cube projection at **1 UV unit = 1 m** for architecture (walls, floors, ceilings, facade) so tiling materials scale correctly in Unreal; keep smart UVs on fixtures. Add a second UV channel only if lightmaps are ever needed (Lumen does not need them).
3. Check normals: recalculate outside, find flipped faces and fix non-manifold edges on walls. Every wall must be ≥10 cm thick to limit software Lumen light leaks (REALISM_BRIEF.md); list the thinner ones and their sources.
4. Material naming: map each Blender material to a planned Unreal master-material family. Write a table in `exports/material-map.json`, e.g. `Warm white plaster` → `MI_Plaster_WarmWhite` from `M_Arch_Opaque`. Bevel modifiers stay live and are applied at export.
5. Export grouping: decide between one FBX/USD per collection and one file for the whole house. Test **USD** (Blender's built-in exporter → UE USD Stage or USD import) against FBX on one collection, and record which keeps names, hierarchy and reimport behaviour better. Write the choice to docs/DECISIONS.md.
6. Re-run both audits (room and master) to prove nothing moved.

**Outputs:** the export-ready master (v3 or v3.1), `exports/material-map.json`, a FBX vs USD comparison record, audits.

**Verification:**

- a script reports zero mesh-data/object name mismatches and zero meshes without UVs;
- the audits are unchanged from S06;
- the walls-under-10-cm list exists, each wall labelled with a source.

**Exit criteria:** the export format and grouping are decided and recorded, and the master is ready for S08.

**Agent setup:** default model; Blender background scripts.

**Split (2026-11-01):** v3 was already merged, so S07a works in a new `v3.1`. The Unreal side of the format test needs the editor, so it moves to S07b.

**Result, S07a (2026-11-01):** done.

- **Build:** `python3 scripts/run_build_v3.py --stage export` builds `assets/models/Modelo-VIII-reviewed-v3.1.blend` from v3 with `scripts/prepare_export.py`. It writes `evidence/v3/export-prep-record.json`.
- **Changes in v3.1:**
  - 2 empty v2 meshes removed;
  - 391 meshes' data renamed to their object names, leaving 0 mismatches;
  - 595 meshes given a world-space box projection at 1 UV unit = 1 m: the 373 architecture meshes, plus 222 other meshes that had none. 26 fixtures keep their UVs, and 0 meshes are left without UVs;
  - face normals recalculated on closed meshes with positive volume, with 0 flipped. The two sink bowls are left as cavity bodies; 0 non-manifold walls.
- **Walls under 10 cm:** `Carport back wall | wall.002` (9.96 cm, a v2 stub hidden by the closet wall) and the 2" master shower curb.
- **Audits:** the room audit of v3.1 is identical to v3's (169 ok / 1 wrong / 1 missing). Master audit 25/25.
- **Material map:** `exports/material-map.json` maps the 15 materials the master uses to `M_Arch_*` families and `MI_*` instances, all `proposed`.
- **Format test:** `python3 scripts/run_format_test.py` gives D018, provisionally FBX per collection; see DECISIONS.md.
- **Curves:** the 8 tap and trap curves are left for conversion at export.

**Result, S07b (2026-11-02):** done; D018 confirmed.

- **Run:** `scripts/unreal/s07b_format_test.py`, run from the editor's Output Log, imported the 92 test meshes three ways into `/Game/Tests/S07b`. It made six Unreal-side edits, each paired with a known Blender change, and reimported after the Blender edits. The record is `evidence/v3/unreal-format-test.json`.
- **FBX:** one actor per object, bounds within 0.005 cm (Y negated), material and slot names from Blender, 22 of 22 parents, UVs on all.
  - A Blender mesh change arrived on reimport, and the material given to that mesh in Unreal stayed.
  - A Blender move arrived only with the level pipeline's reimport strategy set to "Preserve Editor Changed Properties". It did not arrive on an actor that had also been moved in Unreal.
- **USD** (stage importer): one `root` actor with 74 components and `_0` names, so the edits could not be made. Its reimport added 4 meshes and 10 material instances, and the level's actor list then had 3 repeated entries, `root` among them.
- **Found for S08:**
  - `InterchangeManager.reimport_asset()` on the SceneImport asset empties the level; the editor's route is `import_scene` with `reimport_asset` set;
  - no collision is generated;
  - 38 bevelled meshes still import as `_001`…;
  - scripted imports show "Unable to Check Out" dialogs.

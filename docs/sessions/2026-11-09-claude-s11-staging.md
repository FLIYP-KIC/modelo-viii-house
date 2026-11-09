# Claude: S11 step 4, the staging (in progress)

## Identity

2026-11-09, America/Puerto_Rico (AST, UTC−4). Claude (Opus 5.5), in the worktree
`.claude/worktrees/modelo-viii-s08-export-22a6ad` on `agent/claude-s11-living-kitchen-2026-11-05`, draft PR #20. It
started at `0d779c5`, the end of step 3 and the F-30 fix ([step 3 session](2026-11-08-claude-s11-finishes.md)). The
owner said "Start step 4". This is plan S11 task 3 (D025).

## Changes

**The list and the route (D028).** Free CC0 furniture is scarce. Poly Haven's sofas, dining sets and stools are classic
or antique (tufted leather, carved wood, a checked tablecloth) and it has no rugs; ambientCG and Sketchfab's public
search offered nothing suitable. The owner was shown the candidates (preview pictures only) and approved "the mix":

| Piece | Room | Route |
| --- | --- | --- |
| Armchair (`modern_arm_chair_01`), side table (`side_table_01`), round coffee table (`coffee_table_round_01`) | Living | Poly Haven |
| Two plants in terracotta pots (`potted_plant_01`, `potted_plant_02`) | Dining, living | Poly Haven |
| Vase, succulent, wooden bowl, cutting board | Dining table, coffee table, island, sink-run worktop | Poly Haven |
| Sofa 2.10 m in light woven fabric | Living | built (`staging_pieces.py`) |
| Oak dining table 1.60 × 0.90 m and four oak chairs | Dining | built |
| Two counter stools (oak seat, black metal) at the island's seating side | Kitchen | built |
| Jute rug 2.00 × 2.20 m | Living | built |

**Downloads.** Nine 2K glTF models and two 2K fabric texture sets (Cotton Jersey for the sofa, Hessian 380 for the rug)
from Poly Haven's API into a new folder, `~/Tools/quarantine/2026-11-09-s11-polyhaven-staging/`: 60 files, 112 MB, every
MD5 and size matching the API. Registered in ASSET_SOURCES.md and the TOOLING_SECURITY.md register.

**New scripts and data:**

- `scripts/staging_pieces.py`: the built pieces as boxes, and the placement maths shared by Blender, Unreal and the
  tests (house metres to Unreal centimetres with Y negated; yaw = −(facing + 90°)).
- `scripts/staging_build.py` + `scripts/run_staging_build.py`: build the pieces in an empty background Blender scene
  (bevelled boxes, box UVs at 1 UV = 1 m) and export `exports/staging/s11/*.glb` with a record.
- `unreal/staging/staging.json`: the 18 pieces with room, position, facing and support.
- `scripts/unreal/staging_place.py`: checks every file against its record, imports each model as one combined mesh
  through a copy of the glTF assets pipeline ("Combine Static Meshes: All"), checks its bounds, and places the pieces
  in a new always-loaded sub-level `L_House_Staging`; `--remove` takes them away.
- `unreal/lookdev/materials.json`: `MI_Staging_Linen` and `MI_Staging_Jute` (`staging`).
- `scripts/test_staging.py` (in CI): sizes, fronts, the exports against their record, the conversions, and the
  layout against the house's export records.

## Evidence

- **Room geometry for the layout**, from the export records: the living room's left wall has a paired window at
  y 7.77–9.30 (sill 1.07 m), the dining room's at y 12.40–13.92; the front door opens in from the porch at x 0.18–1.24;
  the powder room fills x 1.88–3.40, y 6.25–7.72, with door 7 at x 2.87–3.56; the island's top overhangs its cabinet
  by 38 cm on the family-room side (top y 11.43, cabinet y 11.05, top z 0.9144). The floor tile's top is z 0.00762.
- **Axis conventions**, read in the engine and exporter: Unreal's glTF import maps (X, Y, Z) to (X, Z, Y)
  (`GLTFCore/Private/GLTF/ConversionUtilities.h`), Blender's glTF export writes (x, z, −y), so a built piece reaches
  Unreal as the house's FBX groups do, with Y negated; a Poly Haven model's front (+Z) is the same local −Y.
  Interchange's glTF import stack is `DefaultGLTFAssetsPipeline` + `DefaultGLTFPipeline` (`BaseEngine.ini`), and
  `InterchangeGenericMeshPipeline` has `CombineStaticMeshesBehavior` (All, VisibleOnly, DoNotCombine).
- **Model checks:** each .gltf names only its own .bin and textures by relative path; its bounds give its real size
  (armchair 82 × 99 × 102 cm, coffee table 130 cm round, plants 135 and 84 cm) with the origin on the floor.
- **The layout test found a real clash:** the first rug (2.0 × 2.6 m) reached into the powder room's wall and tile
  base. The rug is now 2.0 × 2.2 m and the living group sits 31 cm further into the room.
- **Built pieces** rendered in Blender (workbench) before export: plain modern shapes at their sizes, seats facing −Y.

- **Code review (2026-11-09):** no CRITICAL findings; fixed before any Unreal run:
  - HIGH: Unreal's Python `import_asset` returns (ok, objects), so the success check was always true (found first by
    reading `InterchangeManager.h`); now the flag itself is checked.
  - HIGH: a failed or stale import could be reused. Now every model is checked before anything changes, a folder is
    reused only when its mesh's metadata tag holds the source file's SHA-256, and a failed import deletes its folder.
  - HIGH, then MEDIUM: a failure while placing could leave the sub-level half-changed or keep a half-dressed actor. New
    actors are now placed first and tracked as soon as they exist; the previous run's are removed only after all
    succeed, and a failure removes the new ones again.
  - Also: the pipeline copy forces no import offset; exact label-prefix matching; flat shading on unbevelled parts
    (the stool's footrests); a local-only test recomputes each Poly Haven extent from its .gltf.

## Validation

- `python3 scripts/run_staging_build.py`: 5 pieces built (sofa 210 × 90 × 80 cm, table 160 × 90 × 75, chair 45 × 45 × 80,
  stool 40 × 40 × 65, rug 200 × 220 × 1); a second build gave byte-identical files for the unchanged pieces.
- `ruff check scripts`, the seven `scripts/test_*.py` files and `python3 scripts/check_project.py` pass.
- Nothing has run in Unreal yet.

## Open questions

- Interchange's glTF import from Python and its "combine" setting are untested in this project: `staging_place.py`
  checks each mesh's bounds and stops before placing anything if the import differs.
- Collision and Nanite of the staging meshes follow Interchange's defaults; walkthrough tuning is S14.

## Next action

Code review, then the owner runs in Unreal: `lookdev_build.py` (the two fabric materials), `staging_place.py`, the six
views and `verify_house.py --allow "Staging"`. Back up with Unreal closed afterwards.

# Claude: S11 family room, layout B (STAGE-001)

## Identity

2026-11-11, America/Puerto_Rico (AST, UTC−4). Claude (Opus 5.5), in the worktree
`.claude/worktrees/modelo-viii-s08-export-22a6ad` on `agent/claude-s11-living-kitchen-2026-11-05`, draft PR #20. It
started at `4f2d1cf`, the end of step 6 ([renders session](2026-11-10-claude-s11-renders.md)), in the same session. The
owner asked for furniture in the empty room next to the kitchen ("a bar section there? or some tables"); this is
backlog STAGE-001, staged by the D028 route.

In progress: ready for Unreal. The owner places and checks it, then approves or asks for changes.

## Changes

**The owner's choices.** Of the three layouts drawn in the renders session, the owner chose **B, a lounge and a bar**
("B: lounge + bar"). The furniture list, drawn to scale over the exported house
([plan](../../evidence/unreal/2026-11-11-s11-family-room/family-room-b-plan.png),
[models](../../evidence/unreal/2026-11-11-s11-family-room/family-room-b-models.jpg)), was approved as shown ("Approve
the list"):

| Piece | Where | Route |
| --- | --- | --- |
| TV console (`modern_wooden_cabinet`, 2.44 × 0.52 × 0.68 m: walnut-dark top, fluted oak doors, black legs) | Right wall, centred on E-1's TV outlet E2-002 | Poly Haven |
| 65" TV on a pedestal stand, glossy black screen | On the console | built (`staging_pieces.tv`), new instance `MI_Staging_Screen` |
| Sofa 2.10 m (the living room's) | Facing the TV, its back to the dining room | built, already in Unreal |
| Coffee table (`modern_coffee_table_01`, 1.20 × 0.60 m, stone-look top, oak) | Between the sofa and the TV | Poly Haven |
| Jute rug 2.20 × 2.00 m | Under the coffee table and the sofa's front legs | built, already in Unreal |
| Bar shelf (`drawer_cabinet`, 1.14 × 0.49 × 1.88 m: oak drawers, black metal frame) | Rear wall between the windows | Poly Haven |
| Wine bottles (`wine_bottles_01`), vase (`ceramic_vase_04`) | Bar shelf's top shelf; console | Poly Haven |
| Succulent | Coffee table | already in Unreal |

Two small pieces already in Unreal were added to style the bar, as the brief said the bottles would sit on its shelves:
the wooden cutting board on its counter and the wooden bowl on its middle shelf. No floor plant: there is no corner for
one without narrowing a walkway.

**Fit, from the export records** (`test_staging.py` checks it): the island's worktop edge to the sofa 1.02 m; the dining
chairs to the sofa's back 1.24 m; the coffee table to the TV console 1.12 m (the way to the bar); the sofa to the TV
about 2.9 m; the TV's top 0.40 m under the A/C; the console's back and the bar shelf's back 1 cm clear of the outlets
and the tile base. The step 6 wide still's camera stands in this room's back corner and keeps 0.58 m from the nearest
new piece (the bar shelf); the room will fill that still's foreground.

**Downloads.** The five models (2K glTF: the .gltf, its .bin and its JPEG maps) from Poly Haven's API into a new
folder, `~/Tools/quarantine/2026-11-11-s11-family-room/`: 34 files, 28.9 MB, every MD5 and size matching the API. Each
.gltf references only its own files. One glTF extension appears: the wine bottles' seven glass and wine materials use
KHR_materials_transmission (`transmissionFactor` 1; used, not required; data only). The local scan
(`scan_quarantine.py`) found no executables, scripts, links, hidden text or URLs. Registered in ASSET_SOURCES.md and the
TOOLING_SECURITY.md register; record `evidence/lookdev/2026-11-11-s11-family-room-downloads.json`.

**Measured from the downloads** (and checked by the test wherever the downloads are, as on the owner's Mac): the TV
console's right door is stored turned 180° about its vertical axis, so its extent is taken from its turned corners;
the bar shelf's counter is at 1.13 m with 0.30 m clear under the middle shelf (1.45 m, 0.29 m clear) and an open top
shelf at 1.76 m. The bottles are 0.33 m tall, so they stand on the top shelf.

**Code and data:**

- `scripts/staging_pieces.py`: the TV (`tv()`, 1.45 × 0.24 × 0.90 m with its stand) and `download_batch()`.
- `unreal/staging/staging.json`: `polyhaven` is now a set of download batches (`s11-staging`, `s11-family-room`), named
  by each model; the five models; `surfaces_m` for the bar shelf; the screen slot; 11 new pieces (29 in all).
- `scripts/unreal/staging_place.py`: reads each model's batch. Nothing else changes: it imports the five new models and
  the TV, and re-places all 29 pieces.
- `exports/staging/s11/tv.glb` and the build record. The rebuild left the five earlier pieces byte-identical, which
  matters because Unreal keeps each imported mesh's source SHA-256.
- `unreal/lookdev/materials.json`: `MI_Staging_Screen` (near-black, roughness 0.06). `views.json`: a fifth sample-wall
  row for `L_LookDev` (21 instances now), three `family` inspection spots, and `kitchen-wide` moved 0.6 m forward,
  because the bar shelf now stands where that camera stood.
- `scripts/test_staging.py`: a tile base is now checked as its strips along the walls (`room_detail.TILE_BASE`); its
  record's box spans the whole family room, so every piece there would have "met" it. Also new: pieces on shelves, the
  turned-part extents and the shelves against the downloads.

**In Unreal** (UE 5.8.4, opened 2026-11-11 15:52 from the .uproject: the owner's Project Browser tile still points to the
project's pre-S02 place, so Claude closed the empty browser and launched the project by its path, as UNREAL_PROJECT.md
says):

| When (AST) | Line | Result |
| --- | --- | --- |
| 16:24 | open `L_House` | 0 map errors |
| 16:25 | `lookdev_build.py` | passed: 6 masters, 24 instances (`MI_Staging_Screen` new, values read back), 18 textures |
| 16:26 | `staging_place.py` | **failed safely, nothing placed or saved**: the TV console came in as two meshes. Its file animates the body and two door "paths", so Interchange made the body a rigid skeletal mesh and only the doors became the combined static mesh, whose bounds then failed the check; the script deleted the model's folder again |

**The fix.** The staging import pipeline now forces every mesh to a static mesh and skips animations
(`force_all_mesh_as_type`, `import_animations`; the pipeline's settings are checked on every run), and an import that
leaves any skeletal mesh is refused. Of the five models only the TV console carries animations; its body rests at the
origin and its doors closed, as measured. A reviewer pass on the fix found no CRITICAL or HIGH issue and traced the cause in Interchange's source (an animated transform turns a static mesh into a rigid skeletal one only when no mesh type is forced). The failed run left no folder, and `L_House` and `L_House_Staging` were not modified.

## Evidence

- [Plan of layout B](../../evidence/unreal/2026-11-11-s11-family-room/family-room-b-plan.png) and
  [the five models](../../evidence/unreal/2026-11-11-s11-family-room/family-room-b-models.jpg) as approved.
- Download record: `evidence/lookdev/2026-11-11-s11-family-room-downloads.json`.

## Validation

- `ruff check scripts`, every `scripts/test_*.py` and `python3 scripts/check_project.py` pass (see the commit).
- Code review before the owner runs the scripts: no CRITICAL or HIGH. Fixed: a plain message when a model names an unknown download batch, the `family` spots now tested like the `s11` ones, and a model whose download folder is missing is reported as skipped instead of passing silently. Noted: the bottles on the open top shelf stand about 0.2 m above the shelf's uprights.
- Not yet run in Unreal: `lookdev_build.py`, `staging_place.py`, the pictures and the house check.

## Open questions

- The owner's look at the room in Unreal (approve, or change pieces).
- Whether to re-render the step 6 wide still with the furnished room in its foreground.
- The wine bottles' transmission glass under software Lumen may look darker or flatter than in a path tracer.

## Next action

The owner pastes the Unreal lines (look-dev build, placement, pictures, house check), then walks the room in Play.

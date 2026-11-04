# Export snapshots

Each export lives in its own folder with a spec (selection rules and FBX settings), the FBX, and a record JSON. A house export is a folder of such groups plus a `groups.json`. The record holds the source .blend path and hash, scene, Blender version, objects with materials and bounds, FBX hash and header units/axes, check results, and an Unreal section that stays `not run` until an import is tested. Produce exports with `python3 scripts/run_fbx_export.py --spec <folder>/export-spec.json`; never hand-edit a record.

| Folder | Content | Status |
| --- | --- | --- |
| [pipe001-powder-room](pipe001-powder-room/export-record.json) | Ground-floor powder room, ground slab, 1 m cube | Blender-side checks passed; first UE 5.8.4 import passed ([unreal-import-check.json](pipe001-powder-room/unreal-import-check.json)); reimport not run |
| [pipe001-powder-room-v3.1](pipe001-powder-room-v3.1/export-record.json) | The same selection from v3.1, stable mesh names (S03) | Imported, edited and reimported; final check 8/8 ([unreal-verify-final.json](pipe001-powder-room-v3.1/unreal-verify-final.json)) |
| [house-v3.1](house-v3.1/groups.json) | The whole v3.1 house in 14 groups, one FBX each (S08, D018, D021) | All groups passed ([export-summary.json](house-v3.1/export-summary.json)); imported into `L_House` (S08); the garage door added (S09, D022); check 19/19 ([unreal-import-check.json](house-v3.1/unreal-import-check.json)). Export with `python3 scripts/run_house_export.py`, which lists the groups to reimport; see [UPDATE_RUNBOOK.md](../docs/UPDATE_RUNBOOK.md) |

Blender geometry remains authoritative. Exclude cameras, lights, cutaway review copies and duplicates unless the particular export deliberately needs them. Curve-based fixtures are converted to mesh in memory so a mesh-only export keeps them. Test 1 m → 100 cm in Unreal before transferring the complete house. Record the Unreal name mapping and reimport evidence alongside the folder.

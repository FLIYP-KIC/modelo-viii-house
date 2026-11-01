# Export snapshots

Each export lives in its own folder with a spec (selection rules and FBX settings), the FBX, and a record JSON. The record holds the source .blend path and hash, scene, Blender version, objects with materials and bounds, FBX hash and header units/axes, check results, and an Unreal section that stays `not run` until an import is tested. Produce exports with `python3 scripts/run_fbx_export.py --spec <folder>/export-spec.json`; never hand-edit a record.

| Folder | Content | Status |
| --- | --- | --- |
| [pipe001-powder-room](pipe001-powder-room/export-record.json) | Ground-floor powder room, ground slab, 1 m cube | Blender-side checks passed; first UE 5.8.4 import passed ([unreal-import-check.json](pipe001-powder-room/unreal-import-check.json)); reimport not run |

Blender geometry remains authoritative. Exclude cameras, lights, cutaway review copies and duplicates unless the particular export deliberately needs them. Curve-based fixtures are converted to mesh in memory so a mesh-only export keeps them. Test 1 m → 100 cm in Unreal before transferring the complete house. Record the Unreal name mapping and reimport evidence alongside the folder.

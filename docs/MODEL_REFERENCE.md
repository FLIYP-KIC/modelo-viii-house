# Model and drawing reference

## Source identity

Source PDF: assets/plans/Modelo VIII PDF - Santa Isabel.pdf, 19 pages. Title blocks: Modelo VIII, Montecentro, Carolina, September 2024. The owner confirmed the design despite the filename. Source hash is in assets/manifest.json; never edit the source PDF to reconcile a model issue.

Known architectural pages: A-1 floor plan, PDF page 2; A-3/A-4 elevations/sections, PDF pages 4/5; A-5 enlarged kitchen/laundry/bathroom plans/elevations, PDF page 6; A-6 door/window schedule, PDF page 7; A-7 stair detail, PDF page 8. These are 1-based page numbers. Confirm sheet labels on the actual page before new dimension work.

The complete 19-page sheet map (T-1, A-1…A-7, P-1…P-3, M-1, E-1…E-3, S-1…S-4), scales, visible engineer-sheet elements and the A-6 finish schedule are in [DRAWING_REGISTER.md](DRAWING_REGISTER.md). Open drawing questions are in [RFI.md](RFI.md). Note that P-1…P-9 in the plumbing legend are **fixture tags**, not sheet numbers.

## Geometry conventions

- Actual coordinates in metres, Blender `scale_length = 1`, Imperial display. Script dimensions are often entered in feet and multiplied by 0.3048.
- X runs left-to-right on the mapped plans; +Y goes from the front toward the rear; +Z is up. This is model orientation, not a verified compass bearing.
- A-1 drawing mapping: 18 PDF points = 1 ft. Ground plan origin uses PDF x 555.2; upper plan x 1290.92; y uses `(1186.76 - PDF_y) / 18` feet. See original build snippet and plan-vectors.json for historical provenance, not a substitute for source review.

| Reference | Feet | Metres | Unreal centimetres |
| --- | --- | --- | --- |
| Overall slab width | 25 ft 2 in | 7.6708 | 767.08 |
| Ground floor datum | 0 | 0 | 0 |
| Upper-floor top/finish datum | 8 ft 6 in | 2.5908 | 259.08 |
| Main roof top | 16 ft 11 in | 5.1562 | 515.62 |

Upper slab nominal thickness 6 in; roof slab nominal 5 in. Wall outlines use 4/6 in nominal widths. Parapet features have several heights; the roof-top datum is not the maximum height of every facade element. Current stairs use 15 equal risers; this remains a known reconciliation item.

## V2 fixture direction

| Assembly name | Intended facing | Source |
| --- | --- | --- |
| GF powder toilet v2 | +Y; tank at front wall | A-1 / A-5 |
| UF shared toilet v2 | -Y | A-1 / A-5 |
| Primary toilet v2 | +X; tank at left wall | A-1 / A-5 |
| Primary bidet v2 | +X | A-1 / A-5 |

Names and metadata preserve intent, but verify actual tank-to-bowl geometry as well. Primary vanity has two basins. Scheduled window module counts: D 13, E 2, F 3; A/B/C/G one assembly each, with A containing two glass panes. D module nominal size is 2 ft 6 in × 4 ft 6 in. Do not count a paired frame as one module.

## V3 corrections (plan S06a)

`assets/models/Modelo-VIII-reviewed-v3.blend` is built from the unchanged v2 master by `python3 scripts/run_build_v3.py --previews assets/previews`. The changes are scripted in `scripts/build_v3.py` and recorded per object in `evidence/v3/build-v3-record.json`. Every changed or new object carries a `fix_ref` property naming its finding.

- **Names:** existing object names, collections and material slots are kept. Fixture names keep their `v2` suffix because the audits address them by name.
- **Moved or resized:**
  - the kitchen return wall (F-01);
  - the storage-closet front and side walls and door 4 (F-02);
  - the carport piers (F-03), the display ground (F-04) and the master-bedroom partition (F-14);
  - the kitchen right base, its top and the fridge (F-15);
  - the shared-bath WC, the laundry sink and the master vanity (F-17);
  - window G and its sill (F-19); the front fascia, now the S-2 upturned edge (F-21);
  - the central partition (F-22), and the bedroom 1 door, turned into its hall-end opening (F-22).
- **Rebuilt as 6" boxes inside the outline:** the six roof parapets (F-20). Their meshes lost any UV map; S07 adds UVs.
- **Added:**
  - the bedroom 2 door (F-05);
  - the master WC door and a 4" jamb return (F-06);
  - the kitchen tall cabinet, wall cabinets, bulkheads and backsplash (F-15, F-16);
  - the shared-bath mirror and the laundry wire shelf (F-18);
  - a 1" head strip over window G (F-19).
- **Unused data:** the 1,510 data blocks v2 carried without any scene using them are purged, and new boxes have their origin at their centre.
- **Review scenes:** `Review - Ground floor` and `Review - Upper floor` are rebuilt from the corrected geometry, cut at 3'-3.6" above each floor as before.
- **Engineer-sheet elements (S06b):**
  - **Source and size:** the 169 elements of `evidence/v3/element-positions.json` are placed by `scripts/place_elements.py` as simple generic housings at their drawn plan positions.
  - **Collections:** `12 Lighting fixtures - E-sheets` (with empty `ies_profile`, `lumens` and `cct` for S14), `13 Plumbing - visible`, `14 Electrical devices - E-sheets` and `15 Mechanical - M-1 generic units`.
  - **Object properties:** each object carries its `element_id`, `label` (`per <sheet>`), `drawn_xy_m`, `position_axes` and `mount_note`.
  - **Heights the sheets do not give are `proposed`:** switches 4'-0", receptacles 1'-4" (3'-6" in wet rooms), meter and panel 5'-0".
  - **Added in this stage:** a `proposed` solar water heater (RFI-010) and the porch canopy that A-2 drains (F-23).
- **Not yet in v3:** the appliance models (S16).
- **Stale:** the separate presentation file `Modelo-VIII-marketing-tour-v2.blend`. The tour scene inside the master shares the corrected collections, but its staging was not re-checked against them.

## V3.1 export readiness (plan S07a)

The current master is `Modelo-VIII-reviewed-v3.1.blend`, made from v3 by `scripts/prepare_export.py`. Geometry is unchanged.

- **Names:** every mesh's data name equals its object name.
- **UVs:** architecture (collections 01–08 and 10) carries a world-space box projection at 1 UV unit = 1 m, so adjacent walls tile continuously. Other meshes without UVs got the same projection; the 26 fixtures that had UVs keep them.
- **Normals:** recalculated outward on closed meshes with positive volume. The two kitchen sink bowls are cavity bodies and keep their inward faces.
- **Removed:** two empty v2 meshes, `Entrance door wall | wall` and `UF porch bay front | wall`.
- **Material plan:** `exports/material-map.json` gives the planned Unreal material for each Blender material.

## Scenes and file ownership

- `Modelo VIII - Architectural Model`: full-height editable architecture.
- `Review - Ground floor`, `Review - Upper floor`: clipped snapshots for review. Regenerate after changes; they do not automatically update when original mesh data is replaced.
- `Marketing Walkthrough`: architecture collections linked within that file plus tour-only virtual staging, cameras and supplemental lighting.
- `Original scene - preserved`: starter context, not the current house.

Each saved .blend is independent. Open the master path from project.json. Preserve stable names and update export mappings when changing objects. Existing embedded notes/render paths may reference the originating workstation; repository paths and current status take precedence. Explicitly choose output paths before rendering.

## Scope limits

Two-storey visualization with four bedrooms, 2.5 bathrooms, carport, flat roof/parapets, schematic cabinetry/fixtures and virtual staging. Hidden reinforcement, detailed services, certified quantities, waterproofing assemblies and surveyed terrain are not complete. See BACKLOG.md for conflicts and archive/review-notes/ for the original review narrative.

# Backlog and unresolved questions

Statuses describe repository evidence, not assumptions about software installed elsewhere. Resolve a row with a drawing/product reference, owner decision or recorded test. Keep its history in a session record.

| ID | Status | Work / question | Evidence / completion condition |
| --- | --- | --- | --- |
| PIPE-001 | In progress | Confirm tools; one-room FBX import and reimport | Blender side done 2026-10-30. First UE 5.8.4 import done 2026-11-01: 1 m → 100 cm, slab 767.08 cm, Y flip and toilet facing confirmed, name mapping recorded (exports/pipe001-powder-room/unreal-import-check.json). Remaining: project location/template decision, stable mesh asset names, normals/glass review, door collision and an actual edit → reimport cycle |
| PLAN-001 | Proposed | Full-house build plan (docs/build-plan/) | S00 owner decisions recorded; tracker rows updated as sessions finish |
| DRAW-005 | Planned | Engineers' sheets not yet used (S-1…S-4, E-1…E-3, P sheets) | Drawing register and RFI list (plan S04), room audit (S05) |
| TOOL-001 | Planned | Vet and install AI/Unreal tooling (Epic Unreal plugin + engine MCP, re-review Blender MCP, scanner) | Register verdicts in TOOLING_SECURITY.md and smoke tests (plan S01) |
| LOOK-001 | Planned | Living/kitchen realism reference | Owner-visible comparison with PBR finishes, edge detail, realistic lighting and recorded performance |
| DRAW-001 | Unresolved | Door rough-opening vs leaf sizes | Reconcile A-6 (PDF 7), especially doors 1 and 4, against A-1 and details; no invented resolution |
| DRAW-002 | Unresolved | Stair rise annotations vs floor-to-floor | Review A-7 and sections; current 15 equal risers reach 8 ft 6 in; guard/underside/headroom remain schematic |
| DRAW-003 | Unresolved | Front glazing heads and roof/slab junction | Reconcile A-3/A-4 elevations/sections; preserve current uncertainty |
| DRAW-004 | Unresolved | Printed area totals disagree | A-1 2,319.87 sq ft vs key-plan 2,313.72 sq ft; square-metre figures also suspect; do not certify quantities |
| SITE-001 | Awaiting input | Actual location, north, boundaries, terrain | Obtain owner/site survey reference before claiming accurate grades or solar orientation |
| FIN-001 | Awaiting selection | Final finishes, appliance and fixture products | Record selected references and manufacturer sizes; current materials/products are generic |
| DETAIL-001 | Planned | Cabinet uppers, roof drainage/weatherproofing, guards | Source/detail review and modeled scope with explicit exclusions |
| TOUR-001 | Planned | Continuous interactive walkthrough | Player start, suitable eye height, openings/stairs collision test, reachable rooms |
| TOUR-002 | Planned | Final marketing cinematics | Approved look, native frame renders, complete decode and all-shot review; existing video is concept quality |
| PIPE-002 | Planned | Portable supported rebuild/export pipeline | Migrate historical snippets deliberately; validate from a clean project before calling reproducible |
| STORE-001 | Before large assets | Binary storage strategy | Select LFS/storage before large .uasset/.umap/texture additions; document terms and access |

Plan sessions that close these items:

| Item | Plan session(s) |
| --- | --- |
| STORE-001, FIN-001, SITE-001 | S00 decisions; STORE-001 applied in S02 |
| PIPE-001 | S03 |
| DRAW-001…004 | S04 (RFI list) and S06 (corrections once answered) |
| PIPE-002 | S09 |
| LOOK-001 | S11 |
| DETAIL-001 | S11–S13 |
| TOUR-001 | S17 |
| TOUR-002 | S19 |

Fixture issues fixed in v2 are recorded in CHANGELOG.md and archive/review-notes/revision-2-audit.md; reopening them requires new evidence, not a generic replacement script.

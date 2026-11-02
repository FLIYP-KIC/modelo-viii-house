# Drawing register

Source: `assets/plans/Modelo VIII PDF - Santa Isabel.pdf`, 19 pages, immutable (hash in assets/manifest.json). Built in plan session S04 on 2026-11-01 from the cover-sheet index (PDF page 1), each page's extracted text and a visual review of the rendered pages. PDF page numbers are 1-based.

Reproduce the page images and text with macOS's built-in PDFKit, which needs no download:

```sh
swift scripts/render_pdf_pages.swift "assets/plans/Modelo VIII PDF - Santa Isabel.pdf" work/drawings 2400
```

## Set identity

- **Title (T-1):** "Construction Drawings for: Montecentro House Model", a development of 54 single-family units.
- **Location in the title blocks:** Carr. 859 Km 1.0, Bo. Trujillo Bajo, Carolina, Puerto Rico.
- **Developer/owner:** APM Homes. **Designer and engineer of record:** Lopez Engineering Group.
- **Dates:** title blocks say SEPT/2024, drawn by L.D.A. Pages from A-1 onward also carry OGPe digital stamps dated 2024-12-11. Every revision table is empty.
- **Filename vs title block:** the PDF filename says "Santa Isabel". D001 records the owner confirming this design anyway; the actual lot is SITE-001.
- **Sheet size and scale:** 36 × 24 in (2592 × 1728 pt). At the 1/4" = 1'-0" plan scale, 1 ft is 18 PDF points, which confirms the unit basis in D002.

## Pages

Scale is the title-block or view scale read on the page. "Varies" means the views differ, so confirm the scale per view before measuring. **Used** means v1/v2 modelling relied on the page.

| PDF page | Sheet | Title | Discipline | Scale | What it controls in the model | Used | Review status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | T-1 | Title & location plan (index, location, flood and zoning maps, aerial, marketing rendering) | General | NTS | Set identity, sheet index, site context, the developer's look reference (rendering) | no | indexed 2026-11-01 |
| 2 | A-1 | First and second floor plan (room numbers 1–20, door and window marks, occupational area table) | Architecture | 1/4" = 1'-0" | Walls, openings, rooms, overall 25'-2" × 52'-5" ground and 52'-11" upper extents; source of D002 mapping | yes | used in v1/v2; DRAW-001, DRAW-004 |
| 3 | A-2 | Roof drainage plan, roof drain detail A, ridge detail B | Architecture | 1/4" = 1'-0", details NTS | Roof slopes, ridges, swales, roof drains, 18" × 18" splash blocks at grade, parapet outline | no | read in S05b: 9 drains, 8 splash blocks, 6" parapets (F-11, F-20) |
| 4 | A-3 | Elevations: frontal, rear, **right corner option**, **left corner option**; key plan | Architecture | 1/4" = 1'-0" | Facade openings and heights; levels (ground −0'-8", 2nd floor 8'-6", roof 16'-11", T.O.P. 17'-7" / 18'-0" / 19'-6"); "tile selected by developer"; exposed concrete texture | yes (A-3/A-4) | used for levels; corner options compared and window heights checked in S05b; RFI-003, RFI-005, RFI-006, RFI-008 |
| 5 | A-4 | Sections | Architecture | 1/4" = 1'-0" | Floor-to-floor, slab and roof thickness, interior heights | yes | used; DRAW-003 |
| 6 | A-5 | Kitchen, laundry and bathrooms blow-up plans and interior elevations | Architecture | varies (title block 1/4" = 1'-0") | Kitchen, laundry and bathroom layouts, fixture and cabinet positions, backsplash, finish ceiling level | yes | used in v2 (fixture directions, D003); kitchen, bathroom and laundry dimensions checked in S05b (F-15…F-18) |
| 7 | A-6 | Door and window schedules and details; **finish schedule** | Architecture | schedules; details NTS | Door types 1–9, window types A–G (counts D 13, E 2, F 3; A/B/C/G 1), bronze-painted aluminium frames; finish materials by room | yes (schedules) | used; DRAW-001; finish schedule newly read (RFI-009) |
| 8 | A-7 | Stair sections and details (first and second floor stair plans, sections A and B) | Architecture | views 1/2" = 1'-0" (title block 1/4") | Two-flight stair with a landing at riser 7, 11" treads, risers marked 6 7/8", 3'-0" guard, 8'-0" + 6" slab floor-to-floor | yes | used; DRAW-002 / RFI-002 |
| 9 | P-1 | First and second floor plumbing plan (legend P-1…P-9) | Plumbing | 1/4" = 1'-0" | Fixture tags (P-1 toilet, P-2 lavatory, P-3 shower, P-4 kitchen sink, P-5 washer, P-6 utility sink, P-7 refrigerator, P-8 water heater, P-9 bidet), hose bibs, cleanouts, water meter and valve box, roof vents, solar water heater connection, planting areas | no | positions tabulated in S05b (element-positions.json); RFI-010 |
| 10 | P-2 | Isometrics (cold and hot water, sanitary) | Plumbing | NTS | Hidden piping only | no | indexed; out of scope (D011, hidden) |
| 11 | P-3 | Plumbing notes and details | Plumbing | NTS | Fixture rough-in details | no | indexed |
| 12 | M-1 | A/C units floor and roof plans | Mechanical | 1/4" = 1'-0" plans; sections NTS | Wall-mounted air handlers (N.I.C.) in the living area and bedrooms; roof condensing units (N.I.C.); exposed conduit and drains at the roof | no | positions tabulated in S05b; OQ-1 answered (D017); RFI-012 |
| 13 | E-1 | Electrical floor plan; load centre schedule; notes A–E | Electrical | 1/4" = 1'-0" | Ceiling and wall light outlets, switches, receptacles, meter socket, kitchen hood box, carport motor box; bathroom wall lights above 6'-0" AFF | no | positions tabulated in S05b; RFI-006, RFI-007, RFI-012 |
| 14 | E-2 | Electrical low-voltage floor plan | Electrical | 1/4" = 1'-0" | Interconnected ceiling smoke detectors (SD), low-voltage outlets, junction boxes | no | positions tabulated in S05b (5 SD, 12 outlets) |
| 15 | E-3 | Electrical notes and details | Electrical | NTS | Mounting and device details | no | indexed |
| 16 | S-1 | Structural foundation plan and details (sections 1–6, columns 1–3, stair sections) | Structure | 1/4" = 1'-0", details 3/4" = 1'-0" | Footing and slab edges, columns 1–3, stair structure; overall 25'-2" and 2'-3" + 50'-2" | no | indexed; dimensions agree with the v2 slab (7.6708 m × 15.9776 m). S05b: columns 1–3 are thin wall columns (about 3–5" thick, 2'-9"–3'-9" long) inside block walls, not exposed |
| 17 | S-2 | Structural second floor plan and details | Structure | 1/4" = 1'-0", details 3/4" = 1'-0" | 6" slab, a 6" × 1'-4" upturned edge beam at the 2'-6" front cantilever (section 3, top 10" above the slab), stair opening, "non-structural volume" at the front | no | S05b: section 3 checked (ST-01, F-21); no dropped beam at the carport front (RFI-003) |
| 18 | S-3 | Structural roof plan and details | Structure | 1/4" = 1'-0" | Roof slab and beams | no | indexed; beams not read in S05b (spec `not_checked`) |
| 19 | S-4 | Structural notes and details | Structure | 1/4" = 1'-0" (title block) | General structural notes | no | indexed |

## Elements visible in the finished house, by discipline

D011 puts the visible E, P and S elements in scope. Positions come from diagrammatic sheets, so they carry the build plan's ±5 cm tolerance and a `per <sheet>` label. Counts and positions are in `evidence/v3/element-positions.json` (S05b); this list says what exists.

- **Electrical (E-1, E-2):**
  - ceiling light outlets in every room;
  - wall light fixtures (bathrooms, mounted above 6'-0" AFF);
  - exterior light outlets at the porch, the rear and the carport ceiling;
  - switches, receptacles (including GFCI at wet areas);
  - the meter socket at the front;
  - kitchen hood junction box;
  - carport motor junction box and control outlet;
  - ceiling smoke detectors, interconnected.
  The sheets give no fixture types: see RFI-007.
- **Plumbing (P-1):**
  - fixture positions P-1…P-9;
  - hose bibs at the rear and in the carport;
  - water meter and ball-valve box at the sidewalk;
  - cleanouts flush with the floor or grade;
  - roof vent pipes ("2" up to roof");
  - a solar water heater on the roof (connection only drawn; RFI-010);
  - the water heater in the laundry;
  - planting areas at the front, ground and second floor.
- **Roof drainage (A-2):**
  - roof drains at both side parapets;
  - leaders discharging onto 18" × 18" splash blocks at grade;
  - roof swales and ridges.
- **Structure (S-1…S-3):**
  - slab edges (6" floor slab);
  - edge beams and any dropped beams visible as soffits;
  - columns 1–3 where exposed;
  - the stair soffit;
  - the "non-structural volume" at the front;
  - exposed concrete texture (A-3).
  Reinforcement and footings are hidden, so they are out of scope.
- **Mechanical (M-1), not in D011's list:**
  - wall-mounted air-handler heads;
  - roof condensing units with exposed conduit and drains.
  Whether to model them is owner question OQ-1.

## Finishes the drawings do specify (A-6 finish schedule, PDF page 7)

| Area | Floor | Base | Walls | Ceiling |
| --- | --- | --- | --- | --- |
| Living, dining, family, kitchen, ½ bath, bedrooms, closets, laundry, hall, stair | Ceramic tile over cement bond | Ceramic tile 3" high, same as floor | 3/8" smooth cement plaster + paint | 3/8" smooth cement plaster + paint |
| Porch | Ceramic non-slip tile, similar to interior | Ceramic tile 3" | Plaster + paint | Plaster + paint |
| Bathroom, master bathroom | Ceramic tile; mosaic at the shower | Ceramic tile 3" | Plaster + paint; ceramic tile in the shower to 8'-0" | Plaster + paint |
| Carport, storage | Polished concrete | None | Plaster + paint | Plaster + paint |

The schedule adds: "All interior wall and ceiling will be painted in white 'mate' paint". Each row says the contractor submits products for the architect's approval, so no tile product, size or colour is specified. The front facade's upper volume is "tile selected by developer" (A-3). Products remain FIN-001, RFI-008 and RFI-009.

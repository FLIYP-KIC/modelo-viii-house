# Accuracy findings: v2 master against the drawings

Plan session S05 (part a), 2026-11-01, extended by S05b the same day ([part b](#part-b-s05b-detail-sheets-and-engineer-sheet-positions)). The part a text below is kept as written; part b re-ran every check.

- **Model:** `assets/models/Modelo-VIII-reviewed-v2.blend` (SHA-256 `56ac8340…`, unchanged by the audit), scene `Modelo VIII - Architectural Model`.
- **Command:** `python3 scripts/run_room_audit.py`, which reads `evidence/v3/room-expectations.json` (117 checks; tolerance ±1 cm on dimensions).
- **Report:** `evidence/v3/room-audit-v2.json`.
- **Sources:** dimension strings on A-1 (PDF page 2), A-3 (4), A-6 (7) and A-7 (8), and element presence from A-2, A-5, P-1, E-1, E-2 and M-1. See DRAWING_REGISTER.md.

## Summary

| Result | Count | Meaning |
| --- | --- | --- |
| ok | 95 | Within ±1 cm of the dimension string, or the element exists |
| wrong | 8 | The model differs from the dimension string (6 distinct issues) |
| missing | 14 | The drawings show an element the model lacks (12 E/P/M/roof or appliance items, 2 door leaves) |
| conflict in drawings | 6 RFIs | RFI-001…005 and RFI-011, unresolved; the model keeps the RFI defaults |

The house is accurate where it was first modelled:

- overall dimensions, every room's clear width and depth on both floors, the half bath, laundry, bathrooms and walk-in closets;
- all facade wall segments and window openings (D, C, F, G, A, E);
- levels: upper floor 8'-6", roof 16'-11", parapet 17'-7", 18'-0" and 19'-6";
- slab thicknesses, window sills and the stair tread.

The wrong items cluster around the stair-closet/carport block and two thin details.

## Findings

Each row says where the fix lands: S06 (Blender v3 corrections), S15 (site) or S16 (staging). Severity uses the build plan's terms.

| # | Checks | Area | Severity | Drawing says | v2 model has | Proposed fix |
| --- | --- | --- | --- | --- | --- | --- |
| F-01 | GF-20, GF-21 | Kitchen return wall (beside the sink) | wrong | 4" wall (A-1; vectors x 4.468–4.570 m); kitchen clear 9'-8" | 6" wall (x 4.468–4.621 m); kitchen 9'-6⅛" (−4.9 cm) | S06: make the wall 4" so the kitchen is 9'-8"; check the sink base and counter still fit |
| F-02 | GF-24, GF-25, GF-27 | Storage closet (8) and carport right bay | wrong | Closet clear 7'-1" × 3'-3". Closet front wall and door 4 at y 6.401–6.553 m, right wall at x 6.781–6.882 m (vectors). Carport right bay 21'-0" deep | Front wall and door 4 at y 6.096–6.248 m (aligned with the half-bath front); right wall at x 6.882–6.984 m. Closet 7'-5" × 4'-3"; carport right bay 20'-0" (−30.5 cm) | S06: move the closet front wall and door 4 back 1'-0", and the right wall 10 cm left. Re-check the under-stair wall heights against the stair soffit |
| F-03 | GF-30, GF-31 | Carport front piers | wrong | 10" deep (A-1) | 12" deep (+5.1 cm) | S06: 10" deep. Confirm the pier section against the S-1 column schedule first |
| F-04 | GF-42 | Site grade | wrong (presentation) | Ground level −0'-8" (A-3) | Display ground top −0'-8¾" (−1.9 cm) | S15 (or S06 if trivial): ground top at −0.2032 m |
| F-05 | PR-06 | Bedroom 2 entry door (type 6) | missing | Door 6 drawn at the hall (A-1) | 2'-8" opening, no leaf or frame | S06: add the door, 2'-6" leaf per the A-6 type 6 |
| F-06 | PR-07 | Master WC door (type 7) | missing | Door 7 at the master WC (A-1; A-6 lists two type-7 doors) | No door | S06: add the door, 2'-0" leaf per A-6 type 7 |
| F-07 | PR-08 | Water heater P-8 (laundry) | missing | P-1 | None | S06: place it per P-1, `per P-1` label |
| F-08 | PR-09 | Microwave and convection oven (N.I.C.) | missing | A-5 kitchen elevations | None | S06 tall cabinet housing (if drawn on A-5) + S16 appliance models as staging (D017). **Modelled in S16 step 3 (2026-12-05, D051): PR-09 ok** |
| F-09 | PR-10, PR-11, PR-12 | Hose bibs, water meter and valve box, roof vent pipes | missing | P-1 | None | S06: collection `13 Plumbing - visible`, positions per P-1 (±5 cm) |
| F-10 | PR-13 | Solar water heater (roof) | missing | P-1 connection only; RFI-010 | None | S06: proposed position per the RFI-010 default, labelled proposed |
| F-11 | PR-14 | Roof drains and splash blocks | missing | A-2 (drains at both side parapets, 18" × 18" splash blocks at grade) | Simplified roof finish only | S06: drains, leaders and splash blocks per A-2 |
| F-12 | PR-15, PR-16, PR-17 | Light fixtures, smoke detectors, meter socket, hood box, carport motor box | missing | E-1, E-2 | None | S06: collection `12 Lighting fixtures - E-sheets` (housings at E-1 positions; types per RFI-007 default) plus devices |
| F-13 | PR-18, PR-19 | A/C air handlers and roof condensing units | missing | M-1; D017 says model them as generic | None | S06: generic units at M-1 positions, `per M-1, generic` |

## Conflicts in the drawings (no fix until answered)

| RFI | Subject | Model keeps |
| --- | --- | --- |
| RFI-001 | Doors 1 and 4 are wider than their rough openings | The A-1 opening widths: door 1 opening 3'-8" (GF-35 ok against A-1) |
| RFI-002 | Stair risers 15 × 6⅞" against 8'-6" | 15 equal risers to 8'-6" (GF-41 ok) |
| RFI-003 | Front glazing heads and the roof/slab junction | v2 geometry |
| RFI-004 | Area table m² conversion | Not used for geometry |
| RFI-005 | Side facades exist only as corner options | v2 side facades: every opening measured matches A-1; which A-3 option they follow is not yet checked. S15 step 1 (2026-11-27): the owner's lot is an interior lot (no cross street within about 90 m), so neighbours stand on both sides; whether the developer builds the side windows there is still open |
| RFI-011 | Door counts: A-1 draws ten type-6 doors where A-6 lists nine; door 5 (2'-10") is scheduled but not located on A-1 | Doors as drawn on A-1 |

## Not checked in part a (moved to S05b)

These need more drawing reading than plan dimensions. They were listed in the spec's `not_checked` and carried to session S05b, which checked them (see part b):

- master bedroom clear depth (the A-1 12'-11" endpoints are unclear at plan scale);
- A-5 cabinet, counter and fixture positions;
- A-3/A-4 heights other than the levels above (window heads, parapet steps, DRAW-003);
- visible structure (beam soffits, columns, S-1…S-3);
- positions and per-room counts of E, P and M elements;
- which A-3 corner option the side facades follow.

## How to re-run

```sh
python3 scripts/run_room_audit.py --model <revision.blend> --output work/room-audit-<rev>.json
```

S06 runs this against v3 and must show F-01…F-07, F-09…F-21 resolved, or blocked by an RFI. F-08's appliance models arrive in S16 (built in S16 step 3, 2026-12-05: PR-09 ok, 287 ok and 1 wrong, ST-02, of 288 on v3 and v3.1). No `ok` row may regress.

## Part b (S05b): detail sheets and engineer-sheet positions

Plan session S05b, 2026-11-01. Same model, unchanged (SHA-256 `56ac8340…` before and after), same command.

- **Spec:** `evidence/v3/room-expectations.json` now holds 166 checks: the 117 from part a plus 49 new ones from A-1, A-2, A-3, A-5 and S-2. The checker gained a `center` face, so fixture centrelines can be measured, and an optional per-check tolerance (none is used yet).
- **Report:** `evidence/v3/room-audit-v2.json`, refreshed.
- **Element positions:** `evidence/v3/element-positions.json` lists 169 visible E, P, M and roof-drainage elements with model coordinates, room, mount and a `per <sheet>` label, for S06 to place. It is produced by `python3 scripts/tabulate_sheet_elements.py` from vector dumps of the sheets (`swift scripts/extract_pdf_vectors.swift`); see [VALIDATION.md](VALIDATION.md).

### Summary

| Result | Part a | Part b (all 166 checks) | New in part b |
| --- | --- | --- | --- |
| ok | 95 | 123 | 28 |
| wrong | 8 | 24 | 16 |
| missing | 14 | 19 | 5 |
| error | 0 | 0 | 0 |

The 117 part a rows gave the same results again. What matches, newly checked:

- the kitchen island (5'-2" × 3'-4"), both aisles (3'-3"), both counter depths (2'-1") and the 3'-0" counter heights;
- every fixture centreline in the half bath and the master bathroom, the shared-bath lavatory, the vanity heights (2'-6") and the shower glass (6'-0");
- the window heads (8'-0" above each floor), window C's sill and head, and window A's sill (9'-7") and head (16'-7");
- **the side facades against the A-3 "corner options" (RFI-005):** those two elevations are the house's right and left sides, and v2 matches both. The right side has C, G, F, F and D upstairs, at the A-1 positions to the centimetre, and no ground-floor windows. The left side has two D windows and two E windows upstairs and two D pairs plus the open porch downstairs. Whether an interior (non-corner) lot drops any of them is still RFI-005.

### New findings

| # | Checks | Area | Severity | Drawing says | v2 model has | Proposed fix |
| --- | --- | --- | --- | --- | --- | --- |
| F-14 | UF-52, UF-53 | Master bedroom / walk-in closet partition | wrong | Bedroom clear depth 12'-11" (A-1 string). The A-1 vectors put the partition's right part (x 5.385–7.518 m) at y 4.698–4.850 m; the bedroom 3 closet part stays at 4.623–4.775 m. Closet depth 5'-0" (scaled) | The whole partition at 4.623–4.775 m: bedroom 12'-8" (−7.6 cm), closet 5'-3" | S06: move `Master bedroom north partition \| wall.002` back 3" (7.5 cm), leaving the jog at the closet door |
| F-15 | K-09, K-10, K-11, K-12, K-15 | Kitchen right-hand run | wrong / missing | A-5 plan and elevation 2: counter 1'-7" past the sink counter, then a 2'-6" tall microwave/oven cabinet, then a 3'-2" refrigerator space (y 10.668–11.633 m), with a 1'-6" cabinet over it. Sink run 7'-7" from the 4" return wall | One 6'-7" base counter (to y 11.43 m) and a 2'-2" fridge from y 11.104 m; no tall cabinet. Sink run 7'-5" (follows F-01) | S06: rebuild the run per A-5 (counter, tall cabinet, fridge space); S16 places the appliances as staging (D017) |
| F-16 | K-13, K-14 | Kitchen wall cabinets and backsplash | missing | Elevations 1 and 2: wall cabinets 2'-6" high from 5'-0" to 7'-6", 1'-0" deep, along the sink wall and the right wall, a 6" bulkhead to the 8'-0" ceiling, and a backsplash between counter and cabinets | None | S06 (DETAIL-001): cabinets, bulkhead and backsplash per A-5 |
| F-17 | B-05, B-08, B-09 | Fixture offsets | wrong | Shared-bath WC centre 1'-3" from its partition; laundry utility sink centre 1'-3" from the corridor wall; master vanity 1'-10" deep (A-5) | 1'-4" (+2.5 cm); 1'-6" (+7.6 cm); 2'-0" (+5.1 cm) | S06: move the WC and the utility sink; make the master vanity 1'-10" deep |
| F-18 | B-15, B-16 | Mirrors and laundry shelf | missing | A-5 elevation 9 and others: mirrors over the lavatories (4'-4" high, top 1'-2" below the ceiling); elevations 10 and 11: a wire shelf at 5'-0" over the washer and dryer | None | S06, or S12 with the bathroom detail |
| F-19 | EL-07 | Stair window G | wrong | Sill 2'-11" above the second floor (A-3 right corner option, whose chain closes at T.O.P. 17'-7") | Sill 3'-0" (+2.5 cm); head 16'-6" | S06: lower G by 1" |
| F-20 | RF-06…RF-09 | Roof parapets | wrong | 6" parapets inside the 25'-2" outline, outer face flush with the slab edge (A-2) | 4⅛" parapets centred on the slab edge, standing 2" proud | S06: 6" parapets, outer faces flush; re-check the drain positions against them |
| F-21 | ST-01 | Front edge of the second-floor slab | wrong | S-2 section 3: the slab cantilevers 2'-6" with a 6" × 1'-4" upturned edge beam, top 10" above the slab (9'-4"). P-1 marks the cantilever as planting | Fascia from 8'-0" to 9'-0" (−10.2 cm at the top); no planter | S06: upturned edge to 9'-4"; planter soil and plants in S15. A-3's front band to 9'-7" (finish) is part of RFI-003 |

Earlier findings, now with positions from `element-positions.json`:

- **F-07:** the water heater P-8 is drawn 0.13 × 0.35 m against the laundry's right wall (centre x 7.56, y 11.08); E-1 gives it a 30 A circuit. Its type is not stated.
- **F-09:**
  - 2 hose bibs: the rear terrace wall and the carport face of the left pier;
  - 2 floor or grade cleanouts: the rear terrace and the site connection;
  - 6 wall cleanouts;
  - the water meter and ball-valve box, beyond the sidewalk (site, S15);
  - 4 vent risers "up to roof": kitchen, half bath, laundry and master bath stacks. Their roof exits are inferred directly above.
- **F-10:** the cold-water riser to the solar heater runs up the right wall at the laundry closet (x 7.58, y 11.96). The collector itself is not drawn (RFI-010).
- **F-11:** 9 roof drains (3 per side parapet, 2 at the front corners, 1 at the low roof by the front-left step, labelled TO GRADE) and 8 splash blocks at grade. A-2 also draws a ridge on the centreline (+3") with swales falling to each drain; v2's roof finish is flat.
- **F-12:**
  - 29 light outlets: 23 ceiling and 6 wall (the half-bath and two upstairs vanity walls under note E, both stair walls, and the carport pier outside);
  - 29 switches, 37 duplex receptacles and 3 special-purpose outlets (the 50 A range outlet at the island, the 30 A water-heater and the dryer outlets in the laundry);
  - 5 interconnected smoke detectors: the living room, bedrooms 1–3 and the master bedroom;
  - 12 low-voltage outlets (T.V. where labelled);
  - the meter socket, the 200 A load centre (on the kitchen face of the living-room nib) and 5 junction boxes (carport motor and its control, kitchen hood, two service boxes).
- **F-13:** 6 wall-mounted air handlers (dining/living, family, bedrooms 1–3, master bedroom), each drawn 1'-0" × 3'-3", and 6 roof condensing units drawn directly above them.

### Per-room counts

From `evidence/v3/element-positions.json`. The open ground floor is split at A-1's room labels, so items near those lines are approximate. "Other" lists everything else in that room.

| Floor and room | Lights | Switches | Receptacles | Smoke det. | Low-voltage | A/C heads | Other |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GF, Carport (7) | 2 | 1 | 2 |  |  |  | carport motor junction box and its control box; hose bib; 2 service junction boxes |
| GF, Dining room (3) | 1 | 2 | 2 |  |  | 1 |  |
| GF, Exterior | 2 |  | 1 |  |  |  | meter socket; hose bib; 2 grade cleanouts; water meter; ball-valve box; 8 splash blocks |
| GF, Family room (4) | 1 | 1 | 3 |  | 2 | 1 |  |
| GF, Half bath (6) | 1 | 1 | 1 |  |  |  | wall cleanout; vent riser |
| GF, Kitchen (5) | 1 | 2 | 5 |  |  |  | 2 wall cleanouts; hood junction box; range outlet |
| GF, Living room (2) | 3 | 6 | 5 | 1 | 2 |  | load centre |
| GF, Porch (1) | 1 |  |  |  |  |  |  |
| GF, Stair (17) | 1 | 1 |  |  |  |  | vent riser (in the kitchen-stair wall) |
| GF, Storage closet (8) | 1 | 1 | 1 |  |  |  |  |
| UF, Bedroom 1 (9) | 1 | 1 | 3 | 1 | 2 | 1 |  |
| UF, Bedroom 2 (10) | 1 | 1 | 3 | 1 | 2 | 1 |  |
| UF, Bedroom 3 (11) | 1 | 1 | 4 | 1 | 2 | 1 |  |
| UF, Walk-in closet, bedroom 2 | 1 | 1 |  |  |  |  |  |
| UF, Walk-in closet, bedroom 3 |  |  |  |  |  |  | wall cleanout; vent riser (master bath stack) |
| UF, Closet (19) |  |  |  |  |  |  | solar cold-water riser |
| UF, Hall (18) | 2 | 2 |  |  |  |  |  |
| UF, Laundry (14) | 1 | 1 | 1 |  |  |  | water heater and its outlet; dryer outlet; wall cleanout; vent riser |
| UF, Bathroom (15) | 2 | 2 | 1 |  |  |  | wall cleanout |
| UF, Stair (17) | 1 | 1 |  |  |  |  |  |
| UF, Master bedroom (12) | 1 | 1 | 4 | 1 | 2 | 1 |  |
| UF, Master walk-in closet | 1 | 1 |  |  |  |  |  |
| UF, Master bathroom (16) | 3 | 2 | 1 |  |  |  |  |
| Roof |  |  |  |  |  |  | 6 condensing units; 9 roof drains |

### Conflicts found in part b (no fix until answered)

| RFI | Subject | Values | Model keeps |
| --- | --- | --- | --- |
| RFI-003 (extended) | The front roof volume | A-3's right elevation and A-4 sections A and B draw a 19'-6" volume running about 20'-11" back along the right side and about 13'-2" wide. A-2 and v2 show only the 8'-10" front facade with a 5'-0" return | v2 geometry |
| RFI-003 (extended) | The carport front | A-3 dims the carport opening 7'-1" high under a 1'-0" band (ST-02). S-2 section 3 has no dropped beam: the slab bottom is at 8'-0", where v2's beam sits | v2 geometry (8'-0") |
| RFI-003 (extended) | The front band | A-3's band reaches 9'-7"; S-2's upturned edge reaches 9'-4" (F-21) | S06 builds the S-2 structure; the finish height waits for the answer |
| RFI-012 (new) | A/C units against circuits | M-1 draws six air handlers (two on the ground floor) and six roof units. E-1's load-centre schedule has A/C circuits only for the master bedroom and bedrooms 1–3 | Model all six M-1 units (D017) |
| RFI-013 (new) | Kitchen–stair wall | A-5 dims it 5" (its 2'-6" chain = 5" wall + 2'-1" counter); A-1 dims it 6" (GF-22) | A-1's 6" |

### Still not checked, with reasons

The spec's `not_checked` list now gives a reason for each remaining item:

- the side walls of an interior lot (blocked on RFI-005);
- the right-side 19'-6" volume, the entry-bay glazing and the tiled volume's lower edge (RFI-003);
- the stair soffit, waist and guard (schematic under RFI-002);
- S-3 roof beams and S-1 column sizes. Columns 1–3 sit inside block walls, and S-3 was not read for dropped beams;
- device mounting heights (E-3 not read).

## S06a: v3 corrections and one more finding

Plan session S06a, 2026-11-01. It built `assets/models/Modelo-VIII-reviewed-v3.blend` from the unchanged v2 master with `python3 scripts/run_build_v3.py --previews assets/previews`; v2's SHA-256 is still `56ac8340…`. Each correction is a named step in `scripts/build_v3.py`, recorded per object in `evidence/v3/build-v3-record.json`.

### Found while fixing

| # | Checks | Area | Severity | Drawing says | v2 model has | Fixed in v3 |
| --- | --- | --- | --- | --- | --- | --- |
| F-22 | UF-54, UF-55 | Bedroom 1 and 2 doors, central partition | wrong | A-1 vectors: the central partition (x 3.404–3.556 m) runs unbroken to the hall end (y 11.914 m). The bedroom 1 and bedroom 2 doors sit side by side across the hall end, each swinging into its bedroom with the hinge at the partition | The partition stops at y 12.726 m. The bedroom 1 door is turned sideways in that gap, and both real openings are empty (bedroom 2's leaf was F-05) | Partition extended; bedroom 1 door turned into its opening; bedroom 2 door added as its mirror image |
| F-06 (extended) | UF-56 | Master WC wall | wrong | A-5: the wall runs 2'-9" from the exterior wall, then a 2'-3" opening for door 7 and a 4" return (A-1's vectors end the wall at x 2.400 m) | The wall runs the full 5'-4" across the opening | Wall shortened to 2'-9"; door 7 and the 4" return added |

### Results

The spec now has 169 checks (UF-54…UF-56 added).

| Model | ok | wrong | missing | Report |
| --- | --- | --- | --- | --- |
| v2 (unchanged) | 123 | 27 | 19 | `evidence/v3/room-audit-v2.json` |
| v3 | 156 | 1 | 12 | `evidence/v3/room-audit-v3.json` |

- **Fixed:** 33 checks, covering F-01…F-06 and F-14…F-22. No row that was ok on v2 changed status or value.
- **Master audit:** `python3 scripts/run_blender_audit.py --model assets/models/Modelo-VIII-reviewed-v3.blend --output evidence/v3/master-audit.json` passed 25 of 25 checks: slab, levels, WC facings, basins and window modules.
- **Still open on v3:**
  - **ST-02** (carport opening 7'-1" on A-3 against S-2's flush slab edge): a drawing conflict, RFI-003.
  - **11 presence checks (PR-08, PR-10…PR-19):** the engineer-sheet elements F-07 and F-09…F-13, placed in S06b from `evidence/v3/element-positions.json`.
  - **PR-09:** the microwave and oven models (F-08), staging for S16. Their tall cabinet housing is in v3 (K-15).
- **Visual check:**
  - the rebuilt review scenes and `assets/previews/house-*-floor-v3.png`;
  - background close-ups of the hall-end doors, master bath, storage closet, kitchen, master WC door, roof parapets and front facade, compared with A-1, A-2, A-5 and S-2.

  These are review images, not accuracy evidence.
- **Known limitation, unchanged:** the stair landing is a solid block from the floor, so it fills the part of the storage closet beneath it (x 6.426–6.781 m). The stair stays schematic under RFI-002.

## S06b: engineer-sheet elements in v3

Plan session S06b, 2026-11-01. The v3 build (`python3 scripts/run_build_v3.py --force --previews assets/previews`) now also runs `scripts/place_elements.py`. It places the 169 elements of `evidence/v3/element-positions.json`, plus a `proposed` solar water heater, as generic housings. v2 is still unchanged.

### Found while placing

| # | Checks | Area | Severity | Drawing says | v2 model has | Fixed in v3 |
| --- | --- | --- | --- | --- | --- | --- |
| F-23 | PR-20 | Porch canopy | missing | A-2 draws a low roof over the 4'-2" × 5'-6" porch, drained by A2-015 "to grade". A-3's left corner option shows a band over the open porch, 8'-1"–9'-7". E-1 puts a ceiling light there | Nothing over the porch (the upper slab and roof stop at the step) | Canopy x −0.046–1.270 m, y 4.267–5.944 m, 8'-1"–9'-7"; thickness provisional (RFI-003) |

### Placement rules

- **Lights and ceiling devices:** under the surface found by a ray cast upward from the element.
- **Floor and grade items:** on the surface found downward.
- **Roof items:** on the main roof finish, with the whole footprint on it, kept 1 cm inside the 6" parapets and 2 cm clear of other roof items. The step drain A2-015 sits on the porch canopy.
- **Side-by-side devices:** devices that would overlap on one wall face (for example a receptacle next to a T.V. outlet) are ganged side by side (7 pairs), at most 4.1 cm from their drawn spot.
- **Wall items:** on the long face of the nearest wall piece at their height, on the symbol's side, clamped to fit the piece.
- **Heights:**
  - from the sheets where given: wall lights above 6'-0" (E-1 note E), set at 7'-2" (2.2 m) to clear the 6'-10" mirror top; the water heater outlet at 6'-6";
  - otherwise `proposed`: switches 4'-0"; receptacles 1'-4" (3'-6" in kitchen, baths and laundry); meter and panel 5'-0"; A/C heads with their tops 6" below the ceiling.

### Position check (EP-01)

All 169 elements are placed within ±5 cm of their table rows on every axis checked, all are within 0.9 m of their drawn spot, and every ID is unique; on v2 the check reports them missing. Wall items are checked along their wall only. Seven moved to fit and have no checked axis:

| Element | Why it moved |
| --- | --- |
| E1-033 (half-bath wall light) | Drawn over window F; moved 0.18 m along the wall to the solid piece |
| E1-084 (upper stair wall light) | Drawn over window G; moved 0.40 m |
| E1-087 (master vanity wall light) | Drawn over window E; moved 0.69 m to the wall between the two E windows |
| E1-070 (bedroom 3 receptacle) | Drawn at the glazed bay; moved 0.47 m to the nearest solid piece |
| E1-095 (hall 3-way switch) | Drawn past the end of the bedroom 3 hall wall; moved 0.70 m onto it |
| E1-098 (stair 3-way switch) | Drawn past the end of the closet partition; moved 0.12 m. **Superseded 2026-11-04:** the partition's missing 3'-2" piece was added (F-25), and the switch now sits at its drawn spot |
| A2-015 (porch roof drain) | Drawn on the step parapet; moved 0.15 m and 0.35 m so its whole footprint is on the canopy |

Five roof items moved on one axis and stay checked on the other:

- **Clear of the front frame and entry-bay cap:** drains A2-013, A2-016 and A2-017, 5–10 cm in y.
- **Inside the parapet:** the solar riser stub P1-015, 8 cm in x.
- **Off drain A2-011:** the A/C unit M1-006, which M-1 draws at the drain's spot; moved 23 cm in x.

### Results

| Model | Checks | ok | wrong | missing |
| --- | --- | --- | --- | --- |
| v2 (unchanged) | 171 | 123 | 27 | 21 |
| v3 after S06a | 169 | 156 | 1 | 12 |
| v3 after S06b | 171 | 169 | 1 | 1 |
| v3 after the stair review (2026-11-04) | 175 | 173 | 1 | 1 |

- **Still open:**
  - ST-02 (carport opening; RFI-003);
  - PR-09, the microwave and oven models (F-08), staging for S16.
- **No regressions:** no row changed status or value between the S06a and S06b v3 reports.
- **Master audit:** 25/25.

## Stair review (2026-11-04): three errors from the owner's walkthrough

The owner noticed two problems while walking through the house in Unreal: something standing on the stair landing, and an opening on the left at the top of the second flight. Checking the stair against A-1 (PDF page 2) and A-7 (page 8) confirmed both and found a third. All three were already in v2 and were not caught by S05 or S06: the S05 checks measured the stair's treads and widths, not its walls and guards, and F-02 had asked for the under-stair wall heights to be re-checked against the stair, which was never done. The owner approved fixing all three the same day (D024).

| # | Checks | Area | Severity | Drawing says | v2 model has | Fixed in v3 |
| --- | --- | --- | --- | --- | --- | --- |
| F-24 | GF-43 | Storage closet (8) right wall, under the landing | wrong | A-7 section A: the closet's 4" right wall stops under the landing slab, 3'-7" above the ground floor, with an empty void beyond | The wall stands 5'-0" high (x 6.781–6.882 m since F-02), so its top 0.315 m stands on the landing, across the half where the second flight starts | Top lowered to 3'-7"; inside the solid landing block it is now hidden |
| F-25 | UF-57, UF-58 | Wall between the stair and the walk-in closet (13) | missing | A-1 and A-7: one continuous wall, chain 4" + 3'-2" + 6'-6", the 3'-2" piece in concrete block | The 3'-2" piece is absent: a full-height opening (x 4.572–5.537 m) from the top of the second flight into the walk-in closet, whose floor ends at the open stairwell | Piece added, 6" thick like its neighbours, floor to ceiling. The stair 3-way switch E1-098, drawn on it, now sits at its drawn spot (RFI-015) |
| F-26 | UF-59 | Guard between the two flights | missing | A-7 plan: a 4" divider between the flights, from the hall end to the landing. Sections A and B: a solid guard whose top runs 3'-0 3/4" above the nosings, rising from the landing | Only the closet rear wall, flat-topped at 1.097 m. The second flight's open side drops to the first flight with no guard, and from the first flight one sees into the closet under the second flight | A 4" plastered guard wall (y 7.545–7.646 m) from the landing edge (x 6.426 m) to the hall-end rail (x 4.470 m), standing on the closet rear wall, its top 3'-0 3/4" above the nosing line (2.315 m at the landing end, 3.524 m at the top; UF-59 checks the top, and ray casts at treads 8–14 measured 0.934 m above each nosing). It also closes the closet from the first flight and fills the 4" slot beside the closet left wall's end. The hall-end rail stays as v2 modelled it (RFI-016) |

Each fix is a step in `scripts/build_v3.py` (`fix_closet_side_wall`, `fix_stair_closet_wall` before the engineer elements, `fix_stair_guard` after them). The landing stays a solid block from the floor and the stair's soffit and waist stay schematic under RFI-002.

## S11 living/kitchen review (2026-11-05): three findings in the reference area

Found in S11 step 1 while comparing the living, dining and kitchen with A-5 (PDF page 6, read at 7200 px) and A-6 (page 7), and in the step 1 pictures (`evidence/unreal/2026-11-05-s11/`). All three were already in v2. The owner approved the fixes on 2026-11-06 (D026), and S11 step 2 made them in `scripts/build_v3.py` (`room_detail.py`); Unreal receives them by a reimport of groups 01, 02, 03 and 09.

| # | Checks | Area | Severity | Drawing says | v3.1 model had | Fixed in v3 (S11 step 2, the Blender half of plan task 1) |
| --- | --- | --- | --- | --- | --- | --- |
| F-27 | K-01…K-04, K-16…K-18 | Kitchen island | wrong | A-5 plan: the island outline is 5'-2" × 3'-4", with an inner line about 1'-3" in from the family-room side and 1" from the aisle side. Elevation 4: a cabinet about 2'-0" deep under a 3'-4" top that overhangs on the family-room side. No dimension is written for the cabinet or the overhang (crops: `evidence/drawing-crops/A5-kitchen-plan-hi.png`, `A5-elevation-4-hi.png`) | A full-depth cabinet, 1.575 × 1.016 m, under a top only 1.7 cm larger on each side. K-02 checked the cabinet against the 3'-4" outline, so it passed | Fixed as proposed: the top keeps the outline (x 4.316–5.891, y 10.414–11.430 m); the cabinet is 5'-0" × 2'-0" (x 4.341–5.865, y 10.439–11.049 m), leaving the 1'-3" overhang. K-01…K-04 now measure the top, K-16…K-18 the cabinet. Stays `provisional` until a drawing gives the dimension |
| F-28 | — (build record) | Ceilings, whole house | wrong | A-6: ceilings in 3/8" smooth cement plaster with white matte paint, everywhere including the carport | The ceilings are the slabs' undersides (`Upper floor slab \| 6 in`, the roof slab), whose only material is `Concrete`, so Unreal shows form-work concrete (`MI_Concrete_Exposed`) | Fixed: the slabs' downward faces (2 on the upper slab, 1 on the roof slab) take `Warm white plaster`, using the upper slab's empty second slot; no geometry moved. The upper slab's stair-well edges stay `Concrete` (S12) |
| F-29 | FN-01, FN-02 | Living, dining, family room, kitchen (and every room A-6 lists) | missing | A-6: a ceramic tile base 3" high, same as the floor, in the living, dining, family room, kitchen, half bath, bedrooms, closets, laundry, hall, stair and porch | No base anywhere; the floor tile meets the plaster directly | Fixed for the S11 rooms: five `Tile base \| …` runs in the floor tile, 3" high on the floor finish and 12 mm proud, mitred at the corners and stopping at door jambs, cabinets and the refrigerator. The other rooms follow in S12 |

## S11 step 3 pictures (2026-11-09): one finding in the kitchen

Found in the step 3 pictures (`evidence/unreal/2026-11-09-s11-step3/six-views-before-after.jpg`, sink wall) once the bowls lost their mirror finish: the bowls' floors show oak. Fixed the same day (D027).

| # | Checks | Area | Severity | Drawing says | v3.1 model has | Status |
| --- | --- | --- | --- | --- | --- | --- |
| F-30 | — (pictures; export record, group 09) | Kitchen sink base under the double bowl | wrong | A-5 elevation 1: the double sink in the stone top, with two doors centred on the bowls (room_detail.py). No drawing note covers the cabinet's inside; a sink base is open under its bowls in practice | The rebuilt cabinet body (`Kitchen sink base`, D026) is solid up to 0.8687 m, while `Kitchen sink v2 \| bowl 1` and `bowl 2` go down to 0.7772 m. The body's top face cuts through both bowls about 4.6 cm below the worktop, so the bowls read about 5 cm deep instead of about 14 cm, with an oak floor | Fixed 2026-11-09 (D027): the body is cut away under the bowls (`room_detail.py`, `build_v3.py`); both masters rebuilt, group 09 exported and reimported; the bowls show full depth ([sink before and after](../evidence/unreal/2026-11-09-s11-step3/f30-sink-before-after.jpg)) |

## S11 step 7 (2026-11-11): the half bath's door, found by the owner

The owner saw in Unreal that the half bath's wall facing the hall "doesn't look right": an opening with no door. Compared with A-1 (PDF page 2) and A-5's half bath plan, door 7 was in the wrong wall. The fault was already in v2. The room audit measured the bath's size (GF-36, GF-37) and the passage (GF-38), never which wall holds the door; GF-44…GF-48 now do, including the hinge side. The owner approved the fix on 2026-11-11 (D033).

| # | Checks | Area | Severity | Drawing says | v3.1 model had | Fixed in v3 |
| --- | --- | --- | --- | --- | --- | --- |
| F-31 | GF-44…GF-48 | Half bath (6), door 7 | wrong | A-1 dimensions the right side 2'-9" (the 6" front wall and 2'-3" of right wall), a 2'-3" opening and the 4" rear wall, and draws door 7 in that opening: hinged at the rear, its leaf opening into the bath against the rear wall. The rear wall is solid across the 5'-6" (crops: `evidence/drawing-crops/powder-plan.png`, `A5-powder.png`). E-1 puts the half bath's switch beside the opening (E1-051) | Door 7 stood in the rear wall (x 2.870–3.556 m), facing the living room; the rear wall stopped at x 2.870 m and the right wall's opening (y 6.934–7.620 m) was empty, a full-height gap to the hall. The opening likely came from reading the drawn open leaf, along the rear wall, as a door in it | Fixed (`fix_powder_door` in `build_v3.py`, after F-06, which copies door 7 to the master WC from its v2 place): door 7's six parts turned 90° into the right wall's opening (frame y 6.934–7.620 m on the wall's centre line, hinge at the rear, handle at the front); the rear wall runs to x 3.556 m; the living room's tile base (F-29) continues along it and around its corner to the opening. Both masters rebuilt; groups 01 and 06 exported and reimported in Unreal (house check 19/19); the owner approved it in Unreal ([door from the hall](../evidence/unreal/2026-11-11-s11-powder-door/powder-door-from-hall-1280.jpg)) |

## S11 step 7 (2026-11-11): the door check

After F-31, every door of the exported house was compared with A-1 (PDF page 2): its frame drawn over the plan, and its
hinge end (the end away from the handle) against the drawn swing (the arc's centre is the hinge). 9 of 16 match; the 7
below do not, and 15 have the gap in F-39. All came from v2; the room audit had checked door positions and
widths, not which wall holds a door or which way it is hung. Record and crops:
[door-check.json](../evidence/unreal/2026-11-11-s11-step7/door-check.json),
[the seven doors](../evidence/unreal/2026-11-11-s11-step7/door-check-7.png). The owner chose to fix them on 2026-11-12
("Fix the doors now", D035, DOOR-001): fixed in `build_v3.py` and checked by GF-49…GF-54 and UF-60…UF-89. Before the fix
32 of those 36 checks were `wrong`; GF-53 (door 4's head) was right, and UF-63, UF-69 and UF-72 passed on the old model
only because they measure along the new walls (UF-60…UF-62, UF-65 and UF-71 catch those doors). Reimported in Unreal
(groups 04, 06, 07, 09 and 14; house check 19/19) and approved by the owner on 2026-11-12, with F-40 and F-41 below.

| # | Checks | Area | Severity | Drawing says | v3.1 model had | Fixed in v3 |
| --- | --- | --- | --- | --- | --- | --- |
| F-32 | UF-60…UF-64 | Bedroom 3 (11), entry door | wrong | A-1 puts the door in bedroom 3's rear wall at the hall end: opening x 2.591–3.404 m at y 10.058–10.160 m (2'-8"), hinged by the hall wall (x 3.404 m), its leaf opening into the bedroom along that wall. The hall wall is solid from y 10.16 m forward | The door in the hall wall (x 3.458–3.501 m, y 9.347–10.160 m), opening onto the 3'-0" hall; the rear wall's opening is an empty full-height gap. The same misreading as F-31: the drawn open leaf taken for a door in the wall it lies along | Fixed (`fix_bedroom_3_doors`): the door's six parts turned 90° into the rear wall's opening (frame x 2.591–3.404 m, y 10.088–10.131 m, hinge at x 3.404 m); the hall wall runs to y 10.160 m. E-1's hall switch E1-095 now stands at its drawn place on it |
| F-33 | UF-65…UF-70 | Bedroom 3's walk-in closet (13), door | wrong | A-1 enters the closet from bedroom 3, through its rear wall: chain 3'-8" + 4'-4" + 2'-8" + 6", so the wall runs x 1.270–2.591 m and the opening x 2.591–3.404 m at y 6.452–6.553 m, hinged by the hall wall, opening into the closet. The hall wall is solid | The door (`Interior door \| Bedroom 3 wardrobe`) in the hall wall (y 4.775–5.588 m), entered from the hall; the closet's rear wall runs to x 2.794 m (8" long), leaving a 0.61 m gap | Fixed (`fix_bedroom_3_doors`): the door turned into the rear wall's opening (frame x 2.591–3.404 m, y 6.481–6.524 m, hinge at x 3.404 m); the rear wall stops at x 2.591 m; the hall wall runs from y 4.775 m; the closet's three shelves stop at x 2.508 m, 8 cm short of the opening as they were of v2's wall end. A-1's dashed outline in the closet suggests the shelves belong along its left and front walls: left for S12 (D035) |
| F-34 | UF-71…UF-75 | Master bedroom (12), entry door | wrong | A-1's chain at the hall's front end: 6" + 4" + 2'-8" + 4", so the opening is x 3.658–4.470 m, hinged at x 4.470 m (by the closet's 4" wall), swinging into the hall | Opening x 3.556–4.369 m, 4" too far left (against the hall's 6" wall), hinged at x 3.556 m | Fixed (`fix_master_bedroom_door`): the door 4" right, frame x 3.658–4.470 m, rehung from its right jamb; the walls each side follow it |
| F-35 | GF-49 | Door 3, carport entrance | wrong (hand) | Hinged at x 4.521 m, by the storage closet's 4" wall, opening toward the rear | Hinged at x 3.556 m (handle at the closet end) | Fixed (`fix_door_hands`): the handle moved to the left end |
| F-36 | UF-76 | Master bathroom (16), door | wrong (hand) | Hinged at the rear (y 4.623 m), its leaf opening into the bath along the rear wall | Hinged at the front (y 3.810 m) | Fixed (`fix_door_hands`): the handle moved to the front end |
| F-37 | UF-77 | Laundry (14), door | wrong (hand) | Hinged at the rear (y 11.914 m), its leaf opening into the laundry along its rear wall | Hinged at the front (y 11.101 m) | Fixed (`fix_door_hands`): the handle moved to the front end |
| F-38 | UF-78 | Bedroom 2's walk-in closet (13), door | wrong (hand) | Hinged at x 1.880 m, opening into the closet | Hinged at x 1.067 m | Fixed (`fix_door_hands`): the handle moved to the left end |
| F-39 | GF-50…GF-54, UF-79…UF-89 | 15 of the 16 doors (all but door 4) | gap | A-6 schedules 8'-0" rough openings, up to the slab; door 1's unit is 7'-10" (RFI-001). The 2" over a door is the frame's head and trim | The frames top at 2.388 m (upstairs 4.978 m) under the slab at 2.438 m (5.029 m) and nothing fills the 5 cm: an open slit through the wall above each door, across its opening. Door 4's frame reaches the slab | Fixed (`fix_door_heads`): the 15 frame heads reach the slab's underside (2.438 m; upstairs 5.029 m) |

## DOOR-001 (2026-11-12): every door measured against its drawn swing

The owner asked whether every door is in the exact place the drawings give. The door check above compared frames with
A-1 by eye; this time each hinged door's swing arc was measured from A-1's vectors (`assets/plans/plan-vectors.json`):
its centre is the drawn hinge, its radius the drawn leaf. A-1 centres every swing 1 1/2" inside its opening, at the
jamb, so a door in its drawn place reads 3.8 cm inside, with an opening 3" wider than the drawn leaf. After F-32…F-39,
10 of the 14 hinged doors read so to within 2 mm, on their walls' lines. The master WC door reads 10 cm off: A-1's
small plan and A-5's written chain disagree there, and the model follows A-5 (F-06). Door 1's hinge reads so, but its
opening is A-1's written 3'-8" with a 3'-0" leaf drawn in it (RFI-001). The two sliding doors (2 and 4) have no swing;
their widths are A-1's 10'-8" and 3'-0". The other two are F-40 (the master walk-in closet's swing 3" behind its
frame's line) and F-41 (the laundry opening 1" narrower than its drawn leaf, not 3" wider). The owner chose to fix both before approving DOOR-001 ("Fix both now", D036); group 07 was reimported (house check
19/19) and the owner approved all the doors in Unreal the same day ([pictures](../evidence/unreal/2026-11-12-door-001/doors-unreal-lit-final.jpg)).
Record: [door-arc-check.json](../evidence/unreal/2026-11-12-door-001/door-arc-check.json); crops:
[master closet door](../evidence/drawing-crops/master-closet-door.png), [laundry door](../evidence/drawing-crops/laundry-door.png) and [on A-5](../evidence/drawing-crops/A5-laundry-door.png).

| # | Checks | Area | Severity | Drawing says | v3.1 model had | Fixed in v3 |
| --- | --- | --- | --- | --- | --- | --- |
| F-40 | UF-90 | Master walk-in closet, door | wrong | A-1 steps the master bedroom's north partition 3" back at the closet's 4" wall: the closet's door stands in the rear line, with the partition to its right (y 4.698–4.850 m, F-14). Its swing is centred 3" behind the master bedroom door's. No dimension string gives the step | F-14 moved the partition's right part back and left the door on the front line (frame y 4.678–4.720 m), 3" in front of the wall it stands in | Fixed (`fix_master_wardrobe_door`): the door's six parts 3" back, frame y 4.753–4.795 m on the partition's centre line |
| F-41 | UF-91, UF-92 | Laundry (14), door | wrong (size) | A-1 writes the opening 3'-0" from the rear wall and draws a 2'-9" swing in it; A-5's laundry blow-up plan writes the same 3'-0". A-1 tags the door 6 (A-6: 2'-6" doors in 2'-8" openings), but a 3'-0" rough opening fits A-6's door 5, 2'-10", which A-1 tags nowhere (RFI-011) | The type-6 2'-8" opening (y 11.101–11.914 m); the corridor wall ran 4" into the drawn opening | Fixed (`fix_laundry_door`): hinge end unchanged (y 11.914 m, F-37); the opening starts at y 10.999 m, the corridor wall ends there; the leaf is 2'-9.8" (door 5's 2'-10" less the frame's fit) |

## S12 step 1 (2026-11-12): the interior survey

Every interior S11 did not dress (the half bath, the ground-floor hall and stair, the storage closet, the upstairs hall,
bedrooms 1–3, the master bedroom, the walk-in closets, closet 19, the linen closet, the laundry, the shared bathroom,
the master bathroom and its WC) was compared with A-1, A-5's blow-up plans and elevations 4–13, A-6, A-7, E-1 and P-1,
with A-1's vectors (`assets/plans/plan-vectors.json`) and A-5's (dumped by `scripts/extract_pdf_vectors.swift`), and
with the v3.1 export records (`exports/house-v3.1/*/export-record.json`). Nothing was changed. The findings below have
proposed checks in [s12-survey-checks.json](../evidence/v3/s12-survey-checks.json) (34 checks, the room audit's
format), run read-only on v3.1: 11 wrong, 23 missing, as expected before any fix
([s12-survey-audit.json](../evidence/v3/s12-survey-audit.json)). Step 2 moves the accepted ones into
`room-expectations.json`. The room-by-room table is in the
[survey session](sessions/2026-11-12-claude-s12-survey.md); crops and a diagram are on
[one sheet](../evidence/v3/s12-survey/s12-survey-findings.jpg).

| # | Checks | Area | Severity | Drawing says | v3.1 model has | Fix |
| --- | --- | --- | --- | --- | --- | --- |
| F-42 | B-17…B-20 | Both showers' glass | wrong | A-1's vectors draw each shower's glass as a 2'-6" fixed panel (0.6-weight outline) with the rest of the shower's edge a hairline: the master's from the exterior wall (x 1.422–2.184 m), the shared bath's from the laundry wall (y 9.526–10.288 m). A-5's plans and elevation 8 draw the same, with an open entry | `Master shower screen` spans the whole 5'-2" width and `Shared shower screen` the whole 4'-10" length: both showers are closed, with no way in | **Fixed (S12 step 2, D037):** both glasses are 2'-6" panels where drawn. S12 step 2: 2'-6" panels where drawn (glass shower screens, plan task 2) |
| F-43 | B-21 | Master bathroom (16), right wall and door 7 | wrong | One 4" partition, 5'-4" clear of the exterior wall: A-1 writes 5'-4", and A-1's and A-5's vectors both draw it so, with the WC wall 3'-2 1/2" long and door 7's opening against the partition (drawn 2'-1 1/2"; A-6 schedules a 2'-3" rough opening). A-5's written chains in this room start 4" inside the exterior wall (their 6" spans 186.4–199.8 pt where the wall is drawn at 177.3–190.9 pt), so `6" + 2'-9" + 2'-3" + 4"` and `6" + 1'-10" + 3'-2" + 4"` add up 4" short of the drawing. F-06 (extended) already noted A-1's wall end at x 2.400 m, which is this 3'-2 1/2"; it followed A-5's numbers | v1's `Master WC privacy wall`, a second 4" wall inside the partition (x 2.946–3.048 m, two full-height pieces beside the vanity and the WC, gap at door 7's drawn leaf), and S06a's 2'-9" WC wall with a 4" jamb return, which make A-5's numbers close: door 7 stands 4" left of its drawn opening and the WC room is 5'-0" wide where 5'-4" is drawn. DOOR-001 kept this door on A-5's chain | **Fixed (S12 step 2, D037, the owner's choice: follow the drawing):** the extra wall and the jamb return removed, door 7 moved 4" to the partition after a 3'-1" WC wall, the switch E1-102 moved to the partition; RFI-017 stays open. Owner's choice in step 2: remove the extra wall and set door 7 against the partition (WC wall 3'-1", derived: 5'-4" less A-6's 2'-3" opening), or keep A-5's chain. RFI-017 |
| F-44 | B-22 | Half bath (6), lavatory | missing | A-5 elevation 12 (vectors): a wall-hung vanity 2'-3 1/2" wide from the right wall, its bottom 10 3/4" and top 2'-6" above the floor, two drawers, a 1'-4" vessel bowl and a deck faucet. The plan draws the basin only | v2's bare wall-hung basin with an exposed trap (`GF powder lavatory v2`) | **Fixed (S12 step 2, D037):** a 2'-3 1/2" wall-hung vanity with two drawers and a stone top; the basin raised onto it. S12 step 2: the vanity under the basin |
| F-45 | B-23, B-24 | Laundry (14), utility sink | wrong | A-5's laundry plan (vectors): a 1'-7 1/4" × 1'-9 5/8" sink 5" off the corridor wall, centred 1'-3" from it (B-08 ok); elevation 11: a free-standing laundry tub on legs | `Laundry utility sink v2`: an oak cabinet 2'-10 3/4" × 2'-1 1/4" around a tub centred where drawn, so the cabinet runs 11" past the drawn sink's right edge | **Fixed (S12 step 2, D037):** a 1'-7 1/4" × 1'-9 5/8" tub on four legs, rim 2'-10"; the stone rim removed; the tap on the back ledge. S12 step 2: a tub on legs at the drawn size |
| F-46 | GF-55 | Ground-floor hall at door 3, storage closet's left wall | wrong | A-1: the closet's 4" left wall runs from the carport wall to the stair; A-7 section A runs it up to the stair's underside | v2's wall stops at 2.073 m (6'-9 5/8") along its whole length. In front of the stair (y 6.248–6.553 m) nothing fills z 2.073–2.438 m: a 1'-0" × 1'-2" opening joins the passage inside door 3 to the open alcove at door 4 in the carport. Under tread 14 a 2 cm slit stays. Found from the export records' bounds (all 14 groups); not yet seen in an Unreal picture | **Fixed (S12 step 2, D037):** `Under-stair closet left \| wall above` fills to the ceiling in front of the stair and to tread 14 under it. S12 step 2: the wall to the slab in front of the stair and to the stair's underside below it |
| F-47 | GF-56 | Storage closet (8), floor | wrong (finish) | A-6 finish schedule row 8 ("Storage"; A-1 tags room 8 "Closet"): polished concrete, base "none", like the carport | The house's single `Ground floor finish` tile slab runs through the closet (and the carport, S13) | **Fixed (S12 step 2, D037):** the closet's and the carport's floors are their own pieces in `Polished concrete floor`. S12 step 2: its own floor piece (a material in Unreal), or with the carport in S13 |
| F-48 | UF-93…UF-97 | Closets: the three walk-in closets, closet 19, linen closet 20 | wrong / missing | A-6 closet details 3–6 (tagged "A-5" on A-6): a metal closet shelf with a 3/8" hanger rod at 6'-0", 2'-0" below the ceiling, bracketed to the wall; mirror doors on reach-in closets. A-1's dashed outlines: 1'-4"–1'-6" shelving along the left and front walls (bedrooms 2 and 3's walk-in closets, as D035 noted for bedroom 3), the rear and right walls (master walk-in closet), the back of closet 19, and the linen closet | v2's three pale-oak shelves at 6", 6'-0" and 7'-0", 17–22 cm deep, along one wall only, standing off the walls (11.3 cm in the master closet, 30.8 cm in closet 19, 8.1 cm in bedroom 2's; 2.1 cm in bedroom 3's, which is on the wrong wall); no rods; the linen closet empty | **Fixed (S12 step 2, D037):** v2's twelve shelves removed; wire shelves with hanger rods at 6'-0" on A-1's outlines in the four closets, four linen shelves. S12 step 2: wire shelves with rods at 6'-0" on A-1's outlines; linen shelves (count and heights provisional) |
| F-49 | UF-99 | Master bathroom (16), shower: the front facade's frame | wrong | A-1: the bath's front wall projects 1'-0" beyond the bedroom's (UF-31); the frame A-3 draws around the second floor's front sits on the facade | v2's `White frame lower fascia` (x 1.270–7.518 m, y 0.503–0.762 m, z 2.591–2.926 m) and `White frame left return` (x 1.422–1.524 m, y 0.503–0.762 m, z 2.926–5.029 m), roof group 03, run through the master bath: a 1'-1" ledge, 10" deep, across the shower's floor along its front wall, and a 4" × 10" column in its corner, up to the ceiling. Hidden from outside, behind the bath's front wall | **Fixed (S12 step 2, D038, the owner: "Yes, fix it first"):** the fascia's ledge in the bath and a zero-width box removed (it starts at the bath partition's outer face, x 3.150 m), the return removed; the frame's facade design stays S13's |

Also found, not geometry errors:

- **Shower walls, floors and heads (A-6, A-5):** no wall tile anywhere (A-6: ceramic tile in the shower to 8'-0"; A-5
  elevations 5 and 9 also tile the wall behind the WC and bidet, floor to ceiling, RFI-017), the shower floors are the
  house tile (A-6: mosaic), no shower head (elevations 5, 8, 9, 10: on an arm, 2'-0" below the ceiling; B-25, B-26, B-29, B-30),
  and A-5's hatched strip along one wall of each shower, a linear drain, is not modelled.
- **Vanities (A-5 elevations 5, 9):** wall-hung, with drawers, 9–11" off the floor (scaled); the model's are plain oak
  boxes to the floor (B-27, B-28).
- **Mirrors (F-18):** only elevation 9 draws one, over the shared bath's vanity, and the model has it. Elevation 5
  puts windows E over the master vanity and elevation 12 a blank wall over the half bath's: neither draws a mirror.
- **Tile base (F-29 continued):** missing in every room of this survey that A-6 lists (FN-03…FN-15); the storage
  closet has none (A-6).
- **Stair (A-7):** square steps with no nosing, a solid 3'-0 3/4" guard and no handrail are drawn (RFI-002, RFI-016);
  the model's treads are tile-coloured boxes whose undersides (seen from the passage and the closet) are tile, not
  plaster, and the upper slab's stair-well edges are still concrete (D026).
- **Toilet facings (D003):** rechecked from the export bounds: the half bath's WC faces +Y, the shared bath's −Y, the
  master's and the bidet +X.

## S13 step 1 (2026-11-17): the exterior survey

The four facades, the roof and the carport of v3.1 were compared with A-3 (elevations, its vectors dumped by
`scripts/extract_pdf_vectors.swift`), A-6 (window and door schedules, window details 1 and 2), A-2 (roof drainage),
A-1, E-1 and the T-1 rendering, using orthographic elevations and two overviews of the v3.1 master rendered read-only
in Blender (master SHA-256 `cf9b3ebd…` before and after), the v3.1 export records and a read-only survey of which
materials face outward. Nothing was changed. S05b had already matched every window and door to A-1 and A-3 (heights,
sills, counts D 13, E 2, F 3) and tabled the front's open conflicts (RFI-003, DRAW-003); those still hold and are not
repeated. The findings below have proposed checks in [s13-survey-checks.json](../evidence/v3/s13-survey-checks.json)
(10 checks, the room audit's format), run read-only on v3.1: 1 ok, 5 wrong, 4 missing, as expected before any fix
([s13-survey-audit.json](../evidence/v3/s13-survey-audit.json)). Pictures and crops are in
[evidence/v3/s13-survey/](../evidence/v3/s13-survey/); the element-by-element table is in the
[survey session](sessions/2026-11-17-claude-s13-survey.md).

| # | Checks | Area | Severity | Drawing says | v3.1 model has | Fix |
| --- | --- | --- | --- | --- | --- | --- |
| F-50 | EX-01…EX-03 | Front facade: the frame around window A | wrong | A-3's right corner option (vectors): the frame is a box 2'-6" deep, its face 6" in front of the ground floor's front wall (on the slab edges' plane, y −0.152 m) and its back on the 19'-6" volume's face; its bands run 8'-0"–9'-6" and 16'-6"–18'-0". A-1's second floor draws "ROOF ABOVE" 2'-6" in front of the bedroom glazing; T-1's rendering shows a deep white frame | The 18'-0" top band is `White frame upper fascia`, 10" deep at y 0.503–0.762 m, 2'-2" behind the front plane. On the front plane only the roof slab's edge and the parapet stand (16'-6"–17'-7"), so from the street the band reads 1'-1" tall and stepped instead of 1'-6" and flush. No side members | Step 2: the top band as one 2'-6" box on the front plane, 16'-6"–18'-0", x 1.270–4.978 m (A-3's front elevation, scaled, agrees with that width). The frame's left member and the blank panel beside window A are measured from A-3's and A-1's vectors first. The bottom band's height (9'-4" on S-2, 9'-6"/9'-7" on A-3) and the 19'-6" volume stay with RFI-003. **Fixed (S13 step 2, D040):** the band is one box on the front plane, 2'-5 3/8" deep to the volume's face, on the roof slab to 18'-0"; parapets .002 and .003 trimmed; `Front frame | left member`, 1'-8", from the fascia to the roof slab (EX-01…EX-03, EX-11, EX-12) |
| F-51 | EX-04 | Right facade, front end | missing | A-3's right corner option: a grey face labelled "EXPOSED CONCRETE TEXTURE", 1'-0" deep, 9'-6"–16'-6", between the frame's bands, directly in front of the 19'-6" volume (y about 0.30–0.61 m). A-1 does not draw it, so its thickness across the facade is not given | Nothing: between the bands the frame's side is open. Outside, `MI_Concrete_Exposed` dresses only slab edges (F-52) | Step 2: a 1'-0" × 7'-0" piece in `Concrete` at the right edge, thickness provisional (4", like a fin). **Fixed (S13 step 2, D040), differently:** the model's 6" right wall (`UF right side | wall.005`) already ran there from y 0, so a fin would have lain inside it; its stretch in front of the volume, 1'-0" deep from 9'-6" up, became `Exposed concrete panel | right front`, concrete on its outer face only (EX-04, EX-13, EX-14) |
| F-52 | — (face survey) | All four facades, slab edges | wrong (finish) | A-3 draws plain walls on the side elevations, A-6's finish schedule plasters every wall, and T-1's rendering shows one smooth finish; no sheet asks for exposed slab edges | The outer edges of the ground slab (6"), the upper floor slab (6") and the roof slab (5") wear `Concrete` on all four sides, 17.4 m² ([exterior-faces.json](../evidence/v3/s13-survey/exterior-faces.json)): Unreal draws three bands of formed concrete (`MI_Concrete_Exposed`, tie holes and all) around the house | Step 2: the slabs' outward faces in `Warm white plaster` (Blender material slots), tops and undersides unchanged. **Fixed (S13 step 2, D040):** every vertical face of the three slabs in plaster |
| F-53 | EX-05, EX-06, EX-08 | Every window and glass door | missing (detail) | A-6 details 1 and 2 (not to scale): aluminium frames and sashes about 3 5/8"–3 13/16" high at head and sill and 5 5/16" where two sashes meet, profiles about 3 5/8"–3 7/8" deep in the 6" wall; the single-hung window sits to the inside with a 2" outer reveal, a sloped sill with caulk and a drip at the head | Every frame is a 1 1/16" × 1 11/16" (2.7 × 4.3 cm) box centred in the wall; one 11 mm glass sheet; no sills or drips. The frames read as hairlines next to T-1's dark, broad frames | Step 2 (plan task 1): frame and sash profiles at A-6's sightlines, set at A-6's depth in the wall; exterior sills sloped out with a drip; the same treatment on doors 1–3. **Fixed (S13 step 2, D040):** detail 1's sightlines, 3 3/4" deep, 1" in, 1/4" glass; window A's mullion only above its divider; windows A and B, whose drawn heads sit 1" and 2" up in the roof slab (DRAW-003), show their head and drip below it; sloped exterior sills and head drips on every window; doors 1–3 framed alike, their handles beside their stiles (EX-05, EX-06, EX-08) |
| F-54 | EX-07 | Windows D (13) | missing | A-6's elevation of D and every D on A-3 draw two sashes, the lower one with an up arrow (single hung), and A-6 has a single-hung detail; the schedule calls D "glass projected window" (RFI-019) | One pane per window | Step 2: a meeting rail at mid-height (two equal sashes, as drawn); the operation type stays RFI-019. **Fixed (S13 step 2, D040):** two equal sashes with a 2 1/2" meeting rail in each of the 13 (EX-07) |
| F-55 | EX-10 | Door 1, the main entrance | missing (detail) | A-3's front elevation and A-6's door 1 elevation draw a long vertical pull bar, about 3'-9" (A-3) to 4'-6" (A-6), scaled | An 8 3/8" handle like the interior doors' | Step 2: a pull bar about 3'-9" long, length provisional. **Fixed (S13 step 2, D040):** a 1 1/4" bar 3'-0" long, 2'-6"–5'-6" up (EX-10). **Correction:** A-3's and A-6's vectors both give 3'-0" from 2'-6" to 5'-6"; the survey's scaled 3'-9" and 4'-6" were misread |
| F-56 | — | Roof | missing (detail) | A-2: ridges, valleys and swales falling 1/2"–3" to the nine drains (ridge detail B) | `Roof finish \| drainage falls simplified`, a flat 9 mm sheet; the drains sit on it | Owner's choice: build the falls (seen only from above or a drone) or keep the roof flat and labelled simplified. **Not built (D040):** the owner's approved list did not include the falls; the roof stays flat, labelled simplified |
| F-57 | EX-09 | Roof drains | missing (detail) | A-2 detail A: each leader runs inside the concrete wall or column and discharges at its base, over the 18" splash block | The drains (A2-009…017) are chrome discs; the 8 splash blocks are there; no outlets at the walls' base | Step 2: a short pipe outlet over each splash block. **Fixed (S13 step 2, D040):** `Drain outlet \| A2-001`…`008`, 3" square, 4" out, 2" above each block (EX-09) |
| F-58 | EX-15, EX-16 | Splash blocks A2-003 and A2-008 | wrong | A-2: 18" × 18" splash blocks on grade under the leaders | Both float at the floor's level (z 0.008 m): A2-003 21 cm over the ground, A2-008 18 cm over the walkway and 3 cm into the carport's left pier. Found in step 2 while placing the outlets (ray probe) | **Fixed (S13 step 2, D040):** both on the surface below them; A2-008 moved 2.9 cm clear of the pier (inside the elements' 5 cm tolerance) |
| F-59 | EX-17 | Right facade and floor edges: two surfaces in one place | wrong | — (model geometry) | v2's `Tall front facade` ran through the right wall, the roof slab's edge and the parapet (tile and plaster on one face at the corner) and its back lay on the master bedroom's front wall's inner face; `Facade return right` ran through the parapet; the floor finishes' outer edges lay on the walls' outer faces. Unreal draws such pairs as flickering stripes; found on the step 2 close-ups | **Fixed (S13 step 2, D040):** the volume is three boxes clear of them, the return starts at the parapet's top, the finishes' outer edges sit 1 mm inside; nothing moves (the right side's strip below the parapet shows plaster, not tile) |

Also found, not geometry errors:

- **Window C (RFI-019):** A-6's schedule makes it 3'-0" wide; A-1 writes 2'-6" and A-3's right corner option draws it
  2'-6" × 5'-0" (vectors: 45 × 90 points). The model keeps 2'-6" (UF-34).
- **Window and door counts, sills and heads:** unchanged since S05b and still right (EL-01…EL-10, RF-01…RF-09 ok).
- **The carport's left side:** A-3's left corner option draws it open 8'-1" high between the front pier and the porch;
  the model has the 5'-0" pier and the 9'-0" opening (no change).
- **Garage door (D022, RFI-014):** modelled closed, 4 × 6 panes of clear glass in a bronze frame; T-1's rendering shows
  dark tinted glass. A look choice for step 3.
- **Exterior lights:** E-1's five exterior fixtures (E1-024 rear, E1-034 porch, E1-035 and E1-036 carport, E1-037 the
  wall light on the carport pier) have housings in the model but no Unreal lights yet (LIGHTING.md).
- **Toilet facings (D003):** not affected.

## S14 step 1 (2026-11-24): the lighting survey

A read-only scan of the v3.1 export records for pieces that stop short of a slab with nothing over them (a path for
light), then A-6's doors schedule for the two it found. Master SHA-256 `e34eafe6…` before and after. The scan and its
method are in [lighting-survey.json](../evidence/v3/s14-survey/lighting-survey.json); the two proposed checks, run on
v3.1 (2 wrong, as expected before a fix), in [s14-survey-checks.json](../evidence/v3/s14-survey-checks.json) and
[s14-survey-audit.json](../evidence/v3/s14-survey-audit.json); the [survey session](sessions/2026-11-24-claude-s14-survey.md)
has the rest of the lighting survey.

| # | Checks | Area | Severity | Drawing says | v3.1 model has | Fix |
| --- | --- | --- | --- | --- | --- | --- |
| F-60 | UF-100, UF-101 | Closet fronts 8 (bedroom 1, 10'-0") and 9 (linen, 5'-9") | gap | A-6's doors schedule ([crop](../evidence/v3/s14-survey/A6-doors-schedule.png)): both have an 8'-0" rough opening and 7'-10" doors, like every door; the 2" over the doors is the frame's head (F-39) | The frame heads top at 4.978 m under the roof slab at 5.029 m and nothing fills the 5.1 cm: an open slit across each front at the ceiling. F-39's `fix_door_heads` raised only objects named `Door …` and `Interior door \| …` | Proposed for S14 step 2: raise both heads to the slab's underside, as F-39 |

Also found: the other 77 pieces that stop under a slab (door frames, the stair's fixed light) have a head or wall over
them. All 29 E-1 lights have their Unreal light.

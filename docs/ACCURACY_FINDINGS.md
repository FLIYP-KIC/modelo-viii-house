# Accuracy findings: v2 master against the drawings

Plan session S05 (part a), 2026-11-01.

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
| F-08 | PR-09 | Microwave and convection oven (N.I.C.) | missing | A-5 kitchen elevations | None | S06 tall cabinet housing (if drawn on A-5) + S16 appliance models as staging (D017) |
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
| RFI-005 | Side facades exist only as corner options | v2 side facades: every opening measured matches A-1; which A-3 option they follow is not yet checked |
| RFI-011 | Door counts: A-1 draws ten type-6 doors where A-6 lists nine; door 5 (2'-10") is scheduled but not located on A-1 | Doors as drawn on A-1 |

## Not checked in part a (moved to S05b)

These need more drawing reading than plan dimensions. They are listed in the spec's `not_checked` and carried to session S05b:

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

S06 runs this against v3 and must show F-01…F-07 and F-09…F-13 resolved, or blocked by an RFI. F-08's appliance models arrive in S16. No `ok` row may regress.

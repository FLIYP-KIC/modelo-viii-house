# Session: S13 step 1, the exterior survey

## Identity

- Date/time/timezone: 2026-11-17, about 11:45–11:57 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS in the background, read-only, for the
  elevations, the outward-face survey and the room audit; macOS PDFKit and CoreGraphics through `swift` for crops and
  A-3's vectors. Unreal was not opened.
- Human request and authorized scope: the owner said "Go through our repo to understand where we are at in our
  process then lets start S13" (2026-11-17). Step 1 is read-only, as S12's was: survey the exterior (facades, roof and
  parapets, windows and doors, carport), list what it lacks (geometry for Blender, looks and lights for Unreal) and
  any drawing errors with checks, and propose the next steps. No build change until the owner approves.
- Branch and starting commit: `agent/claude-s13-exterior-2026-11-17` from `main` at `8912bf7` (PR #22's merge), in
  the worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Files/claims owned: none. No binary was edited, so no claim was taken.

## Where the project stood

S00–S12 are done and merged (PR #21 and #22 on 2026-11-13/14). Unreal holds the whole v3.1 house with the approved
interior looks and lights; six look-dev instances are still `proposed`, four of them S13's (`MI_Concrete_Exposed`,
`MI_FacadeTile_Proposed`, `MI_Roof_Waterproofing`, `MI_Concrete_Polished`); the ground is S15's, the appliance metal
S16's. Unreal's SceneImport assets still read the FBX files of the worktree `lucid-euler-1d129c` (S12 step 2), so
S13's first reimport starts with the no-change test from this worktree (`import_house.py --reimport --only 10`).

## Changes

No geometry, no Unreal content and no material changed. Records only:

- **New findings F-50…F-57** in [ACCURACY_FINDINGS.md](../ACCURACY_FINDINGS.md) ("S13 step 1"), with 10 proposed
  checks in the room audit's format, [s13-survey-checks.json](../../evidence/v3/s13-survey-checks.json), and their
  read-only run on v3.1, [s13-survey-audit.json](../../evidence/v3/s13-survey-audit.json): 1 ok (a control), 5 wrong,
  4 missing, as expected before any fix. They are not in `room-expectations.json` yet, so the house's own audit is
  unchanged (267 ok of 269).
- **RFI-019** in [RFI.md](../RFI.md): window D's operation (scheduled projected, drawn single hung) and window C's
  width (3'-0" on the schedule, 2'-6" on A-1 and A-3).
- **Evidence** in [evidence/v3/s13-survey/](../../evidence/v3/s13-survey/): the v3.1 master's four orthographic
  elevations, its roof plan and two overviews (Workbench, 120 px per metre), crops of A-3's front elevation, A-3's
  right corner option's front end and A-6's window details 1 and 2, and `exterior-faces.json` (outward area by side
  and material).
- STATUS, HANDOFF, CHANGELOG, BACKLOG (DETAIL-001), the build-plan tracker (S13 in progress) and this record.

## Method

- **Drawings:** A-3 (PDF 4), with its vectors dumped by `swift scripts/extract_pdf_vectors.swift "assets/plans/Modelo
  VIII PDF - Santa Isabel.pdf" 4 <out.json> 350 640 520 1060` (the right corner option's front end; 18 points per
  foot; ground line at y 642.4 pt = −0'-8", so the first floor is at 654.4 pt) and `630 850 720 970` (window C);
  A-6 (PDF 7) schedules, elevations and details 1–2; A-2 (PDF 3); A-1 (PDF 2); E-1 positions from
  `evidence/v3/element-positions.json`; T-1's rendering (PDF 1). Crops with `scripts/render_pdf_region.swift`.
- **Model:** the v3.1 export records of groups 01–05, 10, 12–15; elevations from a scratch script run as
  `Blender -b --factory-startup assets/models/Modelo-VIII-reviewed-v3.1.blend --python s13_elevations.py -- <dir>`
  (orthographic cameras from −Y, +Y, ±X and above, a temporary camera only, nothing saved); the outward-face survey
  from a second scratch script (each polygon with an outward normal on the envelope, area summed by side and
  material). Both scripts stayed in the session scratchpad, not in the repository. The master's SHA-256 was
  `cf9b3ebdaf0b…` before and after every run.
- **Checks:** `python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.1.blend --spec
  evidence/v3/s13-survey-checks.json --output evidence/v3/s13-survey-audit.json`.

## Evidence

- [evidence/v3/s13-survey/](../../evidence/v3/s13-survey/): the v3.1 master's front, rear, left and right
  orthographic elevations, its roof plan and two overviews (`v3.1-*.jpg`); crops of A-3's front elevation, A-3's
  right corner option's front end and A-6's window details 1 and 2; `exterior-faces.json` (outward area by side and
  material, the source of F-52's 17.4 m²).
- [s13-survey-checks.json](../../evidence/v3/s13-survey-checks.json) (the ten proposed checks) and
  [s13-survey-audit.json](../../evidence/v3/s13-survey-audit.json) (their run on v3.1).

## Element by element

"Geometry" goes to Blender (step 2, one rebuild); "looks" stay in Unreal (step 3).

| Element | What v3.1 has | Geometry it lacks (Blender) | Looks and lights it lacks (Unreal) | Drawing errors and conflicts |
| --- | --- | --- | --- | --- |
| Front facade: the frame around window A | A 10"-deep fascia at 16'-6"–18'-0", 2'-2" behind the front plane; the roof slab edge and parapet in front (to 17'-7"); the carport fascia below | The top band as a 2'-6" box on the front plane (F-50); its left member, measured first | White plaster (approved) | F-50; the bottom band's height and the 19'-6" volume stay RFI-003 |
| Front facade: the 19'-6" tiled volume | An 8'-10" × 6 5/8" tiled panel to 19'-6" with a 5'-0" return | — (A-3 and A-4 draw it about 13'-2" wide and 20'-10" deep, A-2 does not: RFI-003, kept as is) | Facade tile: `MI_FacadeTile_Proposed`, 30 × 60 cm (RFI-008, developer's choice) | RFI-003, RFI-008 |
| Right facade | Plaster; windows C, F (2), D, G at their drawn heights | The 1'-0" exposed-concrete piece at the front end (F-51) | Exposed concrete for that piece (`MI_Concrete_Exposed`, `proposed`) | F-51; RFI-019 (window C) |
| Left facade and the porch | Plaster; windows D (4 + 2), E (2); the porch canopy (F-23), steps, the carport's open side | — | Porch light E1-034; wall light E1-037 on the carport pier | RFI-005 (corner-lot options) |
| Rear facade | Plaster; door 2 (four glass panels), windows D | — | Rear light E1-024 under the upper floor's overhang | — |
| All facades: slab edges | `Concrete` on the outer edges of all three slabs (17.4 m²) | Plaster on those faces (F-52) | — (then plaster) | F-52 |
| Windows (22: A, B, C, G, D 13, E 2, F 3) and glass doors 1–3 | 2.7 × 4.3 cm bronze bars centred in the wall; one 11 mm pane; D as one pane; no sills | Profiles at A-6's sightlines and depth; sloped exterior sills with drips (F-53); D's meeting rail (F-54) | Bronze (approved) and clear glass (approved) | F-53, F-54, RFI-019 |
| Door 1 | Glass door, a short handle | A long pull bar (F-55) | — | RFI-001 (width) |
| Roof | Flat 9 mm waterproofing sheet; 6" parapets (F-20); nine chrome drain discs; A/C units, vents, the solar heater | Falls and ridges, owner's choice (F-56); drain outlets at the walls' base (F-57) | Roof coating: `MI_Roof_Waterproofing` (`proposed`) | RFI-010 |
| Carport | Polished-concrete floor piece (D037), front columns, the glass garage door, the meter socket, light housings | — | `MI_Concrete_Polished` (with the storage closet; "concrete later", D039); garage door glass clear or tinted (T-1 shows tinted); lights E1-035, E1-036 | RFI-014 |

## Proposed next steps (for the owner's approval)

1. **Step 2, one Blender rebuild** (both masters, then the reimport of groups 01, 02, 03, 04, 05 and 13 after the
   no-change test): F-50 the frame's top band, F-51 the exposed-concrete piece, F-52 plaster on the slab edges,
   F-53 window and door profiles with sills and drips, F-54 D's meeting rails, F-55 the pull bar, F-57 the drain
   outlets, and F-56 only if the owner wants the roof's falls built. The ten proposed checks move into
   `room-expectations.json`.
2. **Step 3, the looks and lights in Unreal:** polished concrete for the carport and the storage closet (a real
   polished-floor texture would be a CC0 download, only with the owner's approval and TOOLING_SECURITY.md; the
   no-download option is a plain smooth grey), the exposed concrete, the facade tile, the roof coating, the garage
   door's glass, and the five exterior lights (E1-024, -034…-037).
3. **Step 4, the stills:** four sides and a front three-quarter view, the review checklist, the owner's approval.

## Validation

- Proposed checks on v3.1: 1 ok (EX-03, a control), 5 wrong (EX-01, EX-02, EX-05, EX-06, EX-10), 4 missing (EX-04,
  EX-07, EX-08, EX-09). Expected before step 2.
- `python3 scripts/update_manifest.py` (13 new evidence files registered, nothing else changed), then `python3 scripts/check_project.py`: PASS. The nine CI test scripts (`test_handoff_policy.py` … `test_render_s11.py`): all OK (`test_archive_unreal.py` skips one test, as before).
- Not run: the Blender master audit and room audit on the house (no model change), anything in Unreal.

## Open questions

- A-6's window details are not to scale: the sightlines (3 5/8"–3 13/16", 5 5/16") are written on them, the depths
  are scaled. The pull bar's length is scaled (3'-9" on A-3, about 4'-6" on A-6).
- The exposed-concrete piece's thickness across the facade is not drawn anywhere; the 4" fin is a proposal.
- The front frame's left member and the blank panel beside window A were read from A-3's picture only; step 2
  measures them from the vectors before building.
- RFI-003's three front conflicts are unchanged; the model keeps its current geometry there.
- For the owner: approve, change or reject the step 2 list, and choose whether to build the roof's falls (F-56).
- For the architect: RFI-019 (window D's operation, window C's width), with RFI-003 and RFI-008 still open.

## Next action

The owner approves, changes or rejects the step 2 list (and chooses whether to build the roof's falls). Then step 2
in Blender, in this branch and worktree.

## Correction (2026-11-17, S13 step 2)

Two numbers above were revised while building step 2 ([step 2 session](2026-11-17-claude-s13-step2.md), D040), and
the text above is kept as written: door 1's pull bar is 3'-0" long, 2'-6"–5'-6" up (A-3's and A-6's vectors agree;
the scaled 3'-9" and "about 4'-6"" were misread from pictures), and F-51 became a 1'-0" stretch of the existing 6"
right wall with a concrete face, not a 4" fin, because that wall already runs to the front there.


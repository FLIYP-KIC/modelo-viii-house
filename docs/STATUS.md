# Current status

Updated: 2026-12-06. **S16, furnishing and virtual staging, has started (2026-12-03, [session](sessions/2026-12-03-claude-s16-survey.md)):** asked again with the right figure, the owner kept the three street lights as built ("Keep as built", a note under D048); step 1, the read-only survey, is written: the upper floor's four bedrooms are empty, Poly Haven has no modern bed or appliance, so most pieces would be built by script (D028's route), and the appliance placeholders (F-08, PR-09) become better generic models in Blender; the owner approved its six-step list with every default ("Approve the list", D050). Step 2, the staging brief, is written ([session](sessions/2026-12-03-claude-s16-step2.md)): plans of every upstairs room to scale; a king bed in the master, queen beds in bedrooms 1–3, nightstands with unlit lamps, dressers, bedroom 2's desk corner, the master's armchair and rug, towels and mats; the appliances' sizes and places; all built by script or reused, so nothing is downloaded; every clearance checked (0 failures). The owner approved it on 2026-12-04 and added wall art (D051): Puerto Rican public-domain paintings by Francisco Oller and José Campeche in the bedrooms, the living, dining and family rooms and the upstairs hall. The nine paintings (seven by Oller, two by Campeche) and their places are drawn and checked ([session](sessions/2026-12-04-claude-s16-art.md): 0 failures). The owner approved them and their download on 2026-12-05 (D052, [session](sessions/2026-12-05-claude-s16-art-download.md)): the nine images match Commons and the scan is clean. Two of them, *Hacienda Esmeralda* and *Monte de los Cabros*, turned out to be round painted plates; the owner kept them round, in round windows in the white mat (D053). Step 3's Blender half is done (2026-12-05, [session](sessions/2026-12-05-claude-s16-step3.md), [views](../evidence/v3/s16-step3/s16-appliances.png)): generic staging models of the refrigerator, wall oven, built-in microwave, island cooktop, washer and dryer in both masters, the tall cabinet's panel opened for the oven and microwave (the brief's heights corrected to A-5 elevation 2's, a note under D051); room audits 287 ok, 1 wrong (ST-02) of 288 (PR-09 now ok), master audit 25/25; export: group 09 to reimport (18 added, 11 changed, none removed). Its Unreal half is done and approved (D054, [final pictures](../evidence/unreal/2026-12-05-s16-step3/s16-step3-final.jpg)): the no-change test passed, group 09's reimport added 18 meshes and removed none, house check 19/19; three faults in the first pictures were fixed for the appliances only (two finish variants, `MI_Metal_ApplianceDark_BlackGlass` and `MI_Metal_CabinetHardware_Appliance`, and the cooktop's glass and rings drawn without Nanite, which hid the rings). Backed up with Unreal closed (`ModelVIII-20261206T010753Z.zip`, verified); no claim is held. **Step 4 is built and placed, offline (2026-12-05, [session](sessions/2026-12-05-claude-s16-step4.md)):** 28 pieces built by script (`exports/staging/s16/`: king and queen beds, nightstands and unlit lamps, dressers, the TV, bedroom 2's desk corner, the master's rug, bath mats, towels, the laundry basket, and the nine framed paintings, the two plates in round mat windows); S11's armchair and two vases reused; nothing downloaded. 49 pieces placed in `unreal/staging/staging.json`, labelled `staging`, upstairs on the 2.598 m tile top; pieces against a wall stand about 2.2 cm out, clear of the tile base. The paintings' textures are written from the checked downloads (*L'Étudiant* trimmed; the plates' ellipses fitted to circles, 6.8 and 2.1 px error). Offline tests: no piece meets the house, another piece or a door swing; 0.6 m beside each bed and 0.9 m paths kept; each piece against the brief and the 1 m cube (36 tests, all 15 CI files pass). Previews: [bedrooms](../evidence/v3/s16-step4/s16-step4-bedrooms.jpg), [baths and laundry](../evidence/v3/s16-step4/s16-step4-baths-laundry.jpg), [paintings](../evidence/v3/s16-step4/s16-step4-paintings.jpg). **The owner approved them as previewed ("Approve", D055).** **Step 5 put them into Unreal (2026-12-06, [session](sessions/2026-12-06-claude-s16-step5.md)):** the nine paintings' textures imported, 78 staging pieces placed (S16's 49 new), look-dev check 735/736, house check 19/19 over 1,036 mesh actors; 22 pictures of every furnished room and the nine paintings ([bedrooms](../evidence/unreal/2026-12-06-s16-step5/s16-step5-bedrooms.jpg), [paintings](../evidence/unreal/2026-12-06-s16-step5/s16-step5-paintings.jpg), [baths and laundry](../evidence/unreal/2026-12-06-s16-step5/s16-step5-baths.jpg)); every painting and mat draws, no Nanite fault; the laundry picture retaken higher to show the towels. **The owner approved the pictures ("Approve", D056).** Backed up with Unreal closed (`ModelVIII-20261206T162252Z.zip`, verified); no claim is held. Next: step 6, the stills, checklist, memory and frame rates, and the staging approval. Before that, **S15, site and landscape, is done and approved by the owner (D045–D049, PR #25 merged on 2026-12-03 as `cb68ba5`, [below](#site-and-landscape-s15-2026-11-27-to-12-02-done)):** the dashed wires and dark plants found after the approval are fixed and approved (LOOK-004, LOOK-005, D049; milestone backup `ModelVIII-20261203T222742Z.zip`); step 1 surveyed the owner's lot from public data; the owner confirmed that the carport faces the new street to the north and approved the step 2 list (D045). Step 2 has built the site from the 2023–25 lidar: the ground, 30 lots on a street that follows its graded slope, driveways, walks, sidewalks, curbs and block walls, checked under the house in Blender (23 offline tests, reviewed); the house now faces about 8° (north). On 2026-11-30 it went into Unreal with one line the owner ran (all six steps passed, house check 19/19); the pictures showed the ground's edge past 440 m. The owner approved step 2 and chose real land (D046): 20 m public heights out to 9.5 km around it, the shore and the sea, built, tested and placed in Unreal (house check 19/19; the ground's edge no longer shows); the owner approved it on the pictures. Before that, **S14, lighting design, is done and approved by the owner (D043, D044; backup `ModelVIII-20261126T183044Z.zip`):** the closet fronts reach the ceiling (F-60); every look has an inside and an outside exposure; `morning`, `golden-hour` and `twilight` are in at the owner's picked exposures; no light leak; the ceiling lights reach 8 m (about 30 % faster with every light on); house check 19/19 over 705 meshes ([below](#lighting-design-s14-2026-11-24-to-26-done)). PR #24 was merged on 2026-11-26 (`33fee77`). Before that, **S13, the exterior envelope, is done and approved by the owner (D040–D042; backup `ModelVIII-20261118T164307Z.zip`):** the facades, windows, doors, roof and carport are rebuilt from the drawings (F-50…F-59), wear the owner's chosen looks, and the five outdoor lights are in; house check 19/19 over 705 meshes, look-dev 717/718, floor fallback 5/5 ([below](#exterior-envelope-s13-2026-11-17-to-18-done)). PR #23 is open as a draft. Before that, on 2026-11-16, S12 steps 3 and 4 (the interior looks, the 18 room lights and the room stills, D039) are done in Unreal and approved by the owner (backup `ModelVIII-20261116T204744Z.zip`); S12 is done. Revision: v3.1 (export-ready v3: S06a corrections, S06b engineer-sheet elements, S07a names/UVs/normals). Phase 3, realism, has started. The whole v3.1 house is in Unreal 5.8.4 (S08), checked mesh by mesh against Blender; DOOR-001's door fixes (F-32…F-41) were reimported on 2026-11-12 and approved by the owner. Since S09 it has the carport's glass garage door (D022), and design changes follow the proven [update runbook](UPDATE_RUNBOOK.md). Since S10 every surface wears a shared look-dev material (D023, [LOOKDEV.md](LOOKDEV.md)); since the look approvals (D034, D039) 19 of them are `approved`, 6 still `proposed`. On 2026-11-04 three stair errors from v2, found on the owner's walkthrough, were fixed in the masters and in Unreal (D024). Since S11 step 5 the living/kitchen area has physically based light and a fixed exposure; the site is still missing (S15). **S11 (the living/kitchen reference, LOOK-001) is done:** step 1 found the island built too deep (F-27, provisional), concrete instead of plaster on the ceilings (F-28) and no 3" tile base (F-29); the Normals-view check (IMPORT-002) showed no visible shading fault in that area; a few `staging` pieces join S11 (D025). Step 2 (D026) fixed the three and gave the kitchen doors, drawers, handles, toe kicks and a banded tile backsplash, in Blender and in Unreal (644 meshes, verify 19/19). Step 3 is done. The ground-floor tile now uses its fallback mesh in Unreal. After reopening, both affected views showed continuous tile, the material check passed and all 19 house checks passed across 644 mesh actors ([floor evidence](sessions/2026-11-06-codex-s11-floor.md)). Step 3's finishes and the F-30 fix are in Unreal (next paragraph); step 4, staging, step 5, light and exposure, and step 6, the 1080p stills and clip (D031, approved 2026-11-11), are done. The owner wants the house improved before more video: the empty family room is furnished (STAGE-001, D032), and the half bath's door 7 moved to its drawn wall (F-31, D033). In step 7 the review checklist passed with notes and the owner approved the look (D034): it is the template for the other rooms ([LOOKDEV.md](LOOKDEV.md)). A door check against A-1 found seven doors in the wrong wall or hung the wrong way and a 5 cm slit over 15 door frames (F-32…F-39). The owner chose to fix them (DOOR-001, D035): fixed in both masters on 2026-11-12 and reimported in Unreal (materials 646/647, house check 19/19). Asked whether every door is now exactly where the drawings put it, each door was measured against its drawn swing on A-1: two more were off, the master walk-in closet's door 3" forward and the laundry opening 4" narrow (F-40, F-41), and the owner chose to fix both first (D036). They are fixed in both masters (room audits 225 ok of 227, master audit 25/25) and in Unreal (house check 19/19), and the owner approved the doors (backup `ModelVIII-20261112T191905Z.zip`; [session](sessions/2026-11-12-claude-door-001.md)). **S12, the interior rollout, has started:** the step 1 survey (read-only) found seven new errors in the rooms S11 did not dress, F-42…F-48, and two drawing conflicts, RFI-017 and RFI-018 ([below](#interior-rollout-s12-2026-11-12-to-16-done)). The owner approved the fixes (D037): step 2 rebuilt both masters (room audits 267 ok of 269, master audit 25/25, 666 meshes), reimported and approved in Unreal on 2026-11-13; steps 3 and 4 set the rooms' looks and lights and the owner approved them on 2026-11-16 (D039), the storage closet's concrete left for S13.

Codex paused on 2026-11-06 at the owner's request for Claude to continue. The floor correction is saved and backed up ([Codex hand-over](sessions/2026-11-06-codex-pause-claude-handoff.md)). On 2026-11-08 Claude resumed S11 step 3 on draft PR #20 (since merged, 2026-11-12): its review of Codex's script changes found no serious faults, and three medium ones are fixed; the finishes list awaits the owner ([session](sessions/2026-11-08-claude-s11-finishes.md)). On 2026-11-09 the owner approved it: the plaster, oak, kitchen steel, backsplash and worktop changes (ambientCG Marble 021, CC0, the owner's pick, downloaded and registered) are made and in Unreal: apply, check (646/647) and the house check (19/19) passed, and the backup is `ModelVIII-20261109T142459Z.zip`. The pictures found F-30, a sink cabinet body that filled the bottom of both sink bowls; the owner approved the fix (D027), and it is built and reimported (group 09, house check 19/19, backup `ModelVIII-20261109T151825Z.zip`). Step 4, staging, is done: the owner approved a mix of nine Poly Haven CC0 models and simple built pieces (D028); 18 pieces stand in their own sub-level `L_House_Staging`, the house check passes (19/19 with `--allow "Staging"`), backup `ModelVIII-20261109T230249Z.zip` ([session](sessions/2026-11-09-claude-s11-staging.md)). Step 5, light and exposure, is done and the owner approved the lit look (D030): the sun is worked out for the owner's neighbourhood, Urbanización Hacienda Isabel in Santa Isabel (D029; the house's facing is assumed: front to the south), for 15 Feb at 3:30 pm. A real-time sky light, a manual exposure of EV 11 (chosen from two brackets) and the six E-1 ceiling lights are in place. The lights are assumed 12-inch LED flush mounts, 1,100–1,600 lm at 3000 K (RFI-007), off in the everyday look. They are placed by `lighting_place.py` from `unreal/lighting/lighting.json` into the sub-level `L_House_Lighting`, with 149/149 read-back checks. The house check passed 19/19 with `--allow "Staging" "Lighting"` ([LIGHTING.md](LIGHTING.md), [session](sessions/2026-11-09-claude-s11-light.md)). Step 6 (2026-11-10/11, D031): Movie Render Queue, switched on for the editor session, rendered a wide still, a close still of the wooden bowl and a 12 s clip at 1080p from three cine cameras in the sub-level `L_House_Cinematics` (`render_s11.py` from `unreal/cinematics/s11_renders.json`, 68/68 checks); the MP4 is made with macOS AVFoundation (`encode_clip.swift`). The owner approved them; frame rate with the lights 28.5–36.6 fps; house check 19/19 with `--allow "Staging" "Lighting" "Render"`; backup `ModelVIII-20261111T170451Z.zip` ([evidence](../evidence/unreal/2026-11-10-s11-renders/), [session](sessions/2026-11-10-claude-s11-renders.md)).

## Current assets

- Geometry master: [Modelo-VIII-reviewed-v3.1.blend](../assets/models/Modelo-VIII-reviewed-v3.1.blend), scene `Modelo VIII - Architectural Model`. It is made from [v3](../assets/models/Modelo-VIII-reviewed-v3.blend) by `python3 scripts/run_build_v3.py --stage export` (S07a). It is built from the unchanged [v2 master](../assets/models/Modelo-VIII-reviewed-v2.blend) by `scripts/run_build_v3.py` (S06a). Previews: [ground](../assets/previews/house-ground-floor-v3.png), [upper](../assets/previews/house-upper-floor-v3.png).
- Presentation checkpoint: [Modelo-VIII-marketing-tour-v2.blend](../assets/models/Modelo-VIII-marketing-tour-v2.blend), scene `Marketing Walkthrough`. **Stale since v3**: it predates the S06a corrections.
- Current video: [walkthrough v2](../assets/video/Modelo-VIII-walkthrough-v2.mp4), 60 seconds, 1280×720, H.264 at 24 fps, AAC stereo. Original frames were 6 fps, interpolated during encoding.
- The two Blender files are separate copies. Future changes require an explicit presentation refresh.

## Evidence and confidence

- Owner confirmed that the supplied Santa Isabel-named PDF is the intended Montecentro/Carolina design.
- Prior v2 review compared A-1 (PDF 2), A-5 (PDF 6), A-6 (PDF 7), and floor/roof references on A-3/A-4. Fixture directions, primary basin count, window D/E/F module counts, slab width and floor/roof geometry were checked. See [revision review](../archive/review-notes/revision-2-audit.md) and [evidence](../evidence/v2/).
- Prior video validation decoded the entire file and reviewed 16 shots. This is recorded historical evidence, not a claim that repository CI renders or visually inspects video.
- Bootstrap copies retain original bytes; asset registry records SHA-256 and sizes. Read-only Blender 5.2.3 audits of both current files passed 25 checks each: evaluated slab dimensions/levels, actual WC geometry direction, primary basins, D/E/F counts and external image/library availability. Reports are under evidence/v2/bootstrap-*.json. This is geometry regression and dependency review, not comprehensive drawing certification.

## Limits

Generic fixtures, simplified construction, provisional finishes and virtual furniture remain. Hidden structure/services, roof drainage falls, precise weatherproofing and site survey are incomplete. Door sizes, stair annotations, front glazing head heights and printed area totals require reconciliation. No construction certification is implied.

UE 5.8.4 is installed on the owner's M4 Mac mini. The project is at `unreal/ModelVIII/` (S02): Git holds its .uproject and Config/, and its content is in dated iCloud archives (D013, [UNREAL_PROJECT.md](UNREAL_PROJECT.md)). Scene reimports of the house, group by group, were proven in S09 ([UPDATE_RUNBOOK.md](UPDATE_RUNBOOK.md)). The Blender MCP connection does not itself establish Unreal control.

## PIPE-001 FBX export (Blender side)

[Powder room export](../exports/pipe001-powder-room/export-spec.json): ground-floor powder room shell, Door 7, Window F, toilet and lavatory (faucet and waste-trap curves converted to mesh in memory), ground slab and a 1 m reference cube. It was produced from the unchanged v2 master by `python3 scripts/run_fbx_export.py --spec exports/pipe001-powder-room/export-spec.json`. The [export record](../exports/pipe001-powder-room/export-record.json) passed 10 checks. The FBX states 100 cm per unit and the cube measures 100 cm. All 31 objects survive a re-import into an empty Blender file, and the 30 meshes match their source bounds within 1 mm. This proves the file is self-consistent; it is not Unreal evidence. The settings are candidates for this test, not an approved preset.

## PIPE-001 Unreal import (first import only)

UE 5.8.4 imported the powder room FBX with Interchange scene import (`scripts/unreal/pipe001_import.py`) into a test level of the owner's local project. `scripts/unreal/pipe001_verify.py` passed 6 checks ([report](../exports/pipe001-powder-room/unreal-import-check.json)). All 30 meshes match their Blender bounds exactly once Y is negated, the cube is 100 cm, the slab 767.08 cm, and the powder toilet faces Unreal −Y (Blender +Y). Actor labels are sanitized object names, but static mesh assets take Blender mesh-data names such as `Cube_208`, which a reimport may not keep stable. The translucent glass landed on a Nanite mesh, which Nanite rejects, and 49 normal/tangent warnings were logged but not reviewed visually. On macOS, UE 5.8 needs full Xcode 26.1.1 plus the Metal toolchain even for Blueprint projects. The local project is `ModelVIII/` at the repository root (Third Person template), untracked; moving it under unreal/ is pending an owner decision. [Session](sessions/2026-11-01-claude-pipe001-unreal-import.md).

## Full-house build plan

A 21-session plan to bring the whole house into Unreal as a realistic, cinematic, 1:1 model of the architect's and engineers' drawings is in [docs/build-plan/](build-plan/README.md) (D009). S00 is done (2026-11-01). The owner's scope is recorded as D010–D014:

- **Deliverables:** a cinematic video (1080p, about 90 s, music only), an in-editor walkthrough and stills.
- **Engineers' sheets:** visible E/P/S elements are in scope.
- **Finishes and site:** the tile-selection sheet plus `proposed` finishes; an illustrative site.
- **Storage:** Git for config and scripts; Unreal content in dated iCloud Drive archives.
- **Project:** move to unreal/ModelVIII and add First Person.
- **Budget and tools:** free/CC0 only; S01 tools approved for vetting. The plan separates accuracy (tolerances, scripted checks) from realism (owner-reviewed looks). The engineers' S, E and P sheets, unused so far, enter through S04/S05. No new tool or downloaded asset is used until it passes [TOOLING_SECURITY.md](TOOLING_SECURITY.md). Epic's official Claude Code plugin for Unreal, and the engine's matching MCP server, are pre-reviewed but not installed.

## Tooling (S01, done 2026-11-01)

Approved tools after review (D015, register in TOOLING_SECURITY.md):

- **Epic's Claude plugin for Unreal:** v3.1.1, installed for this project only.
- **Unreal's MCP server:** the ModelContextProtocol plugin with EditorToolset only, on 127.0.0.1:8100. An MCP smoke test matched the PIPE-001 report.
- **The Blender MCP:** now pinned to 2.2.6, with its anonymous telemetry turned off.
- **An offline scanner:** `scripts/scan_quarantine.py`.

Snyk's scanner was not adopted, because it uploads skill and tool text. Agents can now drive Unreal through MCP instead of screen control.

## Drawing register (S04, done 2026-11-01)

All 19 pages are indexed in [DRAWING_REGISTER.md](DRAWING_REGISTER.md):

- **Sheets:** T-1, A-1…A-7, P-1…P-3, M-1, E-1…E-3, S-1…S-4. The plumbing legend's P-1…P-9 are fixture tags, not sheets.
- **Set identity:** the Montecentro house model (54 units, APM Homes; Lopez Engineering Group), sheets dated Sept 2024 and OGPe-stamped 2024-12-11.
- **Finishes:** A-6 holds a finish schedule naming material types but not products.

[RFI.md](RFI.md) lists ten questions for the architect (fifteen since 2026-11-03, RFI-006 answered) and four owner questions. Key new items:

- the side facades exist only as "corner options" (RFI-005);
- a possible motorised carport door (RFI-006; answered 2026-11-03: a glass sectional garage door, D022, with its size and headroom asked in RFI-014);
- no light-fixture schedule (RFI-007);
- solar water heater and A/C condensers on the roof (RFI-010);
- the A/C units: the owner chose to model them as generic units (D017);
- RFI-011 (added in S05): A-1 draws ten type-6 doors against nine in the schedule, and door 5 is unlocated.

The owner also answered the other owner questions in D017: a generic Puerto Rico site, N.I.C. appliances shown as staging, and the A-6 finish schedule followed.

DRAW-002 and DRAW-004 are now quantified.

## Accuracy audit (S05 part a, done 2026-11-01)

`scripts/run_room_audit.py` compared the unchanged v2 master with 117 drawing checks: 95 ok, 8 wrong, 14 missing ([findings](ACCURACY_FINDINGS.md)).

- **Matches:** room sizes on both floors, every facade segment and window opening, and all levels.
- **Wrong:**
  - the kitchen return wall is 6" where A-1 draws 4" (kitchen 2" narrow);
  - the storage closet and carport right bay are 1'-0" off (carport right bay 20'-0" against 21'-0");
  - the front piers are 12" deep against 10";
  - the display grade is 3/4" low.
- **Missing:**
  - the Bedroom 2 and master WC door leaves;
  - the water heater;
  - all E/P/M and roof-drain elements, plus the microwave and oven.

The fixes go to S06; the remaining detail checks go to S05b.

## Accuracy audit part b (S05b, done 2026-11-01)

The audit now has 166 checks. On the unchanged v2 master: 123 ok, 24 wrong, 19 missing; the 117 part a results are identical. New findings F-14…F-21 are in [ACCURACY_FINDINGS.md](ACCURACY_FINDINGS.md), part b.

- **Matches:** the kitchen island, aisles, counter depths and heights; the half-bath and master-bath fixture centrelines; vanity and shower-glass heights; window heads and sills. The side facades match both A-3 "corner option" elevations, which are simply the right and left sides.
- **Wrong:**
  - the master bedroom is 3" short (12'-8" against 12'-11"; one partition sits too far forward);
  - the kitchen's right run should be counter 1'-7", a tall microwave/oven cabinet 2'-6", then a 3'-2" refrigerator space;
  - the shared-bath WC is 1" off, the laundry sink 3" off, and the master vanity 2" too deep;
  - the stair window G is 1" high;
  - the parapets are 4" and straddle the roof edge, where A-2 draws 6" inside it;
  - the front slab edge is a 10" upturned curb (planter) on S-2, against v2's 6" fascia.
- **Missing:** the kitchen wall cabinets, bulkhead and backsplash; the tall oven cabinet; mirrors; the laundry wire shelf.
- **Engineer sheets:** 169 visible elements are tabulated with room, position and mount in `evidence/v3/element-positions.json`:
  - 29 lights, 29 switches, 37 receptacles, 3 special-purpose outlets, 5 smoke detectors and 12 low-voltage outlets;
  - 6 A/C heads and 6 roof units;
  - 9 roof drains and 8 splash blocks;
  - the plumbing items, meter and load centre.

  The E, P and M plans register on A-1 to the point, so positions are good to the sheets' ±5 cm.
- **New RFIs:** RFI-012 (six A/C units on M-1, four A/C circuits on E-1) and RFI-013 (kitchen–stair wall 5" or 6").
- **RFI-003 extended:** A-3/A-4 show a 19'-6" volume along the right side that A-2 lacks, and a 7'-1" carport opening that S-2 does not support.

## v3 master (S06a, done 2026-11-01)

The v3 master fixes every architectural finding the audit found: F-01…F-06 and F-14…F-21, plus F-22, found while fixing.

- **F-22:** the bedroom 1 door was set sideways in a gap in the central partition. Per A-1, the partition runs to the hall end and both bedroom doors open off it. The bedroom 2 door was also missing.
- **Changes:**
  - the kitchen return wall, the storage closet and carport bay, the pier depth and the grade;
  - the master bedroom partition, and the kitchen's right run with its wall cabinets, bulkhead and backsplash;
  - three fixture offsets, a mirror and the laundry shelf, window G;
  - 6" parapets, and the front slab edge as S-2's upturned curb;
  - the missing doors.
- **Results:** room audit of v3: 156 ok, 1 wrong, 12 missing; v2 gives 123 / 27 / 19 on the same 169 checks. Nothing that was right in v2 changed. Master audit: 25/25.
- **Still open on v3:**
  - ST-02, the carport opening, waits on RFI-003;
  - 11 presence checks for the engineer-sheet elements, for S06b;
  - the microwave and oven models, for S16.
- **Records:** project.json now points at v3. `evidence/v3/build-v3-record.json` lists all 78 object changes. Every changed object carries a `fix_ref`.

## Engineer-sheet elements (S06b, done 2026-11-01)

v3 now holds the 169 visible electrical, plumbing, A/C and roof-drainage items from the engineers' sheets, each a simple generic housing at its drawn position. That covers:

- 29 light fixtures, 29 switches, 37 receptacles, 3 special outlets, 5 smoke detectors and 12 low-voltage outlets;
- 6 A/C heads and 6 roof units;
- 9 roof drains and 8 splash blocks;
- the plumbing items, the meter and the load centre.

They come with these additions and limits:

- **Solar heater:** a `proposed` solar water heater sits on the roof (RFI-010).
- **F-23:** a missing porch canopy (A-2) was found and added.
- **Heights:** those the sheets do not give are labelled `proposed`.
- **Results:** room audit of v3: 169 ok, 1 wrong (ST-02, RFI-003), 1 missing (the appliance models, S16) over 171 checks. The new position check EP-01 confirms every element within 5 cm of its drawn spot along the checked axes; 7 items moved to fit and are listed. Master audit 25/25.

## Export readiness (S07a, done 2026-11-01)

v3.1 is v3 made ready to export. Nothing moved: the room audit is identical to v3's and the master audit passes 25/25.

- **Names:** every mesh's data now has its object's name (391 renamed), so Unreal asset names stay stable.
- **UVs:** every mesh has UVs. Architecture (373 meshes) has a box projection at 1 UV unit = 1 m, for tiling textures. 222 other meshes had none and got the same projection; 26 fixtures keep their own. No material reads UVs yet, so nothing looks different.
- **Normals and walls:** normals are consistent, no wall is open, and only a hidden 9.96 cm stub and a 2" shower curb are under 10 cm.
- **Cleanup:** two empty v2 meshes are removed.
- **Materials:** `exports/material-map.json` plans the Unreal material for each Blender material (proposed).
- **Export format:** FBX, one file per collection (D018), confirmed by S07b below.

## Unreal format test (S07b, done 2026-11-02)

The 92 meshes of collections 06 and 09 were imported into scratch levels under `/Game/Tests/S07b` in the owner's local project, which is not in Git. Six Unreal-side edits were made, and the scene was reimported after Blender edits: two walls moved 10 cm, one wall's mesh raised 5 cm. `scripts/unreal/s07b_format_test.py` ran the test; its record is `evidence/v3/unreal-format-test.json`.

- **FBX:** every object arrived as its own actor, named after the object:
  - positions within 0.005 cm (Blender Y becomes Unreal −Y, as in PIPE-001);
  - materials named after the Blender ones;
  - 22 of 22 parent links kept, and UVs on every mesh.

  On reimport, a wall whose mesh was raised 5 cm in Blender updated and kept the material given to it in Unreal. Material overrides and Unreal-side moves also survived. A wall moved in Blender moved only with the "Preserve Editor Changed Properties" reimport setting, so S08 must use it. Even then, an actor that had also been moved in Unreal kept its Unreal position in the reimport tested.
- **USD** (the USD Importer plugin, switched on for the test only): everything became one `root` actor with 74 parts named `…_0`, so none of the Unreal-side edits could be made. Its reimport added 4 meshes and 10 material copies, and the level's actor list then had 3 repeated entries, `root` among them.
- **For S08:**
  - mesh asset names still carry `_001` suffixes on bevelled meshes, so export them under the object names;
  - no collision is generated;
  - scripted imports show "Unable to Check Out" dialogs that need an OK.

## Unreal project baseline (S02, done 2026-11-02)

- **Location:** the project moved from the repository root to `unreal/ModelVIII/`. The powder-room check passes 6 of 6 there, with all 30 meshes exactly where they were.
- **First Person:** the First Person pack is added.
- **Settings:** recorded in [UNREAL_PROJECT.md](UNREAL_PROJECT.md). Lumen runs on software ray tracing (D008), with distance fields, virtual shadow maps and TSR. Auto exposure stays the engine default project-wide, because switching it off would make every level without a post-process volume render white; `L_LookDev` (S10) and, since S11 step 5, `L_House` (EV 11, D030) have manual exposure from their own volumes.
- **Folders:** `/Game/House/{Maps, Architecture, Materials, Textures, Fixtures, Staging, Lighting, Cinematics}` are created.
- **Storage:** Git tracks only the .uproject and Config/. `scripts/archive_unreal.py` made the first iCloud Drive archive, recorded in `unreal/archives.json` (594 files, 77 MB). A restore from it rebuilt an identical file tree (empty folders aside).

## PIPE-001 reimport proof (S03, done 2026-11-02, with exceptions)

The powder room was exported from v3.1 with stable mesh names. Unreal's 30 meshes now carry their object names, with no `.001` suffixes. It was imported fresh into `L_PIPE001_PowderRoom_v31` with the "Preserve Editor Changed Properties" pipeline. The first check passed 7/7 with 0.0 cm drift.

- **Test edit:** in a throwaway copy of the master, the lavatory moved 5 cm and was reimported. It arrived exactly. An orange test material on the lavatory and a wall survived, and no asset was added or lost. A second reimport put it back, again 7/7.
- **Collision:** a Play test first fell through the floor. `apply_mesh_rules.py` then gave every mesh exact-shape collision, no collision on the closed door leaf (set on the mesh, since a per-actor setting is overridden in play), and Nanite off for glass and water.
  - Play now stands on the floor, and walls block.
  - Traces show Door 7's opening is clear.
  - All of this survived both reimports.
- **Final check:** after the code review hardened the three Unreal scripts, a third reimport, a read-only rules check (30/30 meshes pass) and the check (8/8, including no leftover pieces) all passed.
- **Still open:**
  - Unreal's template characters are 68–70 cm wide, wider than Door 7's 63.1 cm opening, so walking through it waits for a narrower walkthrough character (S12, TOUR-001).
  - Door leaves have no collision for now (D019, provisional).
  - Objects added, deleted or renamed in Blender are untested (S09).
  - 40 normal/tangent warnings await a Normals-view look (IMPORT-002).
  - Each scripted import raises "Unable to Check Out" dialogs (IMPORT-001).

## Full house in Unreal (S08, done 2026-11-02)

- **Export:** the v3.1 master in 14 FBX groups (`exports/house-v3.1/`, D018): one per numbered collection 01–09 and 12–15, plus the two porch steps. 626 meshes and 4 empties, all groups passing their checks. Left out: the hidden front carport beam, and collection 10's ground, driveway, walkway, cameras and lights (S15 and Unreal).
- **Unreal layout (D021):** `/Game/House/Maps/L_House` for lighting and staging, with one always-loaded sub-level per group holding only imported geometry. The PlayerStart is 1 m inside Door 1.
- **Check (`verify_house.py`, 18/18):**
  - every mesh matched once, with a maximum drift of 0.0001 cm;
  - each actor is in its own sub-level, and every asset is named after its mesh;
  - slabs are 767.08 cm wide, with tops at 0, 259.08 and 515.62 cm;
  - the three toilets face the right way;
  - windows: D 13, E 2, F 3;
  - the house's levels are saved.
- **Mesh rules:** exact-shape collision on all 626 meshes; Nanite off on 37 translucent meshes (35 glass panes and 2 shower screens); no collision on 13 door leaves and their handles. Glass Doors 1–3 stay solid (D019 addendum).
- **Tests:** a no-change reimport of the porch steps added and lost nothing. The powder-room check still passes 8/8. The owner's Play test found floors, walls and stairs working.
- **IMPORT-001 fixed:** the "Unable to Check Out" messages came from `save_current_level()`, which checks a level out even with revision control off. The scripts now save another way, and none appeared.
- **Evidence:** reports in `exports/house-v3.1/`, and plan pictures (`evidence/unreal/2026-11-02-s08-house-*.jpg`; the ground floor is partly lost in shadow, so the reports are the completeness evidence).
- **Open:**
  - normal/tangent warnings now on 425 meshes (IMPORT-002, for S10);
  - 44 per-group material copies (D021);
  - walking every doorway (TOUR-001);
  - a Blender edit reimported into the house (S09).
- **Backup:** `ModelVIII-20261103T025955Z.zip` (milestone). [Session](sessions/2026-11-02-claude-s08-full-house-import.md).

## Question sheet update (2026-11-03)

- **The architect/engineer question sheet ([RFI.md](RFI.md)) now has 15 RFIs:**
  - RFI-006 is answered by the owner: the carport has a glass sectional garage door (D022).
  - RFI-014 asks for that door's size, header, track headroom, motor position and glass.
  - RFI-015 lists six electrical symbols that land on a window or past a wall end in the model (found in S06b).
  - RFI-010 now notes a roof A/C unit drawn on a roof drain.
  - RFI-001 now records the plan's 3'-8" Door 1 opening against the schedule's 3'-3".
- **Construction watch list:** the sheet now ends with "What each open item could mean on site", the risk on site and who it affects for every open RFI.
- **Scope:** the owner keeps the walkthrough and the accuracy work (D022).

## Update loop (S09, done 2026-11-03)

- **Real change:** the glass sectional garage door (D022) went into the build scripts (`fix_garage_door`, run last). Both master stages were rebuilt.
  - The new build record differs from the old one by the door's 2 objects only.
  - The room audits are unchanged (169 ok / 1 wrong / 1 missing) and the master audit is 25/25.
  - The export listed group 04 as the only one to reimport. In Unreal, the reimport added exactly the door's 2 meshes, and the check passed 18/18.
- **Test:** a throwaway copy moved Door 3 by 10 cm, lengthened a powder-room wall 10 cm, deleted Door 4's handle and renamed the under-stair closet side wall. Every change arrived in Unreal, and the check passed 18/18 against the test records.
- **Finding:** reimporting with `L_House` open replaced every actor of each reimported group. All four material overrides made in Unreal were lost, even on an unchanged group. The cause is in Interchange's actor lookup for streamed sub-levels (D021).
- **Fix:** `import_house.py --reimport` now opens each group's sub-level on its own. With it, all four overrides survived, including on Door 3 as Blender moved it back. The persistent-level light and prop survived throughout.
- **Leftovers:** Blender deletes and renames leave mesh assets behind. `verify_house.py` now reports them, and `import_house.py --delete-orphans` removes them.
- **Result:** the house matches the master with the door, and the final check passed 19/19 (628 meshes).
- **Tooling:**
  - `run_house_export.py` lists the groups to reimport, comparing bounds, a shape fingerprint, materials and parents, and has a test mode;
  - `make_test_revision.py` gained stretch, delete and rename;
  - `s09_overrides.py` applies, checks and removes the representative Unreal-side work.
- **Records:** the runbook is [UPDATE_RUNBOOK.md](UPDATE_RUNBOOK.md); evidence is in `evidence/unreal/2026-11-03-s09/`. Backup: `ModelVIII-20261103T215420Z.zip`. [Session](sessions/2026-11-03-claude-s09-update-loop.md).

## Look-dev foundation (S10, done 2026-11-04)

- **Material system (D023):** five shared master materials (`M_Arch_Opaque`, `_Wood`, `_Metal`, `_Ceramic`, `_Glass`), 15 house instances (one per Blender material) and 3 look-dev helpers.
  - All of them are written from one file, `unreal/lookdev/materials.json`, by `scripts/unreal/lookdev_build.py`, which reads every value back.
  - The rulebook, with every setting's sensible range, is [LOOKDEV.md](LOOKDEV.md). Every look is `proposed` until the owner approves one in S11.
- **Textures:** four Poly Haven CC0 sets at 2K, approved by the owner and checked (MD5, scan), registered in [ASSET_SOURCES.md](ASSET_SOURCES.md):
  - painted plaster, exposed concrete and oak veneer;
  - a partly cloudy sky HDRI.

  Floor and facade tiles are a procedural grid at the owner's sizes: floor 60 × 60 cm, facade 30 × 60 cm (`proposed`, RFI-008/009). Porcelain and chrome are flat glossy colours.
- **On the house:** `lookdev_assign.py` put an instance on 628 of 629 material slots as actor overrides. The 1 m scale cube is the one expected exception. The 44 imported materials are untouched.
  - The 2 overrides in group 10 survived a no-change reimport of that group (S09 proved overrides survive changing reimports; the other groups were not reimported in S10).
  - A material on a mesh asset also survived a no-change reimport, but actor overrides stay the rule.
  - The check passed 19/19 afterwards, so the materials moved no geometry.
- **Review level:** `/Game/House/Maps/L_LookDev` holds an HDRI sky with manual exposure, a 6 m tiled floor, a sample wall of 15 cubes, a 1 m cube, a grey card and a chrome ball. A top view confirmed **a 60 cm tile measures 60 cm**.
- **Mesh rules:** Nanite now follows the materials both ways. 41 translucent meshes (glass, shower screens, the three WC water surfaces) have it off, every other mesh has it on, with 0 breaks. A false match on "Roof_waterproofing" was caught and fixed.
- **Frame rates on this Mac** (Epic quality, software Lumen, a Play window asked for at 1920 × 1080 that Unreal reported as 1920 × 956):

  | Where | fps |
  | --- | --- |
  | House, four spots | 30.8–36.3 |
  | `L_LookDev` | 60 (median 61.9; probably the editor's frame-rate limit, so the room has headroom) |

  Smooth enough to review and walk through. The film is rendered offline, frame by frame, so its quality does not depend on these numbers.
- **Still plain:** light, sky and exposure are the template's (auto exposure on, a blue sky light), which makes walls read bluish and blotchy. There is no site yet. The imported normals are not yet inspected (IMPORT-002, now S11).
- **Records:** evidence is in `evidence/unreal/2026-11-03-s10/` and `evidence/lookdev/`. Backup: `ModelVIII-20261104T152614Z.zip` (milestone). [Session](sessions/2026-11-03-claude-s10-look-dev.md).

## Stair corrections (2026-11-04, D024)

The owner saw two problems on the walkthroughs. The investigation found three errors, all carried over from v2, and the owner approved fixing all three ([ACCURACY_FINDINGS.md](ACCURACY_FINDINGS.md)):

| Fix | What was wrong | What the build does now | Drawing |
| --- | --- | --- | --- |
| F-24 | The storage closet's side wall rose 5'-0" and stuck up through the landing | Lowers it to 3'-7", under the landing slab | A-7 section A |
| F-25 | A 3'-2" piece of the stair / walk-in closet wall was missing, leaving an opening at the top of the second flight on the left | Adds the piece, floor to ceiling, like its neighbours (a block wall on A-1) | A-1, A-7 |
| F-26 | The second flight's open side had no guard over the first flight | Adds a 4" plastered guard wall between the flights, its top 3'-0 3/4" above the nosings | A-7 plan, sections A and B |

- **Side effect, intended:** the stair switch E1-098 now sits on the new wall piece at its drawn spot, so RFI-015 lists five symbols, not six.
- **New question:** RFI-016 asks whether the stair guards are solid walls or railings, in what finish, and whether there is a handrail. Until it is answered, the hall end keeps v2's bronze rail and there is no handrail.
- **Checks:**
  - room audits 173 ok / 1 wrong / 1 missing of 175, with 4 new checks (GF-43, UF-57, UF-58, UF-59); the open items are unchanged (ST-02, PR-09);
  - master audit 25/25;
  - export 14 groups and 630 meshes.
- **In Unreal:**
  - groups 06, 07, 08 and 14 reimported, adding the 2 new meshes;
  - mesh rules set on the 2 new meshes, 0 breaks;
  - look-dev materials on 630 of 631 slots;
  - verify 19/19.

  Group 08 gained its own imported "Warm white plaster" material (45 imported materials now); the actor overrides cover it, as everywhere else.
- **Records:** before/after pictures are in `evidence/v3/stair-review-2026-11-04/`, Unreal evidence is in `evidence/unreal/2026-11-04-stairs/`. Backup: `ModelVIII-20261105T032813Z.zip`. [Session](sessions/2026-11-04-claude-stair-fixes.md).

## Reference room (S11, 2026-11-05 to 2026-11-11, done)

The living, dining and kitchen were brought to the first owner look approval (LOOK-001), in seven steps, each with its own owner gate ([session record](sessions/2026-11-05-claude-s11-living-kitchen.md)). The owner approved the look on 2026-11-11 (D034, [step 7](sessions/2026-11-11-claude-s11-step7.md)); the bullets below are the history of the early steps.

- **Step 1, inspection (done):** the area was compared with A-5 and A-6, and 12 pictures were taken in Lit and World Normal (`scripts/unreal/s11_views.py`). It found F-27…F-29 and no visible shading fault (IMPORT-002).
- **Step 2, Blender detail (done 2026-11-06, D026):**
  - F-27: the island cabinet is now 2'-0" deep under the drawn top, with a 1'-3" overhang (`provisional`);
  - F-28: plaster ceilings;
  - F-29: a 3" tile base in the living, dining and family rooms;
  - kitchen doors, drawers, handles and toe kicks, and a 4" stone band under linear backsplash tile.
- **Step 2 checks:** room audits 181 ok / 1 wrong / 1 missing of 183; master audit 25/25; groups 01, 02, 03 and 09 reimported (644 meshes); look-dev on 646 of 647 slots; verify 19/19. Backup: `ModelVIII-20261106T215346Z.zip`.
- **Look-dev fix:** rebuilding a master material left about half its old nodes behind (a UE 5.8 behaviour). `lookdev_graph.clear()` now removes them all.
- **Paused 2026-11-06 after step 2:** the owner is giving the project to ChatGPT for a while. Claude's claims are released, and the hand-over backup is the milestone `ModelVIII-20261106T220956Z.zip`. Continue from the S11 branch (PR #20), not main; [HANDOFF.md](HANDOFF.md) explains why.
- **Open flaw:** in Unreal, parts of the tile floor render as the slab's concrete, and which parts changes with the camera and from one run to the next. In Blender and in the FBX the tile sits 7.6 mm above the slab, and verify's bounds check passed; the cause is not established yet. The S11 checklist forbids this, and step 3 starts with a test for it.

## Interior rollout (S12, 2026-11-12 to 16, done)

- **Step 1, the survey (done 2026-11-12, read-only):** every interior S11 did not dress (the half bath, the ground-floor hall and stair, the storage closet, the upstairs hall, bedrooms 1–3, the master bedroom, the walk-in closets, closet 19, the linen closet, the laundry and both bathrooms with the master WC) was compared with A-1, A-5, A-6, A-7, E-1 and P-1, with A-1's and A-5's vectors, and with the v3.1 export records. Nothing in the model or in Unreal changed ([session](sessions/2026-11-12-claude-s12-survey.md)).
- **Findings F-42…F-48** ([ACCURACY_FINDINGS.md](ACCURACY_FINDINGS.md); [sheet](../evidence/v3/s12-survey/s12-survey-findings.jpg)):
  - both shower screens close their showers; A-1 and A-5 draw 2'-6" fixed panels with an open entry (F-42);
  - an undrawn 4" wall in the master WC puts door 7 4" left of its drawn opening; A-5's written chains there start 4" inside the exterior wall, so they add up 4" short of the drawing (F-43, RFI-017);
  - the half bath has a bare basin where A-5 draws a wall-hung vanity (F-44);
  - the laundry sink is an oak cabinet about 2'-11" wide where A-5 draws a tub on legs about 1'-7" wide (F-45);
  - the storage closet's left wall stops at 6'-9 5/8", leaving a 1'-0" × 1'-2" hole from the passage at door 3 to the carport (F-46; from the export bounds, not yet seen in a picture);
  - the storage closet has floor tile where A-6 asks for polished concrete and no base (F-47);
  - v2's closet shelves float 2–31 cm off the walls, where A-6 details a wire shelf with a hanger rod at 6'-0" and A-1 draws 1'-6" outlines; the linen closet is empty (F-48; RFI-018 asks whether the closet doors are glass or mirror).
- **Also missing:** the 3" tile base in every room of the survey but the storage closet, shower wall tile to 8'-0" and mosaic floors (A-6), shower heads and linear drains, and wall-hung vanities with drawers (A-5). Toilet facings rechecked (D003 ok).
- **Checks:** 34 proposed checks in the room audit's format ([s12-survey-checks.json](../evidence/v3/s12-survey-checks.json)) ran read-only on v3.1: 11 wrong, 23 missing, as expected before any fix. The house's own audit is unchanged (225 ok of 227).
- **Step 2, the Blender rebuild (built 2026-11-12, D037; [session](sessions/2026-11-12-claude-s12-step2.md)):** the owner approved the list ("Approve the list"). `scripts/interior_detail.py` and `build_v3.py`'s `fix_interiors`: the tile base in every room and stepped on the stair; 2'-6" shower panels; shower wall tile (new material `Bathroom wall tile`) to the ceiling, also behind the WCs; shower heads, valves and drains; wall-hung vanities with drawers and the half bath's new vanity; the laundry tub on legs; wire closet shelves with rods (new material `Wire shelving`); the wall fill by door 3; the carport's and the storage closet's floors in the new `Polished concrete floor`; the master WC's extra wall removed and door 7 at the partition; plaster on the stair's undersides and stair-well edges. 89 new build changes, the 346 earlier ones identical; room audits 267 ok of 269 (ST-02, PR-09) with the survey's checks and seven more; master audit 25/25; 666 meshes. The three new materials have `proposed` Unreal instances ([pictures](../evidence/v3/s12-step2/blender-views.jpg)). The code review found **F-49**: v2's front-facade frame ran through the master shower, a 1'-1" ledge along its front wall and a column in its corner; the owner chose to fix it first (D038), and it is fixed (check UF-99).
- **In Unreal (2026-11-13):** the no-change test from this worktree passed (Unreal now reads its FBX files); groups 01, 02, 03, 06, 07, 08, 09, 13 and 14 reimported, mesh rules on 684 meshes (0 breaks), 18 orphan meshes deleted, look-dev rebuilt (27 instances) and applied (676/677 slots, 0 mismatched), house check **19/19** with 666 meshes; twenty lit pictures ([sheet](../evidence/unreal/2026-11-13-s12-step2/s12-unreal-lit.jpg)). The owner approved the changes ("Approve the changes").
- **Backup:** `ModelVIII-20261113T190940Z.zip` (510 MB, verified; Unreal closed); the prune moved `ModelVIII-20261111T223117Z.zip` to the Trash.
- **Step 3, the looks (2026-11-13, D039; [session](sessions/2026-11-13-claude-s12-looks.md)):** the owner decided ten looks one at a time: stacked bath wall tile set out from the shower floors, a 5 × 5 cm shower mosaic, one piece per stair step, a silvered mirror, a smoother ceiling plaster, plain white shelves, clear-glass closet doors (RFI-018 open) and the rooms' 18 E-1 lights (13 ceiling lights, 5 sconces; RFI-007). Data only: `materials.json`, `lighting.json`.
- **Step 4, the stills (2026-11-14 to 16):** the first stills showed the floor tile where the shower mosaic should be, and no drains. With `r.Nanite 0` both appeared: Nanite drew the group 02 upper floor finish, a 16 m × 8 mm sheet, over the 2 cm shower floors. That sheet now draws with its fallback mesh, as the ground floor's has since S11 (`lookdev_assign.py`'s `FLOOR_FALLBACKS`; check 676/677 slots, floor fallback 2/2). 72 stills (18 spots, day at 0/-1, lights on at -1/-2; [day sheet](../evidence/unreal/2026-11-13-s12-looks/s12-looks-day-exp0.jpg)); the checklist passed with notes (LOOKDEV.md); house check 19/19. The shared bath's mirror stays dark at a grazing angle (D008, accepted).
- **Approved (2026-11-16):** "Approve, concrete later": 9 instances (4 of them room variants) and the 18 lights are `approved`; `MI_Concrete_Polished` stays `proposed` (it reads as a concrete wall, not a polished floor) for S13 to set with the carport.
- **Backup:** `ModelVIII-20261116T204744Z.zip` (510 MB, verified; Unreal closed); the prune moved `ModelVIII-20261112T011107Z.zip` to the Trash; claim released.
- **S12 is done.** Next: S13, the exterior envelope (it also sets the carport's and the storage closet's polished concrete).

## Exterior envelope (S13, 2026-11-17 to 18, done)

- **Step 1, the survey (read-only, 2026-11-17; [session](sessions/2026-11-17-claude-s13-survey.md)):** the four facades, the roof and the carport of v3.1 compared with A-3 (and its vectors), A-6, A-2, A-1, E-1 and T-1's rendering. Findings F-50…F-57 ([ACCURACY_FINDINGS.md](ACCURACY_FINDINGS.md)): the frame around the master window should be a 2'-6" box on the front plane, but the model's top band is a 10" strip 2'-2" back (F-50); A-3's 1'-0" exposed-concrete piece at the right front is missing (F-51); the slab edges wear concrete on every facade, 17.4 m², where the drawings plaster (F-52); window and door frames are 2.7 cm bars with no sills or drips where A-6 draws profiles about 3 5/8" (F-53); windows D lack their two sashes (F-54); door 1 lacks its long pull bar (F-55); the roof is flat where A-2 draws falls (F-56, owner's choice); the drain outlets are missing (F-57). RFI-019: window D's operation and window C's width. Ten proposed checks, run on v3.1: 1 ok, 5 wrong, 4 missing ([s13-survey-audit.json](../evidence/v3/s13-survey-audit.json)); pictures in [evidence/v3/s13-survey/](../evidence/v3/s13-survey/).
- **Step 2, Blender half (2026-11-17, D040; [session](sessions/2026-11-17-claude-s13-step2.md)):** the owner answered "Approve the list" (no roof falls). `scripts/exterior_detail.py` (18 tests) and `build_v3.py`'s `fix_exteriors`: the front frame's top band on the front plane and its 1'-8" left member (F-50); a 1'-0" exposed-concrete panel in the right wall (F-51); plaster on the slab edges (F-52); every window and glass door at A-6's sightlines with sills and drips (F-53), window D's meeting rails (F-54), door 1's 3'-0" pull bar (F-55); leader outlets (F-57); two floating splash blocks down (F-58); overlapping surfaces on the facades cleared (F-59). Room audits 284 ok of 286 (ST-02, PR-09 as before; EX-01…EX-17 ok), master audit 25/25; export: groups 01, 02, 03, 04, 05, 13 changed, 39 objects added, none removed, 705 meshes. Pictures in [evidence/v3/s13-step2/](../evidence/v3/s13-step2/).
- **Step 2 in Unreal (2026-11-17):** the no-change test re-pointed every SceneImport asset to this worktree; groups 01, 02, 03, 04, 05 and 13 reimported (0 map errors, 39 new meshes, none removed), mesh rules 0 breaking, look-dev 717/718 with the floor fallback 2/2, house check 19/19 over 705 meshes; 22 exterior pictures ([sheet](../evidence/unreal/2026-11-17-s13-step2/s13-step2-unreal-sheet.jpg)). The owner answered "Approve the changes" (D040). Backup `ModelVIII-20261117T182036Z.zip` (verified; Unreal closed); claim released.
- **Step 3, the looks (2026-11-17, D041; [session](sessions/2026-11-17-claude-s13-looks.md)):** the owner chose a downloaded texture for the polished concrete (ambientCG Concrete 034, vetted and registered), a smoother and lighter exposed concrete, 60 × 120 cm light-grey facade tile, a white reflective roof, dark tinted glass in a black frame for the garage door, and the five outdoor lights as inside. In Unreal on 2026-11-18: build passed, look-dev 717/718 (floor fallback 2/2), 29 lights placed (609/609), house check 19/19, 30 pictures ([sheet](../evidence/unreal/2026-11-18-s13-looks/s13-looks-sheet.jpg)). Two known limits, which the owner chose to keep: the carport floor's faint 1.1 m repeat and garage glass lighter than T-1. Backup `ModelVIII-20261118T144306Z.zip` (verified; Unreal closed); claim released.
- **Step 4, the stills and the approval (2026-11-18, D042; [session](sessions/2026-11-18-claude-s13-stills.md)):** a thin dark line along the walls proved to be a 2 cm slit that Nanite drew at the slabs' edges; the three slabs now draw their fallback mesh (`floor fallback 5/5`). The five outdoor lights work; the checklist passed with notes; house check 19/19. The owner answered "Approve the looks". Backup `ModelVIII-20261118T164307Z.zip` (milestone, verified; Unreal closed); claim released.
- **S13 is done.** The owner merged PR #23 into `main` on 2026-11-19 (`26e3048`, CI passed).

## Lighting design (S14, 2026-11-24 to 26, done)

- **Step 1, the survey (read-only, 2026-11-24; [session](sessions/2026-11-24-claude-s14-survey.md)):** what S11–S13 already built against plan S14's five tasks. All 29 E-1 lights have their Unreal light (6 + 18 + 5, assumed types, RFI-007); the sun and sky are real for the neighbourhood with an assumed orientation (D029); one look time (3:30 pm) and one exposure for the whole map (EV 11; exterior pictures darkened by hand). A scan of the v3.1 export for pieces stopping short of a slab found F-60: the glass fronts of closets 8 and 9 stop 5.1 cm under the roof slab with nothing above, where A-6 schedules 8'-0" rough openings like the doors (F-39 missed them by name). Two proposed checks (UF-100, UF-101) run on v3.1: 2 wrong. Proposed step 2: F-60 in Blender (group 07), the `morning`, `golden-hour` and `twilight` looks (LOOK-002), an inside and an outside exposure, the white balance and tone curve written down, a light-leak pass in pictures, speed with every light on, source rows for every light, and stills for the owner's lighting review. Nothing in the model or in Unreal changed.
- **Step 2 (2026-11-24, D043; [session](sessions/2026-11-24-claude-s14-step2.md)):** F-60 fixed in both masters (`fix_door_heads` covers closets 8 and 9; room audits 286 ok of 288, UF-100/UF-101 ok) and in Unreal (group 07 reimported, house check 19/19). `lighting.json` gained five inside exposure boxes and an outside exposure per look (day EV 11 / 14), placed by `lighting_place.py` as bound volumes over the unbound one (672/672 checks); the three new looks as data; a sun below the horizon gets no surface light. White balance and tone curve written down; source rows for every light. The owner approved the pictures.
- **Step 3 (2026-11-24 to 26, D044; [session](sessions/2026-11-26-claude-s14-step3.md)):** the owner picked each new look's exposures from brackets (`morning` 11 / 14, `golden-hour` 10 / 13.5, `twilight` 5 / 6); a leak pass over 36 inside views, lights off under golden-hour's sun, found none; speed with every light on 10.5–22.1 fps, 13.9–28.7 after the ceiling lights' reach went from 15 m to 8 m (kept; pictures within 3 %); none on 24.2–29.5. The owner approved the lighting on [inside](../evidence/unreal/2026-11-24-s14-step3/s14-review-inside.jpg) and [outside](../evidence/unreal/2026-11-24-s14-step3/s14-review-outside.jpg) review sheets. Unreal left in `day`; house check 19/19; milestone backup `ModelVIII-20261126T183044Z.zip`; claim released. Follow-ups: LOOK-003 (a faint wall shading band), PERF-001 (speed with every light on inside).

## Site and landscape (S15, 2026-11-27 to 12-02, done)

- **Step 1, the site survey (read-only, 2026-11-27; [session](sessions/2026-11-27-claude-s15-survey.md)):** the owner gave the house's map pin and a satellite screenshot. Public data, with the owner's go-ahead: two USGS 3DEP 1 m lidar surveys (2018 and 2023–25) and OpenStreetMap. The lot is on a pad graded between 2018 and 2025 for a new subdivision, on the north edge of Urbanización Hacienda Isabel (barrio Jauca 2); an interior lot (no cross street within about 90 m: RFI-005's site question), almost flat (within 0.2 m at the house, 1.3 % along the street), with the existing houses' back yards about 1.8 m lower behind it. The street grid turns 8° ± 1.5° from north (three independent reads). If the carport faces the new street, as the pin says, the front faces about 8° (north) and `plan_y_bearing_deg` becomes 188: on the looks' date (15 February) the front then has no direct sun. Free CC0 plants found on Poly Haven (Bermuda grass, periwinkle, a jacaranda as a flamboyán stand-in, dry-forest trees, scrub); no free realistic palm. Evidence in [evidence/v3/s15-survey/](../evidence/v3/s15-survey/). The pin's coordinates stay out of the repository until the owner decides. Next: the owner confirms the facing and the step 2 list (ground, paving, walls).
- **Step 2, the ground, the paving and the walls (2026-11-27, D045; [session](sessions/2026-11-27-claude-s15-step2.md)):** the owner confirmed the facing (`plan_y_bearing_deg` 188: front about 8°, north) and approved the list. `scripts/site_detail.py` and `scripts/site_build.py` build two `.glb` models from `unreal/site/site.json` and the committed lidar heights (`assets/site/`, no coordinates): the ground (440 × 440 m) and the works (30 lots' lawns, driveways and walks, sidewalks, planting strips with the P-1 boxes, curbs, the street, side and rear walls). The street follows its graded bed's slope (+1.4 m east, −2.6 m west), each lot flat at its level, the house's lot at its grade. Checked under the house in Blender ([pictures](../evidence/v3/s15-step2/)) and by `scripts/test_site.py`. Unreal (2026-11-30): `scripts/unreal/s15_site_step2.py` (look-dev build, placement in `L_House_Site` with the S11 staging placer, mesh rules, the sun, the house check, pictures) passed every step: both models within 0.005 cm of their record, walkable collision, the sun 672/672 from the rear right, house check 19/19, 16 pictures ([sheet](../evidence/unreal/2026-11-30-s15-step2/s15-step2-site-sheet.jpg)). The lidar ground stops 220 m from the lot, and past it Unreal's dark sky below the horizon shows at the street's east end, over the rear wall and around the aerials: the owner approved the step and chose real land ("Approve, real land", D046). The 1 m scale cube stands half inside the west side wall (hide it in the stills).
- **The far land and sea (2026-11-30, D046; [session](sessions/2026-11-30-claude-s15-far-land.md)):** one more USGS download (20 m cells over 21.5 × 21.5 km, 4.3 MB, no coordinates kept; the sea is 16 % of it) and `scripts/site_far.py`: rings out to 9.5 km starting on the ground's own edge (no crack), the two surveys' difference removed at the joint, a skirt to 200 km that sinks the low shore under the sea, and a sea plane; 57,002 vertices, 32 offline tests, checked in Blender ([views](../evidence/v3/s15-far/blender-far-check.jpg)) and placed in Unreal by the same line (the ground and works reused, house check 19/19; [sheet](../evidence/unreal/2026-11-30-s15-far/s15-far-site-sheet.jpg)): hills at both ends of the street and behind the house, land all round from above. Approved by the owner ("Approve"). The dry ground's texture, ambientCG Ground 109 (CC0, the owner's download), is set on `MI_Site_DryGround` and in Unreal (house check 19/19; its repeat toned down from above); approved by the owner. The lawns' texture, ambientCG Grass 007 (the owner's download), is set on `MI_Site_Lawn` and in Unreal (house check 19/19); its first colour turned the photo's brown stems purple, so the target now keeps the photo's hue and a new check limits a tint's channel spread to 1.6. Approved by the owner. The street's texture, ambientCG Asphalt 020 L (the owner's download), is set on `MI_Site_Asphalt` and in Unreal (house check 19/19; the stand-in's shade kept; a faint repeat only from straight above; [sheet](../evidence/unreal/2026-11-30-s15-asphalt-texture/s15-asphalt-site-sheet.jpg)); approved by the owner. The paving's texture, ambientCG Concrete 048 (a broom finish, the owner's download), is set on its own `MI_Site_Concrete` (the house's `MI_Concrete_Exposed` unchanged) and in Unreal (house check 19/19; a touch warmer than before, a faint 1 m grid up close on the driveway; [sheet](../evidence/unreal/2026-12-01-s15-concrete-texture/s15-concrete-site-sheet.jpg)); approved by the owner. All four site textures are approved; backup `ModelVIII-20261201T155111Z.zip` (576 MB, 1,652 files, verified from this branch's record; the prune moved `ModelVIII-20261118T144306Z.zip` to the Trash); Unreal closed, claim released. Step 3's list is approved (D047, [session](sessions/2026-12-01-claude-s15-step3.md)); part 1, the neighbours, is built and checked in Blender: copies of this house on the 29 other lots (one model and its mirror image, placed 29 times, four paints) and the 53 existing houses nearby (50 behind the lot, 3 past the street's west end) as blocks on their OpenStreetMap footprints ([views](../evidence/v3/s15-step3/blender-neighbours-check.jpg)), and in Unreal (33 pieces placed, house check 19/19, 16/16 pictures, the editor 11 GB; [sheet](../evidence/unreal/2026-12-01-s15-neighbours/s15-neighbours-site-sheet.jpg)); approved by the owner ("Approve"). Part 2, the street details, is built and checked in Blender: six concrete poles in the far side's planting strip with their wires (spans of 32–33 m), a cobra-head LED light on every second pole (lighting.json `site_fixtures`, on only in `twilight`) and a yellow hydrant in this side's strip ([views](../evidence/v3/s15-step3/blender-street-check.jpg)), and in Unreal (house check 19/19, lighting 732/732, 16/16 day and 8/8 twilight pictures, the editor 11 GB; [day](../evidence/unreal/2026-12-01-s15-street/s15-street-day-sheet.jpg), [twilight](../evidence/unreal/2026-12-01-s15-street/s15-street-twilight-sheet.jpg)): at twilight the heads glow and light a soft pool on the road; approved by the owner as built ("Approve"). Part 3, the plants: five Poly Haven downloads, each approved (287 MB, checked, [record](../evidence/lookdev/2026-12-01-s15-plants-downloads.json)); 261 plants placed by `scripts/site_plants.py` (unreal/site/plants.json, sub-level `L_House_Plants`, leaves drawn opaque, no collision) and checked in Blender ([views](../evidence/v3/s15-step3/blender-plants-check.jpg)), and in Unreal (house check 19/19, 16/16 pictures after Nanite's Preserve Area kept the trees' leaves at a distance, [sheet](../evidence/unreal/2026-12-01-s15-plants/s15-plants-day-sheet.jpg); the editor 16 GB, above the list's 15 GB); at the owner's choice the far plants are halved (165 plants; in Unreal, house check 19/19, [sheet](../evidence/unreal/2026-12-01-s15-plants/s15-plants-thinned-sheet.jpg)); approved by the owner ("Approve"): step 3 is done.
- **Step 4, the stills (2026-12-01, D048; [session](sessions/2026-12-01-claude-s15-step4.md)):** after a restart the editor holds 9.0 GB with everything loaded (9–12 GB through the step; D047's limit 15 GB). The 24 final stills, the eight S15 views in `day`, `golden-hour` and `twilight` (the scale cube hidden, not saved; [day](../evidence/unreal/2026-12-01-s15-stills/s15-stills-day.jpg), [golden hour](../evidence/unreal/2026-12-01-s15-stills/s15-stills-golden-hour.jpg), [twilight](../evidence/unreal/2026-12-01-s15-stills/s15-stills-twilight.jpg)); the checklist passed with notes; speed with the site 26.6–35.5 fps by day (as before or faster), 13.4–23.6 at twilight (outside 13–18 % slower). The owner approved the site ("Approve the site", D048). Milestone backup `ModelVIII-20261202T161250Z.zip` (740 MB, 1,741 files, verified); claim released; Unreal closed in the `day` look. Found after the approval: the street lights do light the road (the earlier figure was wrong; asked again on 2026-12-03, the owner kept them as built), the wires read dashed (LOOK-004) and the foliage dark (LOOK-005).
- **The look fixes (2026-12-02 to 03, D049; [session](sessions/2026-12-02-claude-s15-look-fixes.md)):** LOOK-004, the wires as their own model (`site_wires`, no Nanite, no shadow) widened with distance to about a pixel; LOOK-005, the plants' leaves cut out by their transparency maps with light passing through (`M_Plant_Foliage`, five `MI_Plant_*`). Built, tested offline and tried in a throwaway Unreal project. In the house's project on 2026-12-03 (house check 19/19): the wires read as continuous lines from the street and the air, the trees and shrubs lighter green with light through the leaves; the periwinkle shows Poly Haven's own yellowed leaves (kept). Speed unchanged (26.6–35.6 fps by day, 13.4–23.9 at twilight), memory 9.0 GB after a restart. The owner approved ("Approve the fixes", D049); the 24 final stills retaken ([day](../evidence/unreal/2026-12-03-s15-look-fixes/s15-stills-day.jpg), [golden hour](../evidence/unreal/2026-12-03-s15-look-fixes/s15-stills-golden-hour.jpg), [twilight](../evidence/unreal/2026-12-03-s15-look-fixes/s15-stills-twilight.jpg)); milestone backup `ModelVIII-20261203T222742Z.zip` (749 MB, verified); claim released.

## Furnishing and virtual staging (S16, from 2026-12-03, in progress)

- **Step 1, the survey (read-only, 2026-12-03; [session](sessions/2026-12-03-claude-s16-survey.md)):** the street lights kept as built (a note under D048) and the merged-PR notes corrected first. S16 owns the upper floor's furniture (the master bedroom, bedrooms 1–3; the ground floor's S11 staging is approved and proposed kept), the appliances D017 asks for (F-08; PR-09, the microwave and oven, is the room audit's one `missing` row) and the stills and staging approval. Poly Haven's catalogue (read, nothing downloaded) has no modern bed or appliance: beds, nightstands, dressers, a desk, lamps, towels and the appliances would be built by script, with a few Poly Haven accents asked for one by one. The steps, approved by the owner ("Approve the list", D050): the staging brief with scaled room plans; the appliances in Blender and group 09's reimport; the furniture; placement in Unreal; the stills and the gate. Nothing in Blender or Unreal changed.
- **Step 2, the staging brief (2026-12-03; [session](sessions/2026-12-03-claude-s16-step2.md), [plans](../evidence/v3/s16-step2/)):** a session script read the export records' bounds, DOOR-001's door swings and group 14's outlets, placed the pieces and checked them: at least 0.6 m beside and at the foot of each bed, 0.9 m main paths, every door swing and sliding door free (0 failures, `clearance-checks.json`). Master: king bed under the A/C head, dresser with a 55 in TV facing it, the reused armchair by window A, a jute rug. Bedroom 1: queen bed centred under the rear window pair (sill 1.06 m, headboard 1.00 m). Bedrooms 2 and 3: queen beds under their A/C heads; bedroom 2's desk in the corner by window D; bedroom 3's dresser on the rear wall. Baths: mats and towels; the half bath's hand towel on the left wall. Laundry: a basket. Appliances: 36 in French-door refrigerator, 30 in wall oven and microwave in the tall cabinet, 30 in glass cooktop, 27 in front-load washer and dryer. Defaults the owner can change: no kitchen hood (E-1's box E1-023 only), the outlet rule (one free receptacle in every room; beds and dressers stand in front of the rest), a TV only in the master. Approved by the owner on 2026-12-04, with wall art added (D051).
- **The wall art (D051, 2026-12-04; [session](sessions/2026-12-04-claude-s16-art.md), [plans and wall views](../evidence/v3/s16-art/)):** nine public-domain paintings chosen from Wikimedia Commons (metadata only, nothing downloaded): Oller's *Hacienda Esmeralda at Santa Isabel* in the living room, Campeche's *Dama a caballo* in the dining room, Oller's *La escuela del Maestro Cordero* in the family room and *L'Étudiant* in the upstairs hall facing the stairs; *Hacienda Aurora* above the master bed and *Monte de los Cabros* on its front wall; Campeche's *Las hijas del gobernador* on bedroom 1's entry wall; *Hacienda La Fortuna* and *La ceiba de Ponce* above the beds of bedrooms 2 and 3. Pale-oak frames downstairs and in the master, thin black metal in bedrooms 1–3 and the hall, white mats. A session script sized and placed the frames and checked them (`art-checks.json`, 0 failures): centre 1.50 m on free walls, 0.20 m over the headboards, at least 0.15 m below the A/C heads, 0.10 m from windows and doors, clear of every switch and outlet, nothing taller in front. Awaiting the owner's approval and the download (10.9 MB, asked first).
- **The wall art's download (D052, 2026-12-05; [session](sessions/2026-12-05-claude-s16-art-download.md), [record](../evidence/v3/s16-art/art-downloads.json)):** the owner approved the nine paintings, their places and the download ("Approve and download"). Nine JPEGs, 10.9 MB, from `upload.wikimedia.org` into `~/Tools/quarantine/2026-12-04-s16-wall-art/`: every size and SHA-1 matches Commons, Pillow verifies all nine under `python3 -I`, and the project's scan is clean. Wikimedia Commons is registered as a per-file source (TOOLING_SECURITY.md), and the nine have ASSET_SOURCES.md rows. *L'Étudiant* is cropped to remove slivers of its frame. **Found:** *Hacienda Esmeralda* (1) and *Monte de los Cabros* (6) are oil paintings on round ceramic plates, with the glaze's shine and the rim's dark ring in the photos. They are drawn in a round mat window ([framed preview](../evidence/v3/s16-art/s16-art-framed.png), [plates](../evidence/v3/s16-art/s16-art-plates.png)). The owner kept them round ("Keep them round", D053): both stay, in round windows in the white mat.
- **Step 3, the appliances in Blender (2026-12-05; [session](sessions/2026-12-05-claude-s16-step3.md), [views](../evidence/v3/s16-step3/s16-appliances.png)):** `scripts/appliance_detail.py` (new, 21 tests in CI) and `build_v3.py`'s `fix_appliances` build a 36" French-door refrigerator (0.91 m, centred in the drawn space, stainless with a black toe grille), a 30" wall oven (0.44–1.16 m) and microwave (1.16–1.62 m) in the tall cabinet, whose panel `room_detail.py` now leaves open, a black-glass cooktop with four zone rings on the island, and a 27" front-load washer and dryer, all labelled `staging` (D017). **The brief's oven and microwave heights are corrected** to A-5 elevation 2's (its microwave would have run 0.30 m into the upper doors; a note under D051). K-11 and K-12 now measure the cabinet over the refrigerator space. No new material: the stainless is `Cabinet hardware`, the black glass `Appliance dark metal`. Room audits 287 ok, 1 wrong (ST-02) of 288 on v3 and v3.1 (PR-09 missing → ok, no ok lost); master audit 25/25; export 14 groups passed, **groups to reimport: `['09']`** (18 added, 11 changed, none removed or renamed). Next: the no-change test and group 09's reimport in Unreal, with five `s16` picture spots.
- **Step 5, the furniture and the wall art in Unreal (2026-12-06; [session](sessions/2026-12-06-claude-s16-step5.md), [bedrooms](../evidence/unreal/2026-12-06-s16-step5/s16-step5-bedrooms.jpg), [paintings](../evidence/unreal/2026-12-06-s16-step5/s16-step5-paintings.jpg), [baths and laundry](../evidence/unreal/2026-12-06-s16-step5/s16-step5-baths.jpg)):** one line the owner ran, `scripts/unreal/s16_step5.py --no-pictures`: the look-dev build imported the nine paintings' textures (57 textures, 64 instances, node counts as step 3's), the look-dev check passed (735/736, floor fallback 5/5), `staging_place.py` placed all 78 pieces in `L_House_Staging` (28 new models, largest size drift 0.05 cm), and the house check passed 19/19 over 1,036 mesh actors. 22 spots (`views.json` `s16-step5`), Lit and World Normal, 44/44 pictures. Every painting and its mat draws (no Nanite fault); the plates' dark ring is in the museum photos. The laundry picture was retaken 30 cm higher to show the towels in the basket. **The owner approved ("Approve", D056).** Backup `ModelVIII-20261206T162252Z.zip` (759 MB, 1,898 files, verified from this branch's record; nothing to prune); claim released.

## Next milestone

S00–S11 are done. After step 6 the owner wanted the house improved before more video (D031). The empty family room next to the kitchen is furnished (STAGE-001, D032): a lounge facing the TV outlet and a bar shelf, five CC0 models and a built TV, staged in Unreal and approved by the owner on 2026-11-11 (house check 19/19; [pictures](../evidence/unreal/2026-11-11-s11-family-room/), [session](sessions/2026-11-11-claude-s11-family-room.md)). Re-rendering the step 6 wide still, whose camera stands in that room, is the owner's choice. At the start of step 7 the owner found the half bath's door 7 in the wrong wall (F-31, D033): fixed in both masters (room audits 186 ok of 188, master audit 25/25) and in Unreal (groups 01 and 06 reimported, house check 19/19), and approved by the owner ([session](sessions/2026-11-11-claude-s11-powder-door.md)). Step 7 is done: the checklist on 20 fresh pictures and the approved clip passed with notes, and the owner approved the look on 2026-11-11 (LOOK-001, D034; [session](sessions/2026-11-11-claude-s11-step7.md)). Ten instances and the light are `approved`; eight stay `proposed`. The door check found F-32…F-39 (DOOR-001); the owner chose to fix them first (D035): they are fixed in both masters and in Unreal. Measuring every door against its drawn swing then found F-40 and F-41, which the owner chose to fix too (D036): fixed in both masters and in Unreal, and the owner approved the doors on 2026-11-12. DOOR-001 is done ([session](sessions/2026-11-12-claude-door-001.md)). PR #20, holding S11 and its follow-ups, is merged into `main` (2026-11-12). S12, the interior rollout, which the owner chose, is done (2026-11-16, below): the survey, one Blender rebuild and reimport, and the rooms' looks and lights, each approved by the owner. S13, the exterior envelope, is done and approved (2026-11-18, D040–D042); PR #23 is merged (2026-11-19). S14, lighting design, is done and approved (2026-11-26, D043, D044, above); PR #24 is merged (2026-11-26). S15, the site, is done and approved (2026-12-02, D045–D048; its look fixes 2026-12-03, D049, above); PR #25 was merged on 2026-12-03 (`cb68ba5`, after D049). S16, furnishing and virtual staging, has started (2026-12-03): steps 1–5 are done and approved (D050–D056; the furniture and the wall art in Unreal since 2026-12-06); next, step 6, the stills and the staging approval. Re-rendering the wide still stays the owner's choice. Listing-style golden-hour and twilight looks are noted (LOOK-002). Rooms are dressed only through [LOOKDEV.md](LOOKDEV.md) and `materials.json`, never by editing imported geometry. Resolve drawing conflicts before claiming a fully coordinated model. [Handoff](HANDOFF.md) · [backlog](BACKLOG.md).

## Repository publication

Published to the private FLIYP-KIC/modelo-viii-house repository on 2026-10-30; initial local and remote main hashes matched. GitHub Actions is configured and was triggered. Read the run for the current commit to establish its latest result. GitHub reports branch protection requires Pro for this private repository, so CI and PR rules currently rely on the working agreement rather than an enforced merge gate. [Verified settings and commands](REPOSITORY_SETTINGS.md).

On 2026-11-02 the owner asked for PR #10–#13 (S07a, S07b, S02, S03) to be merged. They were merged in order with merge commits, branches kept; main then equalled the S03 head, and CI on main passed.

On 2026-11-01 the owner asked for the completed stack to be merged. PR #1–#9 (PIPE-001 through S06b) were merged to main in order, each with a merge commit after its CI passed. Branches are kept. main then equalled the S06b head, and CI on main passed.

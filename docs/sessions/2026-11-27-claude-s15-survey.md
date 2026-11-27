# Session: S15 step 1, the site survey

## Identity

- Date/time/timezone: 2026-11-26 15:00 – 2026-11-27 13:00 AST (UTC−4), with a pause for the owner's answers.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Python 3 with numpy, Pillow and pyproj (pyproj from the
  Peñuelas project's existing virtual environment, used read-only from the session scratchpad; nothing installed).
  Blender and Unreal were not opened.
- Human request and authorized scope: the owner asked to "start S15 … do a full readthrough and plan for 15", then gave
  the house's map pin and a satellite screenshot and asked: how to make the house look like it sits in a neighbourhood;
  a standard driveway; standard plants that look like Puerto Rico's and are free to download; and whether public ground
  elevation and lidar data can be used ("Can you use public ground elevation data and public lidar data to figure this
  out?"). Taken as the go-ahead to send the pin to the USGS elevation service and OpenStreetMap, which the previous
  message named. Step 1 is read-only, as S12–S14's were: survey the lot from public data, compare with the drawings,
  and propose the next steps. No model change until the owner approves.
- Branch and starting commit: `agent/claude-s15-site-2026-11-27` from `main` at `33fee77` (PR #24's merge), in the
  worktree `.claude/worktrees/s12-interior-looks-19759c`; draft PR #25, Auto-fix on.
- Files/claims owned: none. No binary was edited, so no claim was taken.

## Where the project stood

- `main` = `33fee77`: the owner merged PR #24 (S14) on 2026-11-26. HANDOFF and STATUS still said PR #24 waited for
  the merge; this change corrects them.
- Unreal reads this worktree's FBX files (since S13 step 2); keep the worktree. Unreal is closed and unchanged since
  `ModelVIII-20261126T183044Z.zip`.
- The site today: black ground to the horizon; the meter, valve and cleanout boxes (P-1) stand alone 4.7 m in front of
  the carport; the sun is right for the neighbourhood, but the house's facing is assumed (D029: front to the south).

## Changes

No geometry, no Unreal content and no lighting data changed. Records only:

- **Evidence** in [evidence/v3/s15-survey/](../../evidence/v3/s15-survey/): `site-survey.json` (sources, checksums,
  measurements, the sun on the lot), `ground-2018-vs-2025.jpg`, `ground-500m-2025.jpg` and `proposed-layout.jpg`.
- RFI-005 in ACCURACY_FINDINGS.md and SITE-001 in BACKLOG.md now say what the survey found.
- STATUS, HANDOFF (also: PR #24 merged), CHANGELOG, the build-plan tracker (S15 in progress), `project.json`'s next
  milestone, and this record.
- The pin's exact coordinates are **not** in the repository (see Open questions). The survey pictures show the ground
  around the lot without coordinates.

## Method

- **Ground:** the USGS 3DEP image service's catalogue lists two 1 m lidar surveys under the pin: `PR_PRVI_A_2018`
  (May–June 2018) and `PR_PuertoRicoUSVI_D24` (December 2023 – March 2025, the one the Peñuelas project uses). A
  500 × 500 m window around the pin from each, 1 m cells in EPSG:32161, locked to one raster each (as Peñuelas's
  `fetch_site_terrain.py` does), downloaded into the session scratchpad. Hillshades, sections and the 2018-to-2025
  difference were computed from them. Checksums are in `site-survey.json`; both downloads were repeated and matched.
- **Streets and houses:** OpenStreetMap through the Overpass API, every street, building, land-use and water way
  within 350 m. The existing Hacienda Isabel houses are mapped (59 buildings); the new subdivision is not yet.
- **The owner's screenshot** was read for the layout only (a dirt road along the graded strip, the existing rear walls,
  construction north-east).
- **The grid's angle:** three independent reads agree within 2.3°: the OpenStreetMap street (7.0°), the
  OpenStreetMap building edges (9.3°) and the existing lot walls in the lidar (about 7.5°). Taken as 8° ± 1.5°.
- **The sun:** `scripts/lighting_math.py` at the lot, with the house turned to face the new street.
- **Plants:** the Poly Haven catalogue (`api.polyhaven.com`, CC0, already approved in TOOLING_SECURITY.md) read for
  plants, with preview thumbnails; web searches for a free palm (none CC0 and realistic found).

## Evidence

- [site-survey.json](../../evidence/v3/s15-survey/site-survey.json): sources and checksums, the section through the
  lot, the grid angle, the 2018-to-2025 change, the sun on the front by month.
- [ground-2018-vs-2025.jpg](../../evidence/v3/s15-survey/ground-2018-vs-2025.jpg): 160 × 160 m around the pin; the
  hillside of 2018 is the graded new street by 2025.
- [ground-500m-2025.jpg](../../evidence/v3/s15-survey/ground-500m-2025.jpg): the whole neighbourhood, the new
  subdivision's graded blocks and PR-153.
- [proposed-layout.jpg](../../evidence/v3/s15-survey/proposed-layout.jpg): the proposed lot, street and neighbours
  over the 2025 ground (a sketch to confirm, not a design).

## What the survey found

| Question | Answer from public data | How sure |
| --- | --- | --- |
| Where is the lot? | On the flat pad of a new subdivision just north of Urbanización Hacienda Isabel (barrio Jauca 2), about 240 m west of PR-153, 300 m from D029's rounded point | Owner's pin; the pad shows in the lidar and the screenshot |
| Which street does it face? | The new street graded between 2018 and 2025, which runs along the pad's north side; the lot's back is toward the existing houses' rear walls, about 15 m south of the pin | The pin is south of the street in both the screenshot and the lidar. **The owner should confirm** |
| Which way does the house face? | Front about **8° (north)**, rear toward 188°. D029 assumed the opposite (front to 186°, south): the lot is across the street from the case D029 described | Grid angle ± 1.5°; facing depends on the answer above |
| Corner lot? | **No.** The graded strip runs unbroken about 90 m either way: an interior lot, with neighbours on both sides (RFI-005's site question) | Lidar |
| How flat? | The pad is within 0.2 m over 16 m at the pin (77.6–77.8 m); along the street it rises about 1.3 % (0.15 m across a lot). Behind it the ground falls about 1.8 m to the existing back yards | Lidar 2023–25; final grades may differ: building is still going on |
| How big is the lot? | Not known. The existing lots behind are about 16.7 × 42 m. If the front line is at the meter (4.7 m in front of the carport, P-1) and the rear at the existing walls, the lot is about 27 m deep; the width is a placeholder (11 m: the 7.67 m house plus about 1.7 m each side) | To confirm with the owner |
| The existing houses | Two storeys, footprints in OpenStreetMap; their heights are not in the bare-earth lidar | Heights would need the lidar point cloud (a separate download, not taken) |

## The sun on the lot, if the front faces north

On the looks' date (15 February) the front has **no direct sun at any hour**: the sun stays south of the house all
day. The rear gets sun all day, the left side (porch, living room) in the morning and the right side (carport) in
the afternoon. The front gets morning and late-afternoon sun from about mid-April to August, and sun most of the day in
May–July. So the approved looks keep their times and exposures, but the house turns round under them: every exterior
picture changes, and the front reads in open shade in February. A summer look for front stills can be added in step 4
if the owner wants sun on the front.

## Making it look like a neighbourhood (the owner's question)

1. **The real ground and street.** The lot sits on the real 2023–25 ground, graded flat to the house's ground level,
   with the new street, curb, sidewalk and the meter boxes where P-1 puts them.
2. **Houses on both sides and across the street.** The new street will be built out with the developer's models, so
   its lots get simplified copies of this house: mirrored on alternate lots, in three or four paint colours, light in
   memory. They are labelled `proposed`.
3. **The real neighbours behind.** The existing Hacienda Isabel houses as two-storey blocks on their real footprints,
   with their lot walls, seen over the rear wall.
4. **Puerto Rico street details.** Plastered block walls between lots, concrete power poles with overhead wires,
   street lights and a fire hydrant: simple script-built pieces, no downloads.
5. **Plants that read as the south coast.** Lawns of Bermuda grass, small dry-forest trees, a flowering tree, shrubs in
   the drawn planting areas and dry scrub on the empty hillside north of the street (step 3).
6. **The hills.** The lidar already holds the hills west and north of the subdivision, so the horizon is real near by.

## Plants available free (CC0, Poly Haven, already an approved source)

| Use | Poly Haven model | Why |
| --- | --- | --- |
| Lawns | `grass_bermuda_01` | Bermuda grass is the usual Puerto Rico lawn |
| Long grass on empty lots | `grass_medium_01`, `grass_medium_02` | Stands in for guinea grass |
| Flowering street or yard tree | `jacaranda_tree` | Its fine leaves and spreading crown are close to a flamboyán's (labelled as a stand-in) |
| Small dry-forest trees | `tree_small_02`, `island_tree_01`–`03` | Flat-topped and twisted, like the south coast's mesquite (bayahonda) and dry forest |
| Shrubs and scrub | `searsia_burchellii`, `searsia_lucida`, `shrub_01`–`04` | Dry scrub on the hillside; hedges |
| Flowers | `periwinkle_plant` | Periwinkle grows wild along Puerto Rico's south coast |
| Planters and porch | `pachira_aquatica_01`, `anthurium_botany_01`, `calathea_orbifolia_01`, `potted_plant_01`/`02` | Tropical shade plants |

**Not found free:** a realistic CC0 palm (coconut, royal or areca), croton, hibiscus or bougainvillea. Options for
step 3: (a) a free Fab/Megascans palm if one exists, checked in the owner's Fab library (Fab free items are allowed);
(b) a simple script-built palm; (c) no palms. Each download is asked for first, with its name, source and size.

## Proposed step 2 list (for the owner's approval; D045 when approved)

| # | What | Where | Notes |
| --- | --- | --- | --- |
| 1 | The site's basis: the owner's lot from public data (USGS lidar ground, OpenStreetMap streets and houses), labelled "from public maps, not surveyed". The new street's lots and neighbours stay `proposed` | DECISIONS (D045), BACKLOG SITE-001 | Replaces D012/D017's "illustrative" for the ground, the street and the existing houses |
| 2 | The facing: front to the new street, `plan_y_bearing_deg` 6 → 188 | `lighting.json` | Only after the owner confirms which street the carport faces. The four approved looks keep their times; their pictures are re-checked |
| 3 | The ground: 500 × 500 m from the 2023–25 lidar, finer near the house; the lot graded flat at the ground level 8" below the floor; a rear retaining wall where the ground drops to the existing yards | New `scripts/site_detail.py`, its own export group (the ground, driveway and walkway now sit in the unexported collection 10) | The house does not move: house check 19/19 as before. The heightmap is committed without coordinates |
| 4 | Standard paving: a broom-finished concrete driveway as wide as the carport opening (5.8 m) to the street, with a curb cut; a concrete walk to the porch steps; sidewalk and grass strip; 15 cm curb and gutter; an 8 m asphalt street | Same script | The P-1 boxes already sit 4.7 m in front of the carport, at the sidewalk |
| 5 | Block walls between lots and at the rear (about 1.8 m, plastered and painted); the front left open, as drawn | Same script | `proposed` (not drawn). The owner can ask for a low front wall and gate |
| 6 | Surface materials: CC0 textures from ambientCG for asphalt, broom concrete, grass and dry ground | `materials.json` | Each download asked first with its name, source and size |
| 7 | Pictures of the lot from the street, the rear and above, in `day` | Unreal | The owner approves before step 3 |

Step 3 then adds the neighbours, the street details and the plants (above); step 4 takes the stills, the checklist, the
speed and memory with the site loaded (the editor already uses about 14 of the Mac's 16 GB), and the backup.

## Validation

- `python3 scripts/check_project.py`: PASS after the records (the four evidence files registered with
  `scripts/update_manifest.py`); the PR-mode check runs on the commit before pushing.
- No model, export or Unreal content changed; the house's audits are unchanged.
- Both lidar windows were downloaded twice with identical results; the grid angle was read three ways.

## Open questions

- **Which street does the carport face?** The survey says the new street to the north. If the lot is across that
  street, the front faces south and D029's assumption stands.
- The lot's size, or its survey plan (plano de mensura) or the developer's lot plan, if the owner has one.
- RFI-005: on this interior lot, does the developer build the side windows that A-3 draws only as corner options?
- Privacy: the default is that the pin's coordinates stay out of the repository and the ground is committed as a
  heightmap without them. The owner can choose otherwise.
- Palms: which option, if any (above).

## Next action

The owner confirms the facing and answers the step 2 list. Then step 2: D045, the facing in `lighting.json`, the
site script and its export group, the first site pictures.

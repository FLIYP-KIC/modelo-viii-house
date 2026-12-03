# Session: S15, the far land and sea (D046)

## Identity

- Date/time/timezone: 2026-11-30, about 11:30–13:00 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), with approval prompts on (Unreal is open: see the
  [step 2 record](2026-11-27-claude-s15-step2.md), "Unreal"). Blender 5.2.3 LTS in the background (the site build and
  a scratch check of the three models, never saved). Python 3 with Pillow for the one download.
- Human request and authorized scope: the owner answered "How should I close the ground's edge?" with "Approve, real
  land": step 2's ground, paving and walls approved as pictured, and the edge closed with real land from the same USGS
  service, one download of at most 5 MB, at 20 m cells, about 10 km out (D046).
- Branch and starting commit: `agent/claude-s15-site-2026-11-27` at `c6e9b76`, worktree
  `.claude/worktrees/s12-interior-looks-19759c`, draft PR #25 (Auto-fix on).
- Files/claims owned: the S15 claim on the Unreal content (WORK_IN_PROGRESS.md), held through the textures and
  released on 2026-12-01 after the backup (below); no Blender master edited.

## Changes

- **D046** (DECISIONS.md): the owner's approval of step 2 and the far land.
- **The far heights:** `assets/site/terrain-far.png` and `.json`, from `scripts/fetch_site_far.py` (new): 1077 × 1077
  cells of 20 m around the pin, land −0.05 to 737 m, the sea 16 % of the square, the highest shore 1.4 m, no inland gap;
  no coordinates.
- **The far model:** `scripts/site_far.py` (new) builds `site_far`: 153 rings out to 9.5 km from the ground's own outer
  row, a skirt to 200 km and a sea plane at sea level (57,002 vertices, 111,871 faces, `exports/site/s15/site_far.glb`,
  2.5 MB). `site_detail.py` gives its ground grid's lines (`ground_lines`, the ground unchanged) and adds the model when
  site.json has `far`; `site_build.py` maps its UVs at 1 unit = 1 km and records the far heights' checksum. The ground
  and the works rebuilt byte for byte identical, so Unreal keeps them.
- **Data:** `unreal/site/site.json` `far` (every number with its reason), the model, the piece (out of distance-field
  lighting) and two material slots; `unreal/lookdev/materials.json` `MI_Site_FarGround`, `MI_Site_Sea` (`proposed`).
- **Unreal:** `scripts/unreal/staging_place.py` sets a piece's own `component` settings (four allowed, each read back)
  and adds a millionth of the bound to the 1 cm bounds tolerance (float32 at 200 km); the S11 staging is unchanged.
- **Tests:** `scripts/test_site.py` 32 tests (9 new: the far record, the shared edge, no crack between rings, every
  face looking up with no edge twice the same way, nothing inside the ground, the surveys' agreement, the far heights
  covering the turned far square, the sea at sea level and to the south, both skirt rings where and as high as
  described).
- **Registers:** ASSET_SOURCES (the far heights; the site models), TOOLING_SECURITY (the second USGS request).
- **Textures (later the same day and on 2026-12-01):** ambientCG Ground 109 on `MI_Site_DryGround`, Grass 007 on
  `MI_Site_Lawn`, Asphalt 020 L on `MI_Site_Asphalt` and Concrete 048 on the new `MI_Site_Concrete` (site.json's
  "Site concrete" slot, until then on the house's `MI_Concrete_Exposed`; the site models rebuilt byte for byte
  identical, only the build record's site.json checksum changed) (sections below); `scripts/test_lookdev_data.py`
  limits a target colour's tint spread (`MAX_TINT_SPREAD` 1.6).

## Method

- **The download.** Locking the 1 m lidar raster (as `fetch_site_terrain.py` does) at 20 m cells returned an empty,
  1,973-byte image twice: the service does not draw that raster at this cell size. Unlocked, the service's best source
  answered 5.3 MB uncompressed: the script stopped reading at 5 MB and wrote nothing. Asked again with LZ77 compression:
  4,344,529 bytes, kept. A shaded relief of the stored heights showed the Cordillera's foothills to the north, the
  coastal plain, and the coast about 8 km south.
- **The joint.** Along the ground's outer row the far heights are 0.15 m above the 1 m heights (median), between −7.8 and
  +4.9 m locally (newer grading, banks the 20 m cells smooth over). The median is removed everywhere; the local
  difference, taken at the same place along the edge, fades out over 200 m, so the far land meets the ground exactly.
- **Blender check** (a scratch script imports the three models into an empty scene; Workbench, four views; the final
  sheet is [evidence](../../evidence/v3/s15-far/blender-far-check.jpg)). The first build carried
  the shore's low land flat across the sea to the horizon (thin strips on the sea's horizon). Sloping it to the sea
  floor over the 190 km skirt still left strips; the fix sinks land under 30 m to the sea floor within 2 km past the
  9.5 km edge (of the edge's 404 points: 4 on the south side, 16 and 25 at the south ends of the west and east sides)
  and keeps higher land flat; after the review the skirt's heights are also averaged along the edge (2 points either
  side at 11.5 km, 8 at 200 km) and sunk smoothly (a smoothstep over 30 m above the sea). The final views: the sea
  clean to the horizon, the hills to the north, a real hill at the street's east end.

## Evidence

- `assets/site/terrain-far.json`: the answer's SHA-256 and size, what was found.
- `exports/site/s15/site-build-record.json`: the three models' SHA-256, bounds and counts, and the far heights' record
  checksum.
- `scripts/test_site.py`: 32 tests pass under Python 3.14 and 3.11; `test_lookdev_data.py`, `test_staging.py`,
  `test_lighting.py` pass.

## Review

A code-reviewer agent read the new and changed scripts and data (read-only; it ran the four test files and the
project check and probed the built mesh: all 111,871 faces look up, no degenerate or doubled edge, the zipper closes at
t = 1, ring 0 shares the ground's own vertices, the ground and works models unchanged, no coordinate in any changed
file, the S11 staging path unchanged). Verdict: approve. Its findings and what was done:

| Severity | Finding | Done |
| --- | --- | --- |
| Medium | Nothing ties `fetch_site_far.HALF_M` to the far square turned by the grid bearing: at 8° the corners have two cells to spare, past about 8.3° sampling would fail (loudly, but the data cannot be fetched offline) | A test samples the far square's corners and side midpoints; a bearing change now fails it before a build |
| Medium | The crack test counted undirected edges: a flipped triangle or skirt quad would pass; the skirt test looked only at the 200 km ring | New test: every face looks up and no edge runs twice the same way; the skirt test checks both rings' place, point count and every height |
| Medium | The skirt's per-point switch between flat and sea floor made radial fins: 126 of 400 neighbours more than 20 m apart, up to 119 m | The skirt's heights are averaged along the edge and sunk with a smoothstep: at 11.5 km at most 54 m between points 230 m apart (72 over 20 m), at 200 km at most 27 m between points 4 km apart |
| Medium/Low | Unreal: complex-as-simple collision and a distance field are built for the 400 km mesh; the component flag only keeps it out of distance-field lighting | Kept: collision lets the walker leave the lot; the property name is the one `lighting_place.py` already sets, and the placer reads it back. The import's time and memory are to be watched in the Unreal run |
| Low | The first ring's tolerance (12 m) was loose | 10 m (8.2 m measured) |
| Low | Smooth shading across the skirt's long faces | Left: cosmetic, 9.5 km away |
| Low | The sea is any edge-joined cell without a height | Guarded by the highest-shore check (1.4 m) |

## Unreal

2026-11-30, about 12:14 AST: the owner ran `s15_site_step2.py` once more (L_House open). All six steps passed
([evidence](../../evidence/unreal/2026-11-30-s15-far/)):

| Step | Result |
| --- | --- |
| 1. `lookdev_build.py` | 6 masters, 38 instances (`MI_Site_FarGround`, `MI_Site_Sea` new) |
| 2. `staging_place.py` | the ground and works reused (bounds within 0.005 cm), `site_far` imported (built in 0.9 s, its distance field 3.3 MB, bounds within 1.5 cm at 200 km, 20 cm allowed); 3 actors placed, 2 removed; `Site \| Far land and sea` out of distance-field lighting, read back |
| 3. `apply_mesh_rules.py` | `site_far` complex-as-simple collision, Nanite on; none breaking a rule |
| 4. `lighting_place.py --look day` | 672/672 |
| 5. `verify_house.py` | 19/19 |
| 6. `s11_views.py --spots s15` | passed, 16/16 pictures ([sheet](../../evidence/unreal/2026-11-30-s15-far/s15-far-site-sheet.jpg)) |

**Review of the pictures:** the ground's edge no longer shows. Both ends of the street end in real hills (a high
one at the west end), the hills stand behind the house from the existing yards, and both aerial views
show land all round, no void; no joint shows 220 m out. No warning in the log. The ground and far land, both the dry
ground's flat tan, read as sand: the ground texture (or a greener stand-in) and step 3's plants are what will make it
read as Puerto Rico's dry south coast.

## The dry ground's texture

The owner answered "May I download Ground 109 (about 32 MB) for the dry ground?" (asked with its name, source,
licence, file name, size and a preview picture, after comparing ambientCG's dry-ground sets: Ground 037 too green,
Ground 105 and 110 darker and rockier) with "Yes, download it".

- `Ground109_2K-JPG.zip` into the new `~/Tools/quarantine/2026-11-30-s15-ambientcg/`: 31,761,974 bytes, the API's
  stated size (ambientCG publishes no checksum), SHA-256 `1f32c5ff…`. Only the colour and DirectX normal maps were
  taken out (2048 × 2048 baseline JPEGs); the `.blend` and the rest stay unopened. `scan_quarantine.py`: nothing
  flagged. Colour map linear mean (0.213, 0.162, 0.093). Record:
  [evidence/lookdev/2026-11-30-s15-texture-downloads.json](../../evidence/lookdev/2026-11-30-s15-texture-downloads.json).
- `materials.json`: the set `Ground109` (2.8 m, ambientCG's stated size); `MI_Site_DryGround` uses it with a target
  colour (0.24, 0.20, 0.13), a little lighter and less saturated than the photo, toward the satellite picture's pale
  graded ground; normal 0.8; `MI_Site_FarGround`'s flat colour matches that target, so the joint 220 m out stays
  hidden. ASSET_SOURCES row added. `test_lookdev_data.py` passes.
- First Unreal run (16:38 AST, `s15_site_step2.py`): all six steps passed (look-dev 38 instances, 22 textures;
  placement reused all three models; house check 19/19; 16/16 pictures). Close up (over the rear wall) the ground
  reads as dry dirt with pebbles. Two faults: from above, the 2.8 m repeat shows as a grid, and the porch picture
  carried a see-through dark band and a ghosted panel at the porch that no earlier run had (taken 66 s after the
  look-dev build; probably the lighting and shadow caches still settling after the rebuild: to confirm on a retake).
  Fix for the grid: `MacroAmount` 0.3 (the master's most) over 20 m, `TextureContrast` 0.75.
- Retake (16:44 AST, the same line): all six steps passed, house check 19/19, 16/16 pictures
  ([sheet](../../evidence/unreal/2026-11-30-s15-ground-texture/s15-ground-site-sheet.jpg),
  [first run against the retake](../../evidence/unreal/2026-11-30-s15-ground-texture/first-run-vs-retake.jpg)). The
  porch's dark band and ghosted panel are gone: they were the caches settling after the first build, not the scene.
  From above, the repeat is broken into large patches and only faintly visible; step 3's plants cover most of it.
  Close up the ground reads as dry dirt with pebbles. The owner answered "Approve" (2026-11-30).

## The lawns' texture

The owner answered "May I download Grass 007 (about 36 MB) for the lawns?" (asked with its name, source, licence,
file name, size and a preview; Grass 004, 005 and 006 were plain greens that repeat visibly) with "Yes, download it".

- `Grass007_2K-JPG.zip` into the same quarantine folder: 36,116,983 bytes, the API's stated size, SHA-256 `36629fd5…`.
  Only the colour and DirectX normal maps taken out (2048 × 2048 baseline JPEGs); scan: nothing flagged. Colour map
  linear mean (0.12, 0.216, 0.023). Added to the same download record.
- ambientCG gives no size for this procedural set: 2.0 m across is judged from the photo (weed rosettes about 150 px
  of 2048 taken as 15–20 cm; round leaves about 18 px as 1.5–2 cm).
- `MI_Site_Lawn` uses it with the stand-in's dry-season green as its target colour, normal 0.6, contrast 0.85 and
  large-scale variation 0.25 over 6 m (against the repeat the dry ground showed). `test_lookdev_data.py` passes.
- First Unreal run (17:31 AST, `s15_site_step2.py`): all six steps passed (look-dev 38 instances, 24 textures;
  placement reused all three models; mesh rules 0 changes; lighting 672/672; house check 19/19; 16/16 pictures).
  The porch picture again carried the rebuild's marks; the pictures-only retake (18:09 AST,
  `s11_views.py --spots s15 --first-warmup 30`) was clean.
- The retake showed a fault close up: the lawn's small brown stems were purple. Cause: BaseTint = target / the
  photo's mean was (1.0, 0.74, 2.61); the stand-in's greyer green asked for 2.6 times the photo's blue, and a tint
  multiplies every pixel, so the stems (linear mean of the reddish pixels, 1.4 % of the photo: 0.259, 0.155, 0.071)
  became (0.26, 0.12, 0.19). Fix: target (0.12, 0.17, 0.025), the photo's own hue a little less green (tint 1.0,
  0.79, 1.09); checked first on the photo itself ([first against fixed](../../evidence/unreal/2026-11-30-s15-lawn-texture/tint-first-vs-fixed.jpg)).
  New check in `test_lookdev_data.py`: a tint's largest channel at most 1.6 times its smallest
  (`MAX_TINT_SPREAD`; the other textured instances measure 1.01–1.49; the first lawn tint 3.52 fails it, the fixed
  one 1.38 passes). Code review (code-reviewer agent): no problems; the limit is close above the pale oak's 1.49.
- Second run, split so the pictures come a few minutes after the rebuild: `s15_site_step2.py --no-pictures`
  (18:40 AST: look-dev 38 instances, `MI_Site_Lawn` BaseTint (1.0, 0.787, 1.087) read back in the report; placement
  3 placed, 0 imported; mesh rules 0 changes; lighting 672/672; house check 19/19), then
  `s11_views.py --spots s15 --first-warmup 30` (18:46 AST, 16/16 pictures,
  [sheet](../../evidence/unreal/2026-11-30-s15-lawn-texture/s15-lawn-site-sheet.jpg)). The stems are brown
  ([close up, before and after](../../evidence/unreal/2026-11-30-s15-lawn-texture/lawn-close-before-after.jpg)), the
  porch is clean, and up close the lawn reads as a mown yard lawn with weeds. From above the lawns are a brighter,
  yellower green than the stand-in's; an even darkening (all three channels together) would dull them without
  bringing the purple back. The owner answered "Approve" (2026-11-30), keeping this green.

## The street's texture

The owner answered "May I download Asphalt 020 L (about 38 MB) for the street?" (asked with its name, source,
licence, file name, size, its stated 4.6 m and a preview, after comparing eight of ambientCG's asphalts: Asphalt 032
and 033 brownish and coarse, 030 and 031 pale and worn, 023 S white-speckled and 1.25 m, 015 unsized, Road 006 with
lane lines) with "Yes, download it".

- `Asphalt020L_2K-JPG.zip` into the same quarantine folder: 37,948,677 bytes, the API's stated size, SHA-256
  `e2a6c342…`. Only the colour and DirectX normal maps taken out (2048 × 2048 baseline JPEGs); scan: nothing flagged.
  Colour map linear mean (0.155, 0.158, 0.145). Added to the same download record and to ASSET_SOURCES.
- A 3 × 3 repeat of the colour map shows only soft blotches; at full size the stone mix is about 1–2 cm.
- `MI_Site_Asphalt` uses it at its stated 4.6 m (about twice across the 8 m street) with the stand-in's grey as its
  target (0.1, 0.1, 0.1): tint (0.65, 0.63, 0.69), spread 1.09, within the new 1.6 limit; normal 0.7, roughness
  0.85, large-scale variation 0.1 over 12 m. `test_lookdev_data.py` passes.
- Unreal, split as for the lawns: `s15_site_step2.py --no-pictures` (2026-11-30, 18:55 AST: look-dev 38
  instances, 26 textures, the two asphalt maps imported with the SHA-256s checked above and `MI_Site_Asphalt` BaseTint
  (0.645, 0.633, 0.69) read back in the report, no other instance changed; placement 3 placed, 0 imported; mesh rules
  0 changes; lighting 672/672; house check 19/19), then `s11_views.py --spots s15 --first-warmup 30` (2026-12-01,
  11:07 AST, 16/16 pictures, [sheet](../../evidence/unreal/2026-11-30-s15-asphalt-texture/s15-asphalt-site-sheet.jpg)). The porch is clean. Up close
  the street reads as fine, even asphalt instead of a flat grey
  ([close up, before and after](../../evidence/unreal/2026-11-30-s15-asphalt-texture/asphalt-close-before-after.jpg)); its average shade in the
  pictures is within 3 of 255 of the stand-in's, so the texture adds detail without changing the tone. From straight
  above a faint, soft blotchy repeat of about 4.6 m shows; from the street and the wide view it does not. The owner answered "Approve" (2026-12-01), keeping it as pictured.

## The paving's texture

D045 asks for a broom-finished concrete driveway. None of ambientCG's materials is named a broom finish; of twelve
concretes compared by their previews and flat colour maps (Concrete 002, 004, 006, 013, 014, 016, 025, 030, 045, 047 A,
048 and Asphalt 014), only Concrete 048 has fine brush lines running one way; the others are smooth or formed wall
finishes, coarse ridges, exposed aggregate or dark blotchy slabs. The owner answered "May I download Concrete 048 (about
29 MB) for the driveways, walks and sidewalks?" (asked with its name, source, licence, file name, size, its judged
1 m size and a picture of the photo as downloaded, toned and repeated 3 × 3) with "Yes, download it" (2026-12-01).

- `Concrete048_2K-JPG.zip` into the same quarantine folder: 28,990,525 bytes, the API's stated size, SHA-256
  `c61a3e7f…`. Only the colour and DirectX normal maps taken out (2048 × 2048 baseline JPEGs); scan: 12 binaries, nothing
  flagged. Colour map linear mean (0.363, 0.314, 0.243), a beige concrete. Added to the same download record and to
  ASSET_SOURCES.
- ambientCG gives no size: about 1.0 m across is judged (brush lines about 15 px apart taken as about 7 mm, pinholes
  4–6 px as 2–3 mm).
- Its own instance, `MI_Site_Concrete`, on site.json's "Site concrete" slot (driveways, walks, sidewalks, aprons and
  curbs), so the house's approved `MI_Concrete_Exposed` (the front panel, splash blocks, meter box) stays as it is; the
  master's indicative driveway and walk are not imported (group 10), so nothing overlaps. Target (0.45, 0.43, 0.38), a
  touch warmer than the house's (0.45, 0.44, 0.42): toned to that exactly in a preview, the photo's light streaks
  turned bluish; tint (1.24, 1.37, 1.56), spread 1.26. Normal 0.8, roughness 0.8, contrast 0.8 against the photo's
  stains, large-scale variation 0.12 over 4 m against its 1 m repeat. `test_lookdev_data.py` and `test_site.py` pass.
- The brush lines run along V, which the site's planar UVs put along house Y: across the sidewalks (as real sidewalks
  are broomed) but along the driveways and the porch walk (real driveways are usually broomed across). To be judged in
  the pictures; turning them there would mean swapping those slabs' UVs in `site_detail.py`.
- Unreal, split as before: `s15_site_step2.py --no-pictures` (2026-12-01, 11:31 AST: look-dev 39 instances, 28
  textures, the two maps imported with the SHA-256s checked above, `MI_Site_Concrete` BaseTint (1.24, 1.369, 1.564)
  read back and no other instance changed, so `MI_Concrete_Exposed` is as approved; placement 3 placed, 0 imported,
  the works' "Site concrete" slot on `MI_Site_Concrete`; mesh rules 0 changes; lighting 672/672; house check 19/19),
  then `s11_views.py --spots s15 --first-warmup 30` (11:44 AST, 16/16 pictures,
  [sheet](../../evidence/unreal/2026-12-01-s15-concrete-texture/s15-concrete-site-sheet.jpg)). The porch is clean.
- Review ([close up, before and after](../../evidence/unreal/2026-12-01-s15-concrete-texture/concrete-close-before-after.jpg),
  [the driveway at full size](../../evidence/unreal/2026-12-01-s15-concrete-texture/driveway-full-size.jpg)): the paving reads as broom-finished
  concrete; the brush lines run toward the carport on the driveway and along the porch walk, as expected. Its shade in
  the pictures is within 3 of 255 of before in red and green and 7–8 lower in blue: a touch warmer, cream rather than
  grey up close. At full size the 1 m repeat shows as a faint regular grid on the driveway (the photo's own stains and
  patches recurring); at the normal views it does not stand out.
- The owner answered "Approve" (2026-12-01), keeping it as pictured (the warmth, the faint grid up close and the
  lines' direction as they are).

## Backup

2026-12-01: the owner quit Unreal ("Unreal is closed"; no editor process left). From the main checkout,
`python3 scripts/archive_unreal.py --note "S15 step 2: …"`: backup `ModelVIII-20261201T155111Z.zip` (576 MB, 1,652 files, verified from this branch's record; the prune moved `ModelVIII-20261118T144306Z.zip` to the Trash). `--status` in the main checkout: unchanged since
that archive. The new entry and the pruned mark copied into this branch's `unreal/archives.json`; the claim released.

## Validation

- `python3 scripts/check_project.py`: see the commit.

## Open questions

- The far land's colour: it starts as the dry ground's, so the joint does not show; textures (asked one by one) and
  step 3's plants will set it.
- The lot's real size and survey (SITE-001); RFI-005; a summer look (step 4).

## Owner's answer

2026-11-30: "Approve": the far land and sea are approved as pictured (D046).

## Next action

Done: the owner approved the far land and all four site textures: the dry ground (Ground 109), the lawns (Grass 007),
the street (Asphalt 020 L) and the paving (Concrete 048), each in Unreal with house check 19/19 and 16/16 pictures. The
owner quit Unreal (2026-12-01); backup `ModelVIII-20261201T155111Z.zip` (576 MB, 1,652 files, verified from this branch's record; the prune moved `ModelVIII-20261118T144306Z.zip` to the Trash); the main checkout's `archives.json` restored to its commit; the claim
released. Next: S15 step 3 (neighbours, street details, plants), its list for the owner's approval first.

# Lighting: sun, sky, fixtures and exposure

Written in plan session S11, step 5 (2026-11-09), for the living/kitchen reference area (LOOK-001). S14 extends it to
the whole house. Decisions behind it: D004 (Unreal owns presentation), D008 (Mac rendering), D017 (generic site),
D029 (the neighbourhood) and D045 (the owner's lot: the front faces about 8°, north, `plan_y_bearing_deg` 188; until S15 the front was assumed to face south). The owner approved this lit look for the reference area on 2026-11-09 (D030), and with the whole look on 2026-11-11
(LOOK-001, D034): the data's `status` is `approved`. The 18 lights of the S12 rooms were approved with their
looks on 2026-11-16 (D039). The site, the house's orientation and the fixture products stay
assumptions (D029, RFI-007).

## The pieces

| Piece | Where | Made by |
| --- | --- | --- |
| The data: site, sun, sky light, exposure, fixtures, looks | [unreal/lighting/lighting.json](../unreal/lighting/lighting.json) | edited by hand, checked by `scripts/test_lighting.py` in CI |
| The maths: sun position, light direction, colour temperature, luminance, exposure | `scripts/lighting_math.py` | standard-library Python, used by the test and by Unreal |
| Sun, sky light, exposure volume, fixture lights and their glowing faces | sub-level `/Game/House/Maps/L_House_Lighting`, outliner folder `Lighting`, labels `Lighting …` | `scripts/unreal/lighting_place.py` |
| Face material `M_Light_Diffuser` and its instances `MI_LightFace_<type>_<lumens>lm` | `/Game/House/Lighting` | the same; graph in `lookdev_graph.build_diffuser` |
| The template's sun, sky light and height fog | `L_House` (persistent level), switched off, not deleted | the same; `--remove` switches them back on |
| The bedside lamps' point lights (S19, LOOK-007) | `L_House_Lighting`, labels `Lighting lamp <staging piece>` | the same, one per staging piece whose model is a `lamps` type in lighting.json |
| The table lamps' glowing shades, `MI_LightFace_TableLampShade_<nits>nits` | the instance in `/Game/House/Lighting`; set on the `Staging cotton` slot of each table lamp's staging actor in `L_House_Staging` | the same: the glow in a look with the lights on, the staging's `MI_Staging_Cotton` otherwise and on `--remove` |

**The JSON file is the source of truth.** Change a value there, then run `lighting_place.py` again: it replaces every
actor it placed before and reads every value back. A value changed by hand in the editor is lost at the next run.

## Running it (L_House open, Output Log, Cmd box)

```text
py "<repo>/scripts/unreal/lighting_place.py"                       place the default look (lighting.json default_look)
py "<repo>/scripts/unreal/lighting_place.py" --look day-lights-on  place another look
py "<repo>/scripts/unreal/lighting_place.py" --check               compare the level with the data; changes nothing
py "<repo>/scripts/unreal/lighting_place.py" --remove              take it away; the template's lights come back
py "<repo>/scripts/unreal/s11_views.py" --modes lit --exposure-offsets 1 0 -1   six views, three brightnesses each
py "<repo>/scripts/unreal/verify_house.py" --allow "Staging" "Lighting"
```

The glowing faces are mesh actors, so `verify_house.py` needs `--allow "Lighting"` as well as `"Staging"`.
`test_lighting.py` checks that no house object's name starts with either prefix.

**After any `staging_place.py` run, run `lighting_place.py` again** (S19, LOOK-007): placing the staging puts the
staging's own instance back on the table lamps' shades, so `lighting_place.py --check` reports them until the
lighting is placed again. The lamps follow the look's `fixtures_on`; their bulbs sit where `lamps.types.<model>.
bulb_local_m` puts them in each piece's frame, turned with the piece (`lighting_math.lamp_plan`).

## Stills and clip (S11 step 6)

The shots, render presets and limits are in `unreal/cinematics/s11_renders.json`; `scripts/render_shots.py` holds the
maths and `scripts/test_render_s11.py` (CI) keeps every camera place, each frame of the clip included, at least 0.2 m
from the house's exported objects and the staged pieces, and the clip slower than 0.35 m/s and 12 degrees/s.

Movie Render Queue ships with UE 5.8.4 but is not in `ModelVIII.uproject`. Start Unreal with it for the session:

```bash
open -n -a "/Users/Shared/Epic Games/UE_5.8/Engine/Binaries/Mac/UnrealEditor.app" --args "<repo>/unreal/ModelVIII/ModelVIII.uproject" -EnablePlugins=MovieRenderPipeline
```

```text
py "<repo>/scripts/unreal/render_s11.py"                   place the three cameras and level sequences (Render ...)
py "<repo>/scripts/unreal/render_s11.py" --check           compare Unreal with the data; changes nothing
py "<repo>/scripts/unreal/render_s11.py" --render draft    one pass per frame, to check framing and timing
py "<repo>/scripts/unreal/render_s11.py" --render final    stills 64 passes, the clip 16 passes per frame
py "<repo>/scripts/unreal/render_s11.py" --render final --shots clip   only some shots
py "<repo>/scripts/unreal/render_s11.py" --remove          take the cameras and sequences away
py "<repo>/scripts/unreal/verify_house.py" --allow "Staging" "Lighting" "Render"
```

Frames go to `work/s11-renders/<UTC>-<preset>/<shot>/` as 8-bit PNG, and a report to `work/render-s11-render-*.json`.
Unreal cannot write video on a Mac (its MP4 writer is a stub there and ProRes/DNx are Windows-only), so the MP4 is made
from the frames with macOS AVFoundation, which also decodes every frame back and draws a contact sheet:

```bash
swift scripts/encode_clip.swift --frames <frames>/clip --name clip --fps 24 --out <folder>/clip.mp4 --bitrate 20000000 --sheet <folder>/clip-sheet.jpg --sheet-every 24 --sheet-columns 4
```

`--size 640x360 --bitrate 1500000` makes the small proxy kept in Git. The cine cameras carry an editor-only camera mesh,
so `verify_house.py` needs `--allow "Render"` too.

Learned in step 6 (2026-11-10/11):

- Placing saves only when every value reads back; after a failed place the editor still holds its unsaved changes, and
  the next run refuses. Open `L_House` again (the `load_level` line discards them without a dialog), then place again.
- The draft (one pass) took under a minute for the 290 frames; the final 15 minutes, 2.9 s per clip frame.
- `lookdev_fps.py` measures only in a separate Play window (Play → New Editor Window) with Unreal in front: in the small
  editor viewport, or with Unreal in the background (the editor then throttles itself to 3 fps), it still reports
  `passed`, so check the report's `viewport_px` and that no frame is exactly 125 ms.

## Units and conventions

| Quantity | Unit | Rule |
| --- | --- | --- |
| Sun | lux, **outside the atmosphere** | Unreal's sky atmosphere dims an "Atmosphere Sun Light" toward the ground (DirectionalLightComponent.cpp). 128,000 lux is the solar constant's daylight; about 90,000 lux arrives direct at 38° elevation on a clear day |
| Sky | the sky light's real-time capture of the template's sky atmosphere and clouds, intensity 1 | sky and sun stay in proportion by themselves. The lower half is the sky's own plain ground (`lower_hemisphere_is_black` false), a stand-in for ground bounce until S15 |
| Fixtures | lumens, on a rect light the size of the fixture's face | Unreal gives a rect light in lumens the intensity lumens / π (RectLightComponent.cpp). Colour temperature in kelvin; the tint keeps the lumens |
| Fixture faces | cd/m² (nits) | lumens / (π × face area), times the temperature's colour. At Unreal's default lens attenuation, 1 cd/m² is 1.0 at EV100 0. The face casts no shadow and is left out of Lumen, so its light is not counted twice |
| Exposure | EV100, set by hand | manual metering, physical camera exposure off; Unreal's bias is −EV100 (PostProcessEyeAdaptation.cpp). **Lower EV = brighter picture.** EV 11, the owner's choice, is like ISO 100, f/8, 1/30 s |
| Directions | compass bearings, clockwise from true north | `site.plan_y_bearing_deg` is the bearing of the house's +Y (front to rear). Unreal's Y is the house's Y negated |
| Time | local time with its offset, `-04:00` | Puerto Rico keeps AST (UTC−4) all year |

## The site (D029)

- **Place:** Urbanización Hacienda Isabel, Santa Isabel, 18.034° N, 66.368° W. The owner supplied the neighbourhood, not the lot.
- **Orientation (assumed):** the subdivision's streets run east–west, turned about 6° clockwise, and the houses face them.
- **Assumption used:** a house on the north side of its street. The front faces 186° (south), the rear 6°, the living and dining side windows 276° (west). For a house across the street, set `plan_y_bearing_deg` to 186.

## The fixtures in the reference area

The E-sheets give positions only; there is no fixture schedule (RFI-007). Each light sits under the centre of its
E-1 housing in the Blender model (group 12, a 30 × 30 × 6 cm box below the 8 ft ceiling).

| E-1 | Room | Where | Assumed fixture | Lumens | Colour | Source |
| --- | --- | --- | --- | --- | --- | --- |
| E1-032 | Living | by the front door | 12-inch LED flush mount | 1,100 | 3000 K | position per E-1; fixture assumed (RFI-007) |
| E1-028 | Living | over the sofa area | same | 1,100 | 3000 K | same |
| E1-029 | Living | toward the stair | same | 1,100 | 3000 K | same |
| E1-025 | Dining | over the dining table | same | 1,100 | 3000 K | same |
| E1-026 | Family room | family room | same | 1,100 | 3000 K | same |
| E1-027 | Kitchen | over the aisle | same | 1,600 | 3000 K | same; brighter for cooking |

No IES profiles are used: no product is chosen, and a download would need TOOLING_SECURITY.md and the owner's approval.
A flat face that lights its half-space evenly (Lambertian) is a fair model of a flush-mount diffuser.

## The fixtures in the S12 rooms

S12 step 3 (D039, the owner's list) added the E-1 lights of the rooms S12 dresses; the owner approved their look on
the S12 room stills on 2026-11-16 (step 4). The types are assumptions like the rest (RFI-007): 13 ceiling lights as
above, 800 lm in the small closets, and 5 wall sconces. A sconce (`wall_sconce_led`) is a 9 × 9 cm glowing face under
its E-1 housing, shining down (the shade is not known), 450 lm (about a 40 W bulb), with a 6 m reach to save frame time;
shadows stay on so its light does not pass through walls. S13 step 3 (D041, the owner's choice: match the inside) added the
five outdoor lights: E1-034 (porch), E1-035 and E1-036 (carport) and E1-024 (rear overhang) at 1,100 lm, and E1-037 (the
carport's front pier) as a 450 lm sconce. All 29 are placed (609/609 checks), off in `day`, on in `day-lights-on`; the owner approved the
outdoor five on 2026-11-18 (D042). Since S14 step 3 (D044) the ceiling lights reach 8 m instead of 15 m: 15 m reached past the
whole house, so with every light on each room paid for nearly every light's shadows. The light within 3 m of a fixture
changes by under 5 %, and every S14 view stayed within 3 % of its brightness.

| E-1 | Room | Where | Assumed fixture | Lumens | Colour |
| --- | --- | --- | --- | --- | --- |
| E1-030 | Stair (17) | stair, lower flight | LED wall sconce, shining down | 450 | 3000 K |
| E1-031 | Storage closet (8) | storage closet under the stair | 12-inch LED flush mount | 800 | 3000 K |
| E1-033 | Half bath (6) | half bath | LED wall sconce, shining down | 450 | 3000 K |
| E1-076 | Bedroom 1 (9) | bedroom 1 | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-077 | Bedroom 2 (10) | bedroom 2 | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-078 | Laundry (14) | laundry | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-079 | Walk-in closet (13), bedroom 2 | bedroom 2's walk-in closet | 12-inch LED flush mount | 800 | 3000 K |
| E1-080 | Hall (18) | upstairs hall, rear | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-081 | Bathroom (15) | shared bath, by the mirror | LED wall sconce, shining down | 450 | 3000 K |
| E1-082 | Bathroom (15) | shared bath | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-083 | Bedroom 3 (11) | bedroom 3 | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-084 | Stair (17) | stair, upper flight | LED wall sconce, shining down | 450 | 3000 K |
| E1-085 | Hall (18) | upstairs hall, at the stair | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-086 | Master walk-in closet | master walk-in closet | 12-inch LED flush mount | 800 | 3000 K |
| E1-087 | Master bathroom (16) | master bath | LED wall sconce, shining down | 450 | 3000 K |
| E1-088 | Master bathroom (16) | master bath, rear | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-089 | Master bedroom (12) | master bedroom | 12-inch LED flush mount | 1,100 | 3000 K |
| E1-090 | Master bathroom (16) | master bath, front | 12-inch LED flush mount | 1,100 | 3000 K |

## The outdoor fixtures, the sun and the sky (source rows, S14)

Plan S14 asks for a source for every light. The outdoor five were added in S13 step 3 (D041) and approved in D042.

| Light | Where | Assumed fixture | Output | Colour | Source |
| --- | --- | --- | --- | --- | --- |
| E1-034 | porch ceiling | 12-inch LED flush mount | 1,100 lm | 3000 K | position per E-1; fixture assumed (RFI-007) |
| E1-035 | carport ceiling, left | same | 1,100 lm | 3000 K | same |
| E1-036 | carport ceiling, right | same | 1,100 lm | 3000 K | same |
| E1-024 | under the upper floor's rear overhang | same | 1,100 lm | 3000 K | same |
| E1-037 | the carport's front pier | LED wall sconce, shining down | 450 lm | 3000 K | same |
| Sun | the site (D029), the look's date and time | directional light, atmosphere sun | 128,000 lux outside the atmosphere | from the sky atmosphere | NOAA solar position; orientation from the owner's lot on public maps (D045, SITE-001), not surveyed |
| Sky | the template's sky atmosphere and clouds | sky light, real-time capture | intensity 1 | from the sky | Unreal's sky atmosphere; no HDRI |
| S15-SL1…3 | the street: cobra heads on poles 2, 4 and 6 across the street (S15 step 3 part 2, D047) | LED cobra head, shining down; **on in `twilight` only** | 5,000 lm, 25 m reach | 4000 K | lighting.json `site_fixtures` (`on_in_looks`), placed under each head's lens, which `scripts/site_street.py --write-lights` writes from the site model; `proposed`, no utility drawing |

Stills before S15 step 2 say **orientation assumed** (front to the south). Since D045 (2026-11-27) the facing comes from the owner's lot on public maps: stills say **orientation from public maps, not surveyed**. On the looks' date (15 February) the front has no direct sun.

## Looks

A look is a time, an exposure and whether the fixtures are on (`looks` in the JSON). The sun carries the placed look's
name as a tag, so `--check` knows what to compare with.

| Look | Time | Sun | EV100 | Fixtures |
| --- | --- | --- | --- | --- |
| `day` (default) | 15 Feb 2026, 3:30 pm | 237° (south-west), 38° up | 11 (outside 14) | off |
| `day-lights-on` | the same | the same | 11 (outside 14) | on |
| `morning` (S14) | 15 Feb 2026, 9:00 am | 116° (east-south-east), 28° up | 11 (outside 14), the owner's pick | off |
| `golden-hour` (S14) | 15 Feb 2026, 5:30 pm | 252° (west-south-west), 12° up | 10 (outside 13.5), the owner's pick | on |
| `golden-hour-lights-off` (S14, a check) | the same | the same | 10 (outside 13.5) | off: for the light-leak pass only |
| `twilight` (S14) | 15 Feb 2026, 6:45 pm | 5° below the horizon (sunset 6:24 pm); its light on surfaces off | 5 (outside 6), the owner's pick | on |

**Inside and outside exposure (S14, D043).** A look has two exposures: `ev100` inside and `ev100_outside` outside.
The unbound volume carries the outside one; one bound box per row of `exposure.inside` (the ground floor in three
boxes, the upper floor in two, to the walls' outer faces) carries the inside one at a higher priority, and a camera
within 50 cm of a box blends between them. So an exterior picture no longer needs `--exposure-offsets -3`, and a walk
out of the front door re-exposes as a photographer would. The carport, the porch, the porch's low roof and the rear
overhang count as outside. `test_lighting.py` checks that every indoor E-1 light stands in a box and every outdoor one
in none. The owner picked the three new looks' exposures from brackets on 2026-11-26 (S14 step 3): `morning` as
estimated, `golden-hour` one stop darker outside, `twilight` one stop brighter both ways.

**White balance and tone curve (S14, D043).** Both stay at Unreal's defaults, set once for the whole project by not
overriding them: white balance 6500 K (daylight), so the 3000 K lamps look warm beside the windows, as in a photograph
taken in daylight; the filmic tone curve, with the local-exposure contrast at 0.8 (DefaultEngine.ini). No post-process
volume here overrides either.

**Listing-photo practice** (web research for the owner, 2026-11-11, practitioner and vendor sources; LOOK-002):
interiors are usually photographed in bright, soft daylight (mid-morning to mid-afternoon or an overcast day) with
every light on and several exposures blended so the windows keep their view; the front in the golden hour before
sunset; the "hero" shot at twilight, about 15–30 minutes after sunset, with every light inside and out on. At the site
on 15 February the sun sets at about 6:24 pm (18° up at 5 pm, 5° at 6 pm). `day` and `day-lights-on` match the interior
practice; golden-hour and twilight looks would need more interior light (lamps, pendants as `staging`) and the site
(S15) to read well.

## Speed (S14 step 3, 2026-11-26)

`lookdev_fps.py --spots house` in a 1920 × 954 Play window, Unreal in front; frames per second at the front, the
raised three-quarter, the living room toward the kitchen and the upper hall:

| Lights | Front | Three-quarter | Living | Upper hall |
| --- | --- | --- | --- | --- |
| none (`day`) | 24.9 | 28.1 | 24.2 | 29.5 |
| all 29 (`twilight`), 15 m reach | 19.4 | 22.1 | 10.5 | 14.0 |
| all 29 (`twilight`), 8 m reach (kept) | 25.2 | 28.7 | 13.9 | 17.6 |

S11 measured 29.4–36.6 with six lights on a fresher editor and a smaller house; this editor had been open two days and
used 14 of the Mac's 16 GB while Play ran. Stills and clips render offline, so speed matters only for live walks.
With every light on the interiors stay slow (PERF-001): shadow settings for the local lights are the next lever,
changed only with before/after numbers.

## What this Mac can reach

| Works well | Limits (M4, 16 GB, software Lumen; D008) |
| --- | --- |
| Real sunlight patches and soft bounce light | No Path Tracer on Mac, so there is no ground-truth render to compare with |
| Sharp sun shadows and soft fixture shadows (virtual shadow maps) | Soft, blurry reflections on glossy stone and tile; weak reflections in glass |
| Warm fixture pools against daylight | Windows read almost white at an interior exposure, as with a real camera |
| Good stills and a clip rendered offline at higher quality (step 6) | Some blotchiness in dim corners and shimmer in motion; no site, neighbours or planting outside yet (S15) |

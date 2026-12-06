# Look-dev: the house's material system

Written in plan session S10 (2026-11-03). This page is the rulebook for every later realism session (S11–S16): how
the house's materials are organised, what each setting means, which values are physically sensible, and how to dress
a room without breaking the update loop. Decisions behind it: D004 (Unreal owns presentation), D008 (Mac rendering),
D013 (storage), D014 (free/CC0 only), D021 (level layout), D023 (this system).

**The S11 reference area's look is approved** (LOOK-001, D034, 2026-11-11). The 10 instances judged there are
`approved`; the other 8 stayed `proposed` until a room that shows them is approved (after the S12 approval below, 19
are `approved` and 6 `proposed`). Approval is of the look, not of a
product: tile sizes and products stay open until they are named (FIN-001, RFI-008, RFI-009).

**The S12 rooms' looks are approved** (D039, 2026-11-16, on 36 day and 36 lights-on stills): the bathroom wall tile,
white porcelain, still water, brushed chrome, the white shelving and four room variants (the shower mosaic, the
one-piece stair, the shared bath's mirror and the ceilings' smoother plaster), with the rooms' 18 E-1 lights.
`MI_Concrete_Polished` stayed `proposed` for S13.

**The S13 exterior looks are approved** (D041, D042, 2026-11-18): the polished and exposed concrete, the facade tile, the roof
coating and the garage door's two variants, with the two known limits below. RFI-008 still names no tile product.

## The approved look (S11, LOOK-001, D034)

The living, dining, kitchen and family room are the template for S12–S16. Start every room from these values, and
add a room variant only where a room really differs (How to dress a room, below).

| Part | Approved treatment | Data |
| --- | --- | --- |
| Walls and ceilings | white matte paint over smooth plaster | `MI_Plaster_WarmWhite` |
| Floor | 60 × 60 cm light limestone-look ceramic tile, 3 mm joints; a 3" tile base along the walls (F-29) | `MI_FloorTile_Ceramic` |
| Worktops | honed white marble look (product open, RFI-009), also the 4" backsplash band | `MI_Worktop_Stone` |
| Backsplash | glazed 30 × 7.5 cm linear tile, set out from the band and the sink | `MI_Tile_KitchenBacksplash` |
| Joinery | satin pale oak doors, drawers and panels | `MI_Wood_PaleOak` |
| Frames and glass | dark bronze aluminium, clear glass | `MI_Aluminium_DarkBronze`, `MI_Glass_Clear` |
| Metals | polished chrome faucet; satin stainless sinks and burners; brushed stainless handles | `MI_Metal_Chrome`, `MI_Metal_Chrome_Kitchen`, `MI_Metal_CabinetHardware` |
| Light | sun and sky, fixed exposure EV100 11, the E-1 ceiling lights (off in the `day` look) | [LIGHTING.md](LIGHTING.md), D030 |
| Furniture | `staging` pieces in their own sub-level, checked CC0 models or built pieces | Staging (below), D025, D028, D032 |
| Renders | Movie Render Queue, 1920 × 1080, stills 64 passes, clips 16 per frame | D031 |

Still `proposed`: `MI_Ground_Illustrative` (S15) and `MI_Metal_ApplianceDark` (S16: its meter socket, condensers and solar
heater are still to be seen; the appliances' two variants below are `approved`, D054).

**Noted at the approval, for later rooms and sessions** (checklist results in the
[step 7 session](sessions/2026-11-11-claude-s11-step7.md)):

| Note | Where it goes |
| --- | --- |
| The ceiling plaster's bump reads grainy, like stipple, up close | done in S12: `MI_Plaster_WarmWhite_Ceiling`, half the bump, on the ceilings only (D039) |
| Worktop and table edges are square, with no rounding | DETAIL-001 (geometry, in Blender) |
| The refrigerator and the cooktop are plain placeholder shapes | S16 appliances (D017) |
| Reflections in the rear glass doors are coarse and stepped up close; contact shadows under small furniture are faint | software Lumen's limits (D008); S14 tunes the walkthrough |
| The outside is a flat placeholder ground to the horizon | S15, the site |

**Noted at the S12 approval** (D039; checklist results in the [S12 looks session](sessions/2026-11-13-claude-s12-looks.md)):

| Note | Where it goes |
| --- | --- |
| The storage closet's concrete read as a formed concrete wall laid flat (round tie holes, panel lines), not a polished floor | Replaced in S13 step 3 by ambientCG Concrete 034 (D041). **Known limit, kept by the owner:** the 1.1 m photo repeats faintly across the 6 m carport floor |
| The garage door's tinted glass is lighter than the developer's T-1 rendering: the carport shows clearly through it (S13 step 3) | **Known limit, kept by the owner** (D041): `Opacity` 0.55, the glass master's range ends at 0.6 |
| The shared bath's mirror renders dark at the room still's grazing angle | software Lumen's limit (D008), accepted for now; S14 may try a reflection capture |
| With the lights on, a few tiny bright points shine on the corners of bedroom 1's closet-door frames | highlights, not holes (gone with the lights off); no action |
| The rooms upstairs are empty and read very white | staging, if the owner wants it (STAGE-001's pattern) |

Each later room's look approval runs the same checklist ([phase 3](build-plan/phase-3-realism.md)) on fresh pictures.

## The pieces

| Piece | Where | Made by |
| --- | --- | --- |
| Master materials (5) | `/Game/House/Materials/Masters` | `scripts/unreal/lookdev_build.py`, graphs in `lookdev_graph.py` |
| House instances (20, one per Blender material), room variants (9), site and plant instances (18, S15) and staging instances (3), as of S16 step 3 | `/Game/House/Materials/Instances` | the same, from [unreal/lookdev/materials.json](../unreal/lookdev/materials.json) |
| Look-dev helpers (sky material, grey card, chrome ball, look-dev floor) | `/Game/House/Materials/LookDev` | the same |
| Textures | `/Game/House/Textures/PolyHaven/<asset>`, `/Game/House/Textures/ambientCG/<asset>` | imported by `lookdev_build.py` from the checked downloads |
| Review level | `/Game/House/Maps/L_LookDev` | `scripts/unreal/lookdev_level.py`, layout in [unreal/lookdev/views.json](../unreal/lookdev/views.json) |
| Materials on the house | an override on each imported actor's material slot | `scripts/unreal/lookdev_assign.py` |

Light and exposure are not part of this system: since S11 step 5 they have their own data, script and rulebook,
[LIGHTING.md](LIGHTING.md). Judge materials in `L_House` under that light (EV 11, D030).

**The JSON files are the source of truth.** Change a value in `materials.json`, then run `lookdev_build.py`: it
clears every instance and sets it again from the file. A value changed by hand in the editor is lost at the next
build. Experiment by hand, then copy the value you like into the file.

## Naming

- Master materials: `M_Arch_<Family>`. Instances: `MI_<Surface>_<Variant>`, for example `MI_Plaster_WarmWhite`.
  Look-dev helpers: `MI_LookDev_<Name>`, `M_LookDev_<Name>`.
- Textures: `T_<source's asset id>_<BaseColor | Normal | ARM | HDRI>`, for example `T_oak_veneer_01_ARM`, `T_Marble021_Normal`.
- A room-specific variant is a child instance of the house instance: `MI_FloorTile_Ceramic_PrimaryBath`. Give it only
  the values that differ; it inherits the rest.
- Actors placed by look-dev scripts carry a label prefix (`LookDev `), so a re-run can find and replace them.

## Master materials

| Master | For | Notes |
| --- | --- | --- |
| `M_Arch_Opaque` | plaster, concrete, stone, tile, roofing, ground | photo texture or flat colour; optional procedural tile grid |
| `M_Arch_Wood` | doors, cabinets, vanities | as Opaque without tiles, plus `GrainRotate90` |
| `M_Arch_Metal` | bare metal and painted metal | adds `Metallic` |
| `M_Arch_Ceramic` | sanitary ware, plates, fittings | as Opaque without tiles; glossy defaults come from the instance |
| `M_Arch_Glass` | window and door glass, shower screens, still water | thin translucent, no refraction, lit per pixel; never on Nanite meshes. `apply_mesh_rules.py` finds those meshes by slot name, so a glass-master instance's Blender material must contain the word "glass" or "water" (and no other may); `test_lookdev_data.py` checks this |
| `M_Plant_Foliage` (S15) | photographed leaves on cards: the plants | cut out by a transparency map (masked, two-sided), with light passing through the leaves; the photos on the model's own UVs, the colour divided by the map so the leaves' edges keep their brightness. A texture set with an `Alpha` file gives its instance all four maps. `staging_place.py` puts the instance on the plant's mesh (plants.json `materials`) |
| `M_Site_Wire` (S15) | the overhead wires | real thickness up close; widened with distance so a wire stays about a pixel wide. It moves the vertices, so only on meshes drawn without Nanite (`apply_mesh_rules.py` `NO_NANITE`) |

The plan named the last three masters `M_Metal`, `M_Wood` and `M_Ceramic`; they follow `exports/material-map.json`'s
names instead. The map's `M_Arch_Water` family is an instance of the glass master (`MI_Water_Still`).

The masters use Unreal's classic inputs. With Substrate on (UNREAL_PROJECT.md), UE 5.8 converts them to Substrate
when it compiles; no Substrate nodes are needed. The graphs use stock nodes only: Unreal's Python cannot give a Custom
(HLSL) node its inputs.

## Settings and sensible ranges

Colours are **linear** RGB, as Unreal's colour picker shows them (sRGB 128 is linear 0.216).

**Plants and wires (S15)**

| Setting | Default | Range | Meaning |
| --- | --- | --- | --- |
| `Translucency` (foliage) | 0.6 | 0–1 | the light a leaf lets through, as a share of its own colour: 0 a card, 1 very thin |
| `LeafTint` (foliage) | white | — | multiplies the leaf photo |
| `MinPixels` (wire) | 1.2 | 0–4 | a wire never draws thinner than this; 0 keeps its real size |
| `MaxWiden_cm` (wire) | 6 | 0–10 | the most a wire's radius may grow |
| `WireRadius_cm` (wire) | 0.9 | 0.1–5 | the primaries' modelled radius (`site_street.WIRES`); leave it. One value for all five wires: from afar the telephone line (1.4) draws about 0.5 cm of radius thicker, the neutral (0.8) about 0.1 thinner |

**Mapping**

| Setting | Default | Range | Meaning |
| --- | --- | --- | --- |
| `UVToMetres` | 1 | 0.01–100 | metres per UV unit. House meshes have 1 UV unit = 1 m (S07a world box projection), so leave it at 1 there. On an engine shape scaled by S, use S |
| `WorldAligned` | 0 | 0 or 1 | 1 maps from world position (box projection, 1 m per unit) and ignores UVs. The normal map's directions still follow the mesh's own UVs, so keep `NormalStrength` low with it and check vertical faces |
| `TextureScale_m` | 2 | 0.1–10 | real size of one texture repeat. A texture set fills in its own size (`covers_m`) |
| `TextureAspect` | 1 | 0.1–10 | the photo's V repeat over its U repeat: 1 for a square photo, 0.5 for a 2:1 one. A texture set that is not square fills in its own (`aspect`) (S13) |
| `GrainRotate90` (wood) | 0 | 0 or 1 | 1 turns the grain from V (vertical on doors) to U |

**Surface**

| Setting | Default | Range | Physically sensible |
| --- | --- | --- | --- |
| `BaseColor` | 0.5 grey | 0.02–0.9 for non-metals | charcoal 0.04, concrete 0.25–0.35, white paint 0.75–0.85, fresh snow 0.9 |
| `BaseTint` | white | — | multiplies a photo texture. The build sets it to the target colour divided by the texture's average |
| `TextureContrast` | 1 | 0–2 | the photo's colour figure (grain, veining) around its average: 1 as photographed, 0.5 half as strong. The average stays put, so `BaseTint` still lands it on the target |
| `TextureMean` | 0.5 grey | — | the photo's linear average; the build sets it from the texture set's `linear_mean`. Leave it |
| `Roughness` | 0.6 | 0.02–1 | polished stone or chrome 0.02–0.1, glazed tile 0.2–0.4, satin paint or lacquer 0.4–0.6, matte paint 0.85–0.95 |
| `RoughnessContrast` / `ARMRoughnessMean` | 1 / 0.5 | 0–3 / 0–1 | with an ARM texture, roughness = `Roughness` + (texture − mean) × contrast |
| `AOStrength` | 1 | 0–1 | how much of the texture's baked occlusion shows; Lumen adds its own, so 0.5 is often enough |
| `NormalStrength` | 1 | 0–2 | painted plaster 0.2–0.4, wood 0.5–0.8, raw concrete 1 |
| `Specular` | 0.5 | 0.3–0.7 | 0.5 is right for almost every non-metal (4 % reflectance); leave it |
| `Metallic` (metal) | 1 | 0 or 1 | 1 for bare metal (chrome, steel), 0 for painted or powder-coated metal. Avoid in-between values |

**Variation and tiles**

| Setting | Default | Range | Meaning |
| --- | --- | --- | --- |
| `MacroAmount` / `MacroScale_m` | 0 / 3 | 0–0.3 / 0.5–20 | large, soft brightness variation that hides repetition |
| `TileGrid` (switch) | off | — | draws a tile grid over the colour (Opaque only) |
| `TileSizeU_cm`, `TileSizeV_cm` | 60, 60 | 1–300 | tile size. U is horizontal on walls and X on floors |
| `GroutWidth_mm` | 3 | 0–15 | joint width |
| `TileOffsetU_cm`, `TileOffsetV_cm` | 0 | ±300 | setting-out: moves the joints, for example to start a full tile at a doorway. In UV mode (`WorldAligned` 0) on box-projected walls, U is the world x or y and V the height z, in metres, but Unreal's import turns V into 1 − V: a vertical joint falls at x (or y) cm when `TileOffsetU_cm` = x minus a whole number of tiles, and a horizontal joint at height z cm when `TileOffsetV_cm` = 100 − z minus a whole number of tiles. S11's backsplash shows both |
| `TileTintVariation` | 0.03 | 0–0.2 | per-tile brightness spread, as in a real batch |
| `GroutColor`, `GroutRoughness` | warm grey, 0.9 | — | |

**Glass**

| Setting | Default | Range | Meaning |
| --- | --- | --- | --- |
| `Tint` | pale blue-green | — | the glass colour seen through it |
| `Opacity` | 0.12 | 0.02–0.6 | clear glass 0.08–0.15; the higher, the more reflective and tinted it reads |
| `Roughness` | 0.02 | 0–0.3 | frosted glass 0.2–0.3 |
| `Specular` | 0.5 | 0.3–1 | |

`scripts/test_lookdev_data.py` checks every instance against these ranges in CI.

## The instances (`approved` or `proposed`: D034, above)

| Instance | Blender material | Look | Main values |
| --- | --- | --- | --- |
| `MI_Plaster_WarmWhite` | Warm white plaster | white matte paint over smooth plaster (A-6) | flat colour 0.78/0.76/0.72 (S11 step 3: the photo's stains read as black specks), with Poly Haven Painted Plaster Wall's bumps and roughness; roughness 0.9 |
| `MI_Concrete_Exposed` | Concrete | the right wall's exposed-concrete panel (A-3, F-51), the splash blocks, the driveway's indicative extension, the water meter's box | ambientCG Concrete 034, 0.45/0.44/0.42, roughness 0.75 (D041) |
| `MI_FacadeTile_Proposed` | Facade tile – provisional finish | 60 × 120 cm light-grey stone-look tile, long side horizontal, 2 mm joints (the owner's choice, D041; RFI-008 open) | Concrete 034 at contrast 0.6, 0.55/0.55/0.53, roughness 0.5 |
| `MI_Roof_Waterproofing` | Roof waterproofing | white reflective elastomeric coating (the owner's choice, D041) | 0.80/0.80/0.78, roughness 0.85, Concrete 034's relief at 0.3 |
| `MI_Ground_Illustrative` | Neutral display ground | illustrative ground (D012); not used until S15 | 0.22, roughness 0.95 |
| `MI_FloorTile_Ceramic` | Light limestone floor | 60 × 60 cm ceramic tile (owner's proposed default, RFI-009) | 0.60/0.56/0.50, roughness 0.35, 3 mm joints |
| `MI_Worktop_Stone` | Pale stone worktop | honed white marble (the owner's pick in S11 step 3; product RFI-009); also the backsplash's 4" band and the vanity and laundry tops | ambientCG Marble 021, toned to 0.80/0.79/0.77, roughness 0.22, normal 0.3, mapped from world position (`WorldAligned` 1) |
| `MI_Tile_KitchenBacksplash` | Kitchen backsplash tile | glazed linear tile above the band (A-5; RFI-009). Added in S11 step 2 (D026); set out in step 3: a full course on the band, a joint on the sink's centre line | 0.72/0.70/0.66, roughness 0.12, 30 × 7.5 cm, 2 mm joints, offsets U 2.52 / V −1.56 cm, tint spread 0.03 |
| `MI_Wood_PaleOak` | Interior pale oak | satin pale oak | Oak Veneer 01, 0.52/0.37/0.21, roughness 0.5; S11 step 3: figure halved (`TextureContrast` 0.5), normal 0.45 |
| `MI_Aluminium_DarkBronze` | Dark bronze aluminum | bronze-painted aluminium frames (A-6) | Metallic 0, 0.045/0.032/0.022, roughness 0.4 |
| `MI_Metal_Chrome` | Fixture \| Chrome | polished chrome | Metallic 1, 0.55, roughness 0.05 |
| `MI_Metal_ApplianceDark` | Appliance dark metal | dark painted appliance metal (staging, D017) | Metallic 0, 0.05, roughness 0.4 |
| `MI_Metal_BrushedChrome` | Tour \| Brushed chrome | brushed chrome | Metallic 1, roughness 0.25 |
| `MI_Metal_CabinetHardware` | Cabinet hardware | the kitchen's bar handles and pulls. Added in S11 step 2 (D026): brushed stainless as a stand-in for step 3 | Metallic 1, 0.56/0.57/0.58, roughness 0.3 |
| `MI_Porcelain_White` | White porcelain | glazed vitreous china | 0.80, roughness 0.06 |
| `MI_Glass_Clear` | Clear blue-green architectural glass | clear float glass | opacity 0.12, roughness 0.02 |
| `MI_Water_Still` | Fixture \| Water | still water | opacity 0.25, roughness 0 |
| `MI_Tile_BathWall` | Bathroom wall tile | the showers' wall tile and the wall behind the WCs (A-6, A-5; S12, D037); stack bond, set out from world position from the shower floors' top (S12 step 3, D039) | 0.80/0.79/0.76, roughness 0.15, 60 × 40 cm, 2 mm joints |
| `MI_Concrete_Polished` | Polished concrete floor | the carport's and the storage closet's floors (A-6; S12, D037; the owner's texture, D041) | ambientCG Concrete 034, 0.42/0.41/0.39, roughness 0.28, normal 0.25 |
| `MI_Metal_WireShelving` | Wire shelving | the closets' and the laundry's white wire shelving (A-6 details 3-6; S12, D037); plain white solid boards (the owner's choice, D039) | 0.80/0.80/0.78, roughness 0.45 |

Room variants (child instances with no Blender material; `object_overrides` in `materials.json` says where they go):

| Variant | Parent | Where | Look |
| --- | --- | --- | --- |
| `MI_Metal_Chrome_Kitchen` | `MI_Metal_Chrome` | the chrome slots of the kitchen's two sink bowls, the stone top's sink lining and the four cooktop burners (S11 step 3) | satin stainless steel, 0.56/0.57/0.58, roughness 0.35; the faucet stays polished chrome |
| `MI_FloorTile_Ceramic_ShowerMosaic` | `MI_FloorTile_Ceramic` | the two shower floors (S12 step 3) | 5 × 5 cm mosaic, 2 mm joints, roughness 0.45, set out from world position at the master shower floor's corner |
| `MI_FloorTile_Ceramic_StairPiece` | `MI_FloorTile_Ceramic` | the 15 treads and risers (S12 step 3) | no tile grid: one piece per tread and per riser; the landing and the stair's base keep the floor tile |
| `MI_Metal_Chrome_Mirror` | `MI_Metal_Chrome` | the shared bath's mirror (S12 step 3) | silvered, 0.9, roughness 0.08; dark at grazing angles on this Mac (D008) |
| `MI_Plaster_WarmWhite_Ceiling` | `MI_Plaster_WarmWhite` | the upper floor slab and the roof slab, the ceilings (S12 step 3) | normal 0.15 instead of 0.35 |
| `MI_Glass_Tinted_GarageDoor` | `MI_Glass_Clear` | the garage door's glass (S13 step 3) | dark grey tint 0.06/0.07/0.07, opacity 0.55, roughness 0.03 |
| `MI_Aluminium_Black_GarageDoor` | `MI_Aluminium_DarkBronze` | the garage door's frame (S13 step 3) | black paint 0.025, roughness 0.45 |
| `MI_Metal_ApplianceDark_BlackGlass` | `MI_Metal_ApplianceDark` | the appliances' black glass: the oven's and microwave's doors and controls, the cooktop, the washer's and dryer's windows and control strips (S16 step 3, D054) | near-black 0.02, Metallic 0, roughness 0.05 |
| `MI_Metal_CabinetHardware_Appliance` | `MI_Metal_CabinetHardware` | the refrigerator, and the oven's and microwave's frames and handles (S16 step 3, D054) | satin stainless 0.56/0.57/0.58, roughness 0.5: below 0.4 Lumen traces the reflections, and the refrigerator's large doors showed the trace's grain |

Staging instances (`staging`, no Blender material; put on the built staging pieces by `staging_place.py`, below):

| Instance | Look | Main values |
| --- | --- | --- |
| `MI_Staging_Linen` | the built sofa's light woven upholstery | Poly Haven Cotton Jersey, 0.60/0.57/0.52, roughness 0.85 |
| `MI_Staging_Jute` | the built rug's flat-woven jute | Poly Haven Hessian 380, 0.40/0.30/0.18, roughness 0.9 |
| `MI_Staging_Screen` | the built TV's screen, switched off (family room, STAGE-001) | near-black 0.02, Metallic 0, roughness 0.06 |
| `MI_Staging_Cotton` | S16's white bedding, towels, bath mats and lamp shades (D051) | Poly Haven Cotton Jersey, 0.75/0.74/0.71, texture contrast 0.6, roughness 0.85 |
| `MI_Staging_MatBoard` | the paintings' white mat board (D051, D053) | 0.80/0.79/0.76, roughness 0.9, no texture |
| `MI_Staging_Art01`…`09` | the nine paintings (D052): each its own photo, untinted, filling its board once (`art_textures.py`, textures in `/Game/House/Textures/Art`) | roughness 0.55; 0.35 for the two glazed plates (1, 6) |

The reasons for each value are in `materials.json` (`why`).

## Textures

- **Only registered, checked files.** Every texture needs a row in [ASSET_SOURCES.md](ASSET_SOURCES.md) and a pass
  through [TOOLING_SECURITY.md](TOOLING_SECURITY.md) before use, and the owner's approval for the download.
  `lookdev_build.py` refuses any file whose SHA-256 is not in its set's download record
  (`evidence/lookdev/2026-11-03-s10-texture-downloads.json` for the S10 Poly Haven sets,
  `…/2026-11-09-s11-texture-downloads.json` for the ambientCG stone, `…/2026-11-17-s13-texture-downloads.json` for ambientCG Concrete 034). A source that publishes no checksums (ambientCG)
  is checked by its stated download size instead, and the SHA-256s are recorded on arrival (trust on first use: they
  prove the files have not changed since, not where they came from).
- **Archives:** take only the image maps out of a downloaded zip. Never open a `.blend` from one (it can carry Python).
- **Size:** 2K by default on this 16 GB Mac. Go to 4K only for a surface seen close up in a shot, and record it.
- **Maps:** colour (sRGB), normal (DirectX, as Poly Haven's `nor_dx`; never flip green), ARM (linear; R = ambient
  occlusion, G = roughness, B = metallic).
- **Not in Git** (D013): the downloads stay in `~/Tools/quarantine/<date>-<source>/`; the imported copies travel in
  the Unreal archives.
- **Adding a set:** add it under `textures` in `materials.json` with its `covers_m` (the source's stated real size across
  the photo's width, or a judged one, said so in `why`), its `aspect` if the photo is not square, its `linear_mean` and, with an ARM map, its `arm_roughness_mean`. Measure those on a
  256 px copy (linear = sRGB decoded); the S10 session record shows how. A set from another source or download names
  its own `source_folder`, `evidence` and `unreal_folder`. A set may leave out a map; an instance must not switch on a
  map its set lacks (`test_lookdev_data.py` checks).

## Floor tile rendering

On the imported group 01 ground-floor finish component, the look-dev pass sets `disallow_nanite`. The tile uses its fallback mesh while the slab and the rest of the house keep their existing settings. Two fixed-camera comparisons reproduced a mottled concrete-like band with the original tile setting. Switching only the tile to fallback cleared both views. `lookdev_assign.py --apply` sets the component flag, `--check` verifies it, and `--remove` clears it along with the look-dev materials. Reapply and check after a group 01 reimport. [S11 measurements and pictures](sessions/2026-11-06-codex-s11-floor.md)

S12 step 4 added the group 02 upper floor finish, the same kind of thin sheet (16 m long, 8 mm thick). With Nanite on it drew over the 2 cm shower floors and their drains, so the shower mosaic and the drains never showed; with `r.Nanite 0` both appeared. `lookdev_assign.py` keeps the two sheets in `FLOOR_FALLBACKS` and reports them under `floor_fallbacks` (S11's reports say `ground_floor_fallback`). Reapply and check after a group 01 or 02 reimport. [S12 record](sessions/2026-11-13-claude-s12-looks.md)

S13 step 4 (D042) added the ground, upper and roof slabs: with Nanite on, the 16 m slabs' edges drew about 2 cm short of the walls, a slit along every facade (gone with `r.Nanite 0`; the model has no gap). The five components are in `FLOOR_FALLBACKS`; after a reimport of group 01, 02 or 03, `--check` must report `floor fallback 5/5`.

## How to dress a room

1. Decide the look in `L_LookDev` first: put the instance on a swatch, check it against the 1 m cube, the grey card and
   the chrome ball.
2. If only that room differs, make a child instance (`MI_<Surface>_<Variant>_<Room>`) in `materials.json`'s `instances`
   list, with `parent` set to the house instance and **no** `blender` name (a `blender` name means "the house instance
   for that material"). Then list the objects in `object_overrides` (the variant, the group, the Blender material
   whose slots it takes, the object names from the group's export record) rather than hand-assigning, so a re-run of
   `lookdev_assign.py` keeps it. `test_lookdev_data.py` checks every name against the export records, and
   `lookdev_assign.py` stops before any change if an override matches no slot.
3. Never move, scale or edit an imported actor or mesh. Geometry changes go to Blender through
   [UPDATE_RUNBOOK.md](UPDATE_RUNBOOK.md).
4. After every reimport, run `lookdev_assign.py --apply`, then `--check`. A Blender rename brings a new actor
   without its override.
5. Run `verify_house.py`: materials must not move geometry.
6. Label what you show: finishes `proposed` until the owner approves them (then `approved`, D034), furniture
   `staging`.

## Staging (S11, D025, D028)

Furniture and decor are `staging`, not architecture: they live only in Unreal, in the sub-level
`/Game/House/Maps/L_House_Staging`, with their assets under `/Game/House/Staging`, and never in the Blender master.

- **The list and the places** are in [unreal/staging/staging.json](../unreal/staging/staging.json): each piece's model,
  room, position in house metres (floor tile top z 0.00762) and the direction its front faces in plan.
- **Models** come from two routes (D028): checked Poly Haven CC0 downloads (ASSET_SOURCES.md), and plain pieces built
  by `scripts/staging_pieces.py` + `scripts/staging_build.py` (run `python3 scripts/run_staging_build.py`) into
  `exports/staging/s11/*.glb` where no suitable CC0 model exists. Every staging model's front is local -Y in house
  terms, +Y in Unreal.
- **Placing:** `py "<repo>/scripts/unreal/staging_place.py"` with L_House open. It checks every file against its
  record, imports each model as one combined mesh (checking its size), and replaces the actors it placed before;
  `--remove` takes them away. Afterwards `verify_house.py` needs `--allow "Staging"`.
- **Checks:** `scripts/test_staging.py` keeps every piece on the floor or its support and clear of the house's walls,
  cabinets, fixtures, devices and door swings, and of each other (the rug lies under furniture).
- Collision and Nanite follow Interchange's defaults; they are not tuned for the walkthrough yet.

## Checking scale and response (`L_LookDev`)

- The floor is a 6 × 6 m engine plane in `MI_LookDev_FloorTile` (the floor tile with `UVToMetres` 6). Its joints fall
  every 60 cm from the centre, so the 1 m cube, standing from x 0 to 100 cm, has one edge on a joint and spans 1⅔
  tiles. A top view must show that.
- The sample wall holds one 1 m engine cube per house instance. Engine cubes have UVs 0–1 per face, the same
  1 UV unit = 1 m as the house. S11 step 2 added a fourth row (`views.json`), room for 20; `L_LookDev` shows the two
  new instances once `lookdev_level.py` runs again.
- The sky is the approved HDRI: a sky light uses it, and a large unlit sphere shows it. The exposure is manual, so
  compare materials under the same light. Change it in `views.json` (`exposure.bias`).

## Performance and what this Mac can do

Baseline (S10, 2026-11-04), measured with `lookdev_fps.py`:

- **Settings:** Play in a new editor window asked for at 1920 × 1080, which Unreal reported as 1920 × 956 (probably cut to fit the screen; the size is read in Unreal's interface units), Epic scalability, software Lumen, TSR.
- **Timing:** 3 s warm-up, then every frame for 5 s.

| Spot (`views.json`) | Mean fps | Slowest 5 % of frames |
| --- | --- | --- |
| House, front, street view | 31.4 | 40.0 ms |
| House, front, raised three-quarter | 33.6 | 37.4 ms |
| House, ground floor, living toward kitchen | 30.8 | 40.3 ms |
| House, upper floor, hall | 36.3 | 35.1 ms |
| `L_LookDev`, sample wall | 60.2 | 20.4 ms |

- `L_LookDev`'s median was 61.9 fps, which is probably the editor's frame-rate smoothing limit (62 fps by default; `t.MaxFPS` was 0), so the room likely has headroom.
- Frame times include the editor's own drawing.
- At 1280 × 730 the house ran 34.4–41.1 fps.

To measure, run `py "<repo>/scripts/unreal/lookdev_fps.py" --setup` once per editor session. It sets Play's new-window size to 1920 × 1080; the setting lasts at least for the editor session, and is undone by hand under Play → Advanced Settings → New Window Size. Then open the level, run `--spots house` (or `--spots lookdev`) and click Play within 2 minutes. Measure again after any change that could cost frame time: new textures above 2K, translucency, lights or Lumen settings. Compare like with like (same window size and scalability).

| Expect | Limits on an M4 Mac mini with 16 GB (D008) |
| --- | --- |
| Convincing daylight interiors with soft bounce light (software Lumen) | No Path Tracer: it is Windows-only |
| Good stills, and a video rendered offline with higher-quality settings than live play | Mirrors and glossy floors reflect softly and roughly; glass shows weak reflections |
| A walkthrough that plays smoothly at modest settings | 16 GB of memory limits textures (2K, a few 4K close-ups); some shimmer or ghosting in motion, tuned in S14 |

## Open questions carried forward

- The imported normals' warnings (IMPORT-002) need a look in the Normals view with real materials.
- Tile setting-out (where the first full tile starts): the kitchen backsplash is set out (S11 step 3); the floors and the
  other rooms follow room by room.
- The concrete in the carport may need its own polished instance (A-6) in S13.

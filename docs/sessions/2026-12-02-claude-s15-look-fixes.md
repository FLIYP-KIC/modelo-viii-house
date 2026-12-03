# Session: S15 look fixes, the dashed wires (LOOK-004) and the dark plants (LOOK-005)

## Identity

- Date/time/timezone: 2026-12-02 to 2026-12-03 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5).
- Branch: `agent/claude-s15-site-2026-11-27`, draft PR #25, worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Asked by the owner after the S15 approval (D048): "Yes, fix them first" (before S16).

- Claim: the Unreal content the fixes write (WORK_IN_PROGRESS.md), 2026-12-02 to 2026-12-05; released after the backup
  (2026-12-03).

## Changes

- **Plants (LOOK-005).** A foliage master, `M_Plant_Foliage` (`lookdev_graph.build_foliage`): masked by the plant's
  transparency map, two-sided, with light passing through the leaves; the leaf photo divided by the map, so the photo's
  black background does not darken the leaves' edges or the smaller mips (in display values, as the photo was darkened:
  the code review found the first version dividing light, which left the grass 22 % too dark). Five texture sets and five instances `MI_Plant_*`
  (`materials.json`); `lookdev_build.py` takes a map from a later download with its own record (`role_sources`) and
  flips an OpenGL normal map's green channel. `staging_place.py`: a Poly Haven model's `materials` puts an instance on a
  slot of its mesh, read back and saved; it replaces `opaque_materials`, the cause of the dark look.
- **Wires (LOOK-004).** The street's one model is two: `site_poles` and `site_wires` (the other six `.glb` files came out
  byte-identical). A wire master, `M_Site_Wire` (`build_wire`), moves the vertices out along their normals by what the
  wire lacks to be `MinPixels` (1.2) pixels wide at its distance, at most `MaxWiden_cm` (6). The model is drawn without
  Nanite (`apply_mesh_rules.py` `NO_NANITE`), casts no shadow and takes no part in the bounced light.
- `staging_place.py`: `retired_models`: the old `site_street` folder in Unreal is deleted once nothing uses it.
- Corrected: the statements that the leaves were modelled (plants.json, the download record's note, ASSET_SOURCES.md).

## The causes

- **LOOK-005, the plants.** They are dark because the cut-out leaves' black background is drawn solid. Step 3 read
  "JPEG without alpha" as "modelled leaves, nothing to cut out"; that was wrong. The leaves are photographs on cards
  ([the five colour images](../../evidence/v3/s15-look-fixes/leaf-textures.jpg)), Poly Haven publishes a separate
  transparency map for each plant, and its 1K glTF, with JPEG textures, carries none. Sampling each plant's `BLEND`
  triangles (random points weighted by area, a texel black when every channel is under 8): about 45 % of the jacaranda's
  leaf surface is background, 15 % of the island tree's and Searsia's, 11 % of the grass's, 3 % of the periwinkle's.
  Drawing them opaque (`opaque_materials`) hid a translucent look and made this one. `test_site.py` checks only that the
  colour image is a JPEG, so it passed on the wrong reason.
- **LOOK-004, the wires.** A primary is 1.8 cm thick. In the 1920-pixel street view it is 1.8 pixels wide 12 m away,
  0.9 at 22 m and 0.6 at 32 m; the 2.8 cm telephone line, 1.4 at 22 m, is the one that reads solid. Under a pixel a line
  is drawn in pieces. The size explains it without Nanite; not tested in Unreal.

## Evidence

- [leaf-textures.jpg](../../evidence/v3/s15-look-fixes/leaf-textures.jpg): the downloaded leaf colour images.
- [2026-12-02-s15-plant-alpha-downloads.json](../../evidence/lookdev/2026-12-02-s15-plant-alpha-downloads.json): the five
  transparency maps, 1.35 MB, asked for by name, source and size; the owner: "Yes, download them".
- [scratch-wires-real-size-and-widened.jpg](../../evidence/v3/s15-look-fixes/scratch-wires-real-size-and-widened.jpg): the
  street view's wires at their real size (left) and widened (right).
- [scratch-plants-cut-out.jpg](../../evidence/v3/s15-look-fixes/scratch-plants-cut-out.jpg): the five plants with the
  new material: Searsia, periwinkle; grass, island tree; jacaranda (at its 0.3 scale) lit from the front and from behind.

**How the scratch pictures were made.** In a throwaway Unreal project outside the repository (the engine's windowless
mode; the project's engine settings copied, its content not touched), with `lookdev_build.py` run as it is and
`staging_place.py`'s and `apply_mesh_rules.py`'s own functions on seven models (the five plants, the poles, the wires): 8 masters and 51 instances, no graph
errors; the leaves' slots drawn masked; the rules' checks clean (the mesh-editing subsystem, missing in that mode, had a
stand-in); a copy named `site_street` deleted as a retired model. The pictures have no temporal anti-aliasing, no bounced
light and no ground under the street, and Nanite was off on the two plants (its detail does not stream in that mode).
Shadows are black there for want of sky light. They show the materials work, not the final look; from above, a wire's lit half alone still shows as dashes there.

## Validation

- The 12 test scripts pass (Python 3.11); new tests: each leaf slot takes its own plant's instance and that instance's
  maps are the ones the model's material uses, unshifted on UV 0; the wires are a model of their own, named in
  `NO_NANITE`, without shadow; every map has its checked download; the retired model is gone.
- Code review (code-reviewer agent) before the commit: no blocker. Fixed: the leaf colour was divided in light, not in
  display values (measured again on the five plants: edge texels 0.21–0.54 of the leaf's brightness before, 0.78–0.97
  after, the periwinkle's few 0.35; the grass as a whole 0.78 before, 0.97 after); a test comment that said more than the
  test; the wires' shadow figure; the manifest. Noted: one `WireRadius_cm` for five wires of 0.8–1.4 cm (LOOKDEV.md).
  Found by the scratch run itself: the wires arrive with Nanite on, so `staging_place.py` now saves a master it marks too.
- `python3 scripts/check_project.py`: PASS.
- In the house's Unreal project: see below.

## In the house's Unreal project (2026-12-03)

- **The run.** Unreal reopened from the main checkout; this session was switched to approval prompts first
  (BLENDER_TO_UNREAL.md). The owner ran `load_level` and `s15_site_step2.py --no-pictures` (21:51 UTC): steps 1–7 ran;
  `lookdev_build` 8 masters, 51 instances, 48 textures, no graph errors; site.json 35 pieces placed, the two new models
  imported, `retired: site_street deleted (5 assets)`; plants.json 165 pieces, each leaf slot given its `MI_Plant_*`; mesh
  rules `site_wires: complex_as_simple, nanite_off`; lighting `day` 732/732; house check 19/19. No master was left unsaved.
- **The pictures.** `s11_views.py --spots s15 --modes lit --first-warmup 30`: 8/8, compared at full size with step 4's day
  set. The wires read as continuous lines from the street ([crop](../../evidence/unreal/2026-12-03-s15-look-fixes/wires-street-before-after.jpg)) and from the air,
  where step 4 showed them dashed or hardly at all ([crop](../../evidence/unreal/2026-12-03-s15-look-fixes/wires-aerial-before-after.jpg)); close to the camera they
  are darker and heavier than before, their real 1.8 cm at 8–15 m. The trees and shrubs read lighter green with light at
  the leaves' edges ([tree](../../evidence/unreal/2026-12-03-s15-look-fixes/tree-before-after.jpg)); the front's shrubs stay fairly dark in its open shade. The
  periwinkle reads yellow-orange in places ([crop](../../evidence/unreal/2026-12-03-s15-look-fixes/periwinkle-before-after.jpg)): Poly Haven's own leaf photos
  include two yellow-orange and several yellow-green leaves, reproduced as photographed (measured: the photo's opaque
  texels average display RGB 0.48 / 0.40 / 0.22); the solid dark cards hid them before. The 1 m scale cube showed again
  (step 4 hid it with a line that is not saved).
- **Memory.** 14–15 GB in the session after the rebuild (shader compiling; step 3 saw the same). The owner quit (clean,
  nothing saved after the run); after the restart and `load_level`: **8,966 MB**, steady for two minutes, 44 % of the
  Mac's memory free (step 4: 9,046 MB); 10–11 GB after Play.
- **Speed** (`lookdev_fps.py --spots house`, Play window 1920 × 954; step 4's in brackets): `day` 26.6 (26.6), 28.5
  (28.1), 28.0 (27.8), 35.6 (35.5) fps; `twilight` 22.2 (22.0), 23.9 (23.6), 13.4 (13.4), 17.4 (17.3) fps
  ([day](../../evidence/unreal/2026-12-03-s15-look-fixes/fps-house-day.json), [twilight](../../evidence/unreal/2026-12-03-s15-look-fixes/fps-house-twilight.json)). Unchanged.
- **The final stills, again.** The scale cube hidden by the step 4 line, not saved:
  `py print("hidden:", [a.get_actor_label() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if "scale_ref" in a.get_actor_label().lower() and not a.static_mesh_component.set_visibility(False)])`.
  `s11_views.py --spots s15 --modes lit` in each look after `lighting_place.py --look <look>` (732/732 each): 24/24
  ([day](../../evidence/unreal/2026-12-03-s15-look-fixes/s15-stills-day.jpg), [golden hour](../../evidence/unreal/2026-12-03-s15-look-fixes/s15-stills-golden-hour.jpg), [twilight](../../evidence/unreal/2026-12-03-s15-look-fixes/s15-stills-twilight.jpg);
  the front and the wide aerial at full size in each look). Each look matches step 4 apart from the wires and the
  plants; the cube is gone. Then `lighting_place.py --look day`.
- **The backup.** The owner quit Unreal (clean; the only saves after the stills were `lighting_place.py`'s own).
  `archive_unreal.py --milestone` from the main checkout: `ModelVIII-20261203T222742Z.zip`, 1,769 files, 749,429,114
  bytes, SHA-256 `f9cf80cf…10418ef`. The copy of its record entry to this branch failed (a wrong field name) and the
  command after it put the main checkout's record back, losing the entry there; it was rebuilt from the zip with the
  tool's own functions (size, SHA-256, file count and tree hash read from the zip; `git_head` the main checkout's HEAD,
  which was clean), and the project's files matched the zip's tree. `--verify` from this branch: OK. `--prune`: nothing
  moved. The claim is released.

## Open questions

- Do the street lights stay as built, now that the correct figure is known (step 4's question)?
- If the near wires read too heavy, `MinPixels` and `MaxWiden_cm` on `MI_Site_Wire` thin them (LOOKDEV.md).

## Owner's answer

2026-12-02: "Yes, fix them first" (both flaws before S16); "Yes, download them" (the five transparency maps).

2026-12-03, on the pictures, speed and memory: "Approve the fixes" (D049), with the periwinkle as Poly Haven made it.

## Next action

LOOK-004 and LOOK-005 are done (D049), the stills retaken and the project backed up. PR #25 stays a draft until the
owner chooses to merge it. After it: S16 (furnishing), when the owner chooses.

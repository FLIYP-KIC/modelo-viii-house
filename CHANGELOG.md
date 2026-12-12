# Changelog

## 2026-12-12 — After the release: the film's frames removed

- At the owner's request, the 18 GB of separate film frames on the Mac are in the Trash. The films, the draft and the stills are kept in iCloud. Repairing or re-cutting the film now needs a new render in Unreal.
- The project folder on the Mac is at the released version.

## 2026-12-12 — S20 done: the release accepted

- The owner accepted the release. The film without the white spots is now the release's film, and its small copy is in the repository. All 21 sessions of the build plan are done.
- The delivery folder was checked once more: every file matches, and iCloud reports all of them uploaded.
- At the owner's request, the work is merged into the main branch and that version is tagged `release-2026-12`.
- Still open, and listed in the backlog: the architect's 19 questions, the faint wall band, speed with every light on, and the render setting behind the white spots.

## 2026-12-12 — S20: the film without the white spots, and the map credit

- The owner saw small white spots that move around in the final film and not in the draft. They come from the final render's pictures, not from how the film was put together; they are now removed from the film and from nine of the 11 stills. New tool: `scripts/repair_film_glow.py`.
- The film's end card credits OpenStreetMap. The new film waits for the owner to watch it; the one approved on 2026-12-10 is kept unchanged.
- The delivery folder holds the new film, the cleaned stills and, at the owner's request, the draft film.
- Corrected: S19 logged the spots as the sky showing through gaps in the frames; they are glare around single very bright pixels.

## 2026-12-12 — S20 step 5: the delivery folder

- One folder in iCloud Drive to hand over: the film, 11 stills, the walk through the house (the game view only), a one-page summary and a checksum list, every file checked. The summary's text is docs/DELIVERY.md.
- The site's and plants' looks stay labelled `proposed` (the owner's answer).
- Corrected: not every room check agrees to within 1 cm; two of the 233 measured sizes are 1.5 and 2.7 cm off, inside their own tolerances.
- Found: the film's end card does not credit OpenStreetMap; the summary gives the credit line to publish with it.

## 2026-12-10 — S20 step 4: the accuracy statement and the records

- STATUS.md now opens with what is checked against the drawings and what is not: the house's shape and sizes verified, the architect's 19 open questions, the finishes' products and the site provisional, the furniture staging. README.md, project.json, the plan tracker and the film's validation record are brought up to date; UNREAL_PROJECT.md says how to open the house and walk it; BACKLOG.md lists next improvements.
- The site's and plants' looks keep their `proposed` label, as D048 and D049 decided; the owner is asked whether to change that.

## 2026-12-10 — S20 step 3: the restore test passed

- The Unreal backup, restored into a separate copy, opened and worked: the house check passed 19 of 19 and the walkthrough played. Every release check now passes. The test copy is in the Trash.

## 2026-12-10 — S20 step 2: the release checks

- The owner approved the S20 step list. Every offline check passed and is recorded for the release: the repository check, the test suites, the Blender audits, the film, the stills and the walk recording, and the Unreal backup. The backup is restored into a separate test copy, ready for the owner to open in Unreal.

## 2026-12-10 — S20 step 1: the handover survey

- S20 (final checks, delivery and handover) has started with a read-only survey: where the film, stills, walkthrough and backups are, the checks the plan asks for, every open item a handover must state, and a six-step list for the owner's approval. Nothing in the house, Unreal or iCloud changed.

## 2026-12-10 — S19 merged

- PR #29 (S19: the final film, its stills and the fixes before filming) is merged into main at the owner's request.

## 2026-12-10 — S19 step 7: the film approved

- The owner approved the final film ("Approve the film"). The final marketing film (TOUR-002) is done; the Unreal project's milestone backup follows with Unreal closed.
- The Unreal project is backed up to iCloud Drive as a milestone (checked) and released. S19 is done.

## 2026-12-10 — S19 step 6: the final film

- The final film is joined: 91 seconds at full HD with the title, the end card and the music. Every frame and the whole sound track were decoded back and checked, and its colours match the rendered frames.
- The film and the 11 stills are kept in iCloud Drive (copies checked); a small phone-size copy and the contact sheet are in the repository. It waits for the owner's approval.

## 2026-12-09 — S19 step 5: the final render

- The living room's final frames are made (17 minutes, smooth edges); the other 13 shots will take about 2½ to 3 hours. Faint light spots where the window frame pieces meet are logged (LOOK-008).
- All 14 shots' final frames are made: the other 13 in 2 hours 37 minutes, 2,580 frames in all, every one checked. They match the approved draft's brightness, with no flicker. Next: the 11 stills, then the film is joined.
- The 11 still pictures are made (8 minutes) and checked: four outside views and seven rooms at the final quality. Step 5 is done.

## 2026-12-09 — S19 step 4: the draft cut

- The owner started step 4: every frame of the film rendered quickly in Unreal and joined into a draft for the owner to judge before the slow final render. Unreal is claimed for the render, which changes nothing in the levels.
- The draft film is made: every frame of the 14 shots rendered in Unreal in 17 minutes and joined with the title, the end card and the music into a 91-second film that passed its full check. It waits for the owner's review.
- The faint band seen in editor pictures (LOOK-003) is not in the film's frames.
- The owner approved the draft ("Approve the draft"): the final render starts with one shot, timed.

## 2026-12-09 — S19 step 3: the render modes and the film assembly

- The film can now be rendered at full size in Unreal: a quick draft for checking, the final, and the 11 stills.
- Two new tools join the rendered frames into the finished film on the Mac: the fade from black, the opening title, the end card and the music, in one MP4 that is checked by decoding all of it.
- Tested on made-up frames and code-reviewed; a practice film from the storyboard pictures and the real music passed every check. Unreal was not needed.

## 2026-12-09 — S19 step 2: the bath handles and the bedside lamps

- The owner approved the S19 step list (D065).
- The bath vanities' bar handles get the appliances' satin finish, which removes their yellow-green fringe (LOOK-006).
- The bedside lamps light up with the house lights: a warm bulb in each, and the table lamps' shades glow (LOOK-007).
- Both fixes are in Unreal and the owner approved the before-and-after pictures (D066, `evidence/v3/s19-step2/`). Step 2 is done.

## 2026-12-09 — S19 started: the final film survey

- S19's survey lists what the final film needs and proposes seven steps for the owner's approval, with a draft cut before the slow final render.
- RFI-020: the carport's side is drawn open (9'-0"), and the model matches; with the glass garage door it leaves the garage open, so the architect is asked how it should close.

## 2026-12-09 — S18 merged

- PR #28 (S18: the shot list, the film plan and the approved storyboard) is merged into main at the owner's request.

## 2026-12-08 — S18 done: the storyboard approved

- The owner approved the storyboard (D064). The Unreal project is backed up as a milestone; the bedside lamps are LOOK-007, before the final film.

## 2026-12-08 — S18: four shots reframed

- At the owner's request, the porch walk, living room, stair and rear-yard shots are reframed so their last frames are cleaner (D063).

## 2026-12-07 — S18 step 3: the film's cameras for Unreal

- The storyboard is rendered: the first and last frame of all 14 shots at golden hour, 29 frames in 70 seconds ([sheets](evidence/v3/s18-step3/s18-storyboard-1.jpg)).
- `scripts/unreal/render_s18.py` places the 14 shots as cine cameras and level sequences (steady moves; the closing aerial eases out), checks them, and renders each shot's first and last frame at 960 × 540 for the storyboard ([session](docs/sessions/2026-12-07-claude-s18-step3.md)).
- The bedside lamps are lit as their own step after the storyboard.

## 2026-12-07 — S18 step 2 revised: one golden hour, one smooth flow

- At the owner's request the whole film is at golden hour, inside too, with every light on and the bedside lamps to be lit (D062).
- After reading how luxury-home films are made, every shot now moves at a steady speed through the cuts, all sideways moves go the same way, and the film closes with an aerial rising away from the sunlit house. The checker tests all of it ([plan](docs/CINEMATIC_PLAN.md)).

## 2026-12-07 — S18 step 2: the film's written plan

- The owner approved the S18 step list at 30 frames a second (D061).
- `docs/CINEMATIC_PLAN.md`: a 91-second film of 15 slow shots, from golden hour outside, through the rooms by day, to twilight outside, with an opening title and an end card carrying the honesty labels and the paintings' credit ([session](docs/sessions/2026-12-07-claude-s18-step2.md)).
- The shots are data (`unreal/cinematics/s18_shots.json`) checked offline frame by frame by `scripts/cinematic_shots.py`: every camera clear of the walls, furniture and neighbouring houses, at a natural height and slow enough; plan drawings show every camera's path. Tested in CI.
- `scripts/make_score.py` makes the v2 video's original score 91 seconds long, with no download.

## 2026-12-07 — S18 started: the shot list and storyboard survey

- Step 1, a read-only survey for the final film ([session](docs/sessions/2026-12-07-claude-s18-survey.md)): what the plan asks for, what can be reused (the S11 render route, the approved looks and views, the original score), which rooms and views are worth filming, the open issues that could show on camera, a first 16-shot, 91-second shot list and a five-step plan for the owner to approve. Nothing in the house or in Unreal changed.

## 2026-12-07 — S17 done: the walkthrough approved

- The owner approved the walkthrough (D060): Play in the house level walks every room at eye height, through the doors and up the stairs, stopped by the furniture. TOUR-001 is done.
- Milestone backup `ModelVIII-20261207T203726Z.zip` in iCloud Drive (verified); one older backup moved to the Trash under the keep-three rule.

## 2026-12-07 — S17 step 6: the walk on film

- The owner recorded the walk in Play (80 s). The full recording is kept privately in iCloud Drive; a small copy cut to the game view only (no menu bar or Dock) and a frame-every-5-seconds sheet are in `evidence/unreal/2026-12-07-s17-step6/` ([session](docs/sessions/2026-12-07-claude-s17-step6.md)).
- New `scripts/crop_clip.swift` makes that copy with built-in macOS frameworks and checks every frame's time and colour against what it wrote.

## 2026-12-07 — S17 step 5: the owner walked the house

- A route of 18 stops through every reachable room, with what to check at each ([session](docs/sessions/2026-12-07-claude-s17-step5.md)).
- Walked in Play by the owner: "All fine" — every room, door and the stair, the close spots included.

## 2026-12-07 — S17 step 4 done: where can the walker go?

- After the coffee table moved (placed in Unreal, furniture collision still all good), the walker reaches every room but one closet and the upper floor from the front door; maps in `evidence/unreal/2026-12-07-s17-step4/after-d059/`.

- New read-only `scripts/unreal/walkthrough_sweep.py` maps every spot on both floors where the walker can stand, floods out from the front door to see what it can reach, and tests every doorway; `scripts/walkthrough_map.py` draws the result as a plan per floor ([session](docs/sessions/2026-12-07-claude-s17-step4.md)).
- The owner moved the living room's coffee table 25 cm back (D059) so the walk can leave the front hall; Bedroom 3's nightstand stays, its walk-in closet off the walk.
- The fourth run is the result: 19 of 20 rooms and 12 of 16 doors as expected; the front hall is closed in by the living room's coffee table and Bedroom 3's walk-in closet door by a nightstand, both for the owner to decide; maps and report in `evidence/unreal/2026-12-07-s17-step4/`.
- First runs in Unreal (read-only, changed nothing): the house and its stair form one walkable area, but the front hall is closed off by the living room's sofa and round coffee table (gaps of about 28 and 48 cm against a 56 cm walker), a staging finding for the owner. A sweep fault (a spot exactly on a rug's border or a pocket door's floor rail read as a wall) is fixed; the sweep now also judges every door from the house's main area when the start is closed off, and measures each door's clear width.

## 2026-12-07 — S17 step 3: furniture that blocks the walker

- New `scripts/unreal/walkthrough_collision.py` gives the 35 floor-standing staged pieces (beds, sofas, tables, chairs, cabinets, the two floor plants) a collision box, so the walker stops at them; rugs, mats and everything on furniture or walls stay without ([session](docs/sessions/2026-12-07-claude-s17-step3.md)).
- The walker's step height drops to 25 cm so it cannot climb onto the low coffee table; the stairs still work.
- Run in Unreal and verified: all 20 furniture meshes have one box exactly their size; nothing else changed.

## 2026-12-07 — S17 step 2: the walkthrough character, built and measured

- New in Unreal: `BP_Walker`, a first-person walker 56 cm wide (it passes the half bath's 63.1 cm door), walking at 1.4 m/s with no jump and no arms on screen, and `GM_Walkthrough`, which Play uses in the house level only.
- Its eyes measure 162.0 cm above the ground floor in Play ([session](docs/sessions/2026-12-07-claude-s17-step2.md)). `walkthrough_setup.py` now defaults to that body height.
- Furniture does not block it yet; that is step 3.

## 2026-12-07 — S17 step 2 begins: the list approved (D058), a read-only inspection script

- The owner approved the S17 step list with every default (D058).
- New `scripts/unreal/walkthrough_setup.py --inspect` reads, without changing anything, which game mode and character Play uses in the house level, the character's size, speed and camera, the PlayerStart and the furniture's collision ([session](docs/sessions/2026-12-07-claude-s17-step2.md)).

## 2026-12-06 — S17 step 1: the walkthrough survey

- S17 (the interactive walkthrough, TOUR-001) has started with a read-only survey ([session](docs/sessions/2026-12-06-claude-s17-survey.md)), which also keeps the S17 start prompt for reuse.
- Found: the template character is too wide for Door 7 (68 cm against 63.1 cm), the project's default game mode is Third Person, the outside is shut by the solid Doors 1–3 (D019), and the staged furniture probably has no collision (to confirm in Unreal).
- Proposed a six-step list with defaults for the owner's approval. Nothing changed in Blender or Unreal.

## 2026-12-06 — S16 step 6: the final stills and the staging approval (D057); S16 done

- Final stills of the 14 furnished views (`unreal/lookdev/views.json`'s new `s16-stills` set) in daylight and with the room lights on, each checked offline and looked at full size against the review checklist: [daylight, ground floor](evidence/unreal/2026-12-06-s16-step6/s16-step6-day-ground.jpg), [upper floor](evidence/unreal/2026-12-06-s16-step6/s16-step6-day-upper.jpg), [lights on, ground floor](evidence/unreal/2026-12-06-s16-step6/s16-step6-day-lights-on-ground.jpg), [upper floor](evidence/unreal/2026-12-06-s16-step6/s16-step6-day-lights-on-upper.jpg) ([session](docs/sessions/2026-12-06-claude-s16-step6.md)).
- Memory 8.9 GB after loading, 11 GB after the stills (limit 15 GB). Speed in daylight 25.3–33.2 fps (4–7 % below S15's); with the lights on 13.6–24.5 fps, as S15's twilight (PERF-001 open).
- `docs/ASSET_SOURCES.md` registers step 4's 28 built pieces. New backlog item LOOK-006 (the bath vanities' handle tint) and a clue for LOOK-003 (the faint band is fixed to the picture frame).
- The owner approved the staging ("Approve", D057), S16's gate; no twilight stills (the bedside lamps are not lit, D050). Milestone backup `ModelVIII-20261206T184919Z.zip` (verified) with Unreal closed; the claim is released.
- The owner asked to merge PR #26 ("Yes, merge it"); it is merged into `main` with a merge commit.

## 2026-12-06 — S16 step 5: the upper floor's furniture and the wall art in Unreal, approved (D056)

- One line the owner ran, `scripts/unreal/s16_step5.py`, imported the nine paintings' textures, placed all 78 staging pieces (S16's 49 new: beds, nightstands and lamps, dressers, the TV, bedroom 2's desk, the rug, towels and mats, the laundry basket, the nine framed paintings) and passed the look-dev check (735/736) and the house check (19/19) ([session](docs/sessions/2026-12-06-claude-s16-step5.md)).
- 22 pictures of every furnished room and the nine paintings, Lit and World Normal: [bedrooms](evidence/unreal/2026-12-06-s16-step5/s16-step5-bedrooms.jpg), [paintings](evidence/unreal/2026-12-06-s16-step5/s16-step5-paintings.jpg), [baths and laundry](evidence/unreal/2026-12-06-s16-step5/s16-step5-baths.jpg). Every painting and its mat draws, with no Nanite fault; the laundry picture was retaken higher to show the towels in the basket.
- The owner approved the pictures ("Approve", D056). Unreal backed up with the editor closed (`ModelVIII-20261206T162252Z.zip`, verified); the claim is released. Next: step 6, the stills and the staging approval.

## 2026-12-05 — S16 step 4: the upper floor's furniture and the wall art approved (D055)

- The owner approved the furniture and the nine paintings as previewed ("Approve", D055). The new staging materials are listed in LOOKDEV.md. Next: step 5, the pieces into Unreal.

## 2026-12-05 — S16 step 4: the upper floor's furniture and the wall art, built and placed (offline)

- 28 staging pieces built by script into `exports/staging/s16/`: king and queen beds, nightstands with unlit lamps, dressers, a 55-inch TV, bedroom 2's desk, chair and lamp, the master's jute rug, bath mats, towels, a laundry basket, and the nine framed paintings (D052), the two round plates in round mat windows (D053) ([session](docs/sessions/2026-12-05-claude-s16-step4.md)). S11's armchair and two vases are reused; nothing was downloaded.
- 49 pieces placed in `unreal/staging/staging.json`, labelled `staging`, from the approved brief (D051): upstairs on the 2.598 m tile top, pieces against a wall about 2.2 cm out to clear the tile base.
- The paintings' textures are written by `scripts/art_textures.py` from the checked downloads, outside Git: *L'Étudiant*'s old frame trimmed; the two plates straightened by fitting an ellipse to their rim. Their materials are in `unreal/lookdev/materials.json`.
- New offline tests (`scripts/test_staging_s16.py`, in CI) and wider S11 tests: sizes against the brief and the 1 m cube, every piece on its floor or support, no piece in the house, another piece or a door swing, 0.6 m beside the beds, 0.9 m paths, paintings on their wall faces. Previews: [bedrooms](evidence/v3/s16-step4/s16-step4-bedrooms.jpg), [baths and laundry](evidence/v3/s16-step4/s16-step4-baths-laundry.jpg), [paintings](evidence/v3/s16-step4/s16-step4-paintings.jpg). Unreal is step 5.

## 2026-12-05 — S16 step 3: the appliances in Unreal, approved (D054)

- Group 09 is reimported in Unreal (18 meshes added, none removed) after the no-change test; house check 19/19 ([session](docs/sessions/2026-12-05-claude-s16-step3.md)).
- Three faults in the first pictures are fixed, for the appliances only: a glossy black-glass finish for the oven, microwave, cooktop and laundry glass; a satin steel for the refrigerator, whose grain came from Lumen's traced reflections; and the cooktop drawn without Nanite, which hid its four rings 0.5 mm above the glass ([diagnosis](evidence/unreal/2026-12-05-s16-step3/s16-step3-cooktop-nanite.jpg)).
- The owner approved the final pictures ([sheet](evidence/unreal/2026-12-05-s16-step3/s16-step3-final.jpg), D054). A new CI test file checks the reader of the mesh rules' name list.
- Unreal backed up with the editor closed (`ModelVIII-20261206T010753Z.zip`, verified; one older archive pruned to the Trash); the claims are released.

## 2026-12-05 — S16 step 3: the appliances in the Blender master

- Generic staging models of the refrigerator (36" French-door, brushed stainless), the wall oven and microwave (black glass, stainless frames) in the tall cabinet, a black-glass cooktop on the island and a white front-load washer and dryer replace v2's placeholders, all labelled `staging` ([session](docs/sessions/2026-12-05-claude-s16-step3.md), [views](evidence/v3/s16-step3/s16-appliances.png)).
- The tall cabinet's plain panel is opened for the oven and microwave. Their heights follow A-5 elevation 2 (oven 0.44–1.16 m, microwave 1.16–1.62 m) rather than the brief's, which did not fit the cabinet (a note under D051).
- Room audits: 287 ok, 1 wrong (ST-02) of 288; the oven and microwave check (PR-09) passes at last. Master audit 25/25. Group 09 is to be reimported in Unreal.

## 2026-12-05 — S16: the two round painted plates kept round (D053)

- The owner chose to keep *Hacienda Esmeralda at Santa Isabel* and *Monte de los Cabros* as they are: round plates behind a round window in the white mat, in their square pale-oak frames ([plates](evidence/v3/s16-art/s16-art-plates.png)). Nothing is replaced or downloaded. Next is step 3, the appliances.

## 2026-12-05 — S16: the wall art approved and downloaded (D052)

- The owner approved the nine paintings, their places and the download. The nine images (10.9 MB) are downloaded from Wikimedia Commons into a quarantine folder outside the repository. Every file matches its Commons size and SHA-1, opens as a JPEG and passes the project's scan ([session](docs/sessions/2026-12-05-claude-s16-art-download.md), [record](evidence/v3/s16-art/art-downloads.json)).
- Wikimedia Commons is registered as an asset source (per file, public domain or CC0 only), and the nine images are in the asset register.
- *L'Étudiant*, a visitor's photo, is cropped to remove slivers of its frame.
- Two of the paintings, *Hacienda Esmeralda at Santa Isabel* and *Monte de los Cabros*, turned out to be painted on round ceramic plates, with the glaze's shine in the photos. A preview shows them in round mat windows ([framed preview](evidence/v3/s16-art/s16-art-framed.png), [plates](evidence/v3/s16-art/s16-art-plates.png)); the owner chooses whether to keep them so or replace them.

## 2026-12-04 — S16: the wall art's paintings and places, for approval

- Nine public-domain paintings chosen from Wikimedia Commons (seven by Francisco Oller, two by José Campeche), each placed on a wall and checked by script: hanging heights, A/C heads, windows, doors, switches, outlets and the furniture in front (0 failures). Two plans and nine wall views to scale in `evidence/v3/s16-art/`. Nothing downloaded yet; the owner approves the paintings, their places and the download ([session](docs/sessions/2026-12-04-claude-s16-art.md)).

## 2026-12-04 — S16: the staging brief approved, wall art added (D051)

- The owner approved the staging brief and asked for wall art: Puerto Rican paintings by Francisco Oller and José Campeche (public domain), in the bedrooms, the living, dining and family rooms and the upstairs hall, in thin black or pale-oak frames with white mats. The paintings and their places are next, for the owner's approval.

## 2026-12-03 — S16 step 2: the staging brief

- The upstairs rooms are drawn to scale with the proposed furniture ([session](docs/sessions/2026-12-03-claude-s16-step2.md), [plans](evidence/v3/s16-step2/)): a king bed in the master facing a dresser with a TV, an armchair by the low window and a rug; queen beds in bedrooms 1–3 with nightstands and unlit lamps; dressers in bedrooms 1 and 3; a desk corner in bedroom 2; towels and mats in the baths; a basket in the laundry.
- Every bed has at least 0.6 m beside it and at its foot, every main path is at least 0.9 m wide, and no door or sliding closet door is blocked (checked by script, no failures).
- The appliances are sized for step 3: a 36-inch French-door refrigerator, a 30-inch wall oven with a microwave above it, a 30-inch glass cooktop, a 27-inch front-load washer and dryer.
- Nothing needs downloading: the pieces are built by script, and the armchair and two vases are already in Unreal. Awaiting the owner's approval.

## 2026-12-03 — S16 started: the street lights kept; PR #25 merged

- S15's pull request (PR #25) was merged into `main` on 2026-12-03, after the look fixes were approved (D049). The status and hand-over notes said it was still a draft; corrected.
- The street lights: asked again with the right figure (each lights a soft patch of road at twilight, about two and a half times as bright as the road around it), the owner kept them as built ("Keep as built", a note under D048). Nothing changes.
- S16, furnishing and virtual staging, has started with its survey ([session](docs/sessions/2026-12-03-claude-s16-survey.md)): the four bedrooms upstairs are empty; the free model library has no modern bed or appliance, so most furniture would be built by script; the kitchen and laundry appliances would become better generic models, with the missing oven and microwave added. Nothing in Blender or Unreal changed.
- The owner approved the S16 step list with every default ("Approve the list", D050): king and queen beds upstairs, a desk corner in bedroom 2, no curtains, unlit bedside lamps, stainless appliances.

## 2026-12-03 — S15: the wires and plants fixed and approved (D049)

- The power lines now read as continuous lines from the street and from the air: they are a model of their own whose material keeps them about a pixel wide in the distance (LOOK-004).
- The plants' leaves are cut out by Poly Haven's transparency maps and let light through: the trees and shrubs are lighter green instead of almost black (LOOK-005). The periwinkle along the walk shows Poly Haven's own yellowed leaves; the owner kept them.
- Ran in the house's Unreal project (house check 19/19); speed and memory unchanged. The owner approved both fixes ("Approve the fixes", D049).
- The 24 final stills are taken again in day, golden hour and twilight ([session](docs/sessions/2026-12-02-claude-s15-look-fixes.md)), and the project is backed up (`ModelVIII-20261203T222742Z.zip`, 749 MB, verified).

## 2026-12-02 — S15 done: the backup, and corrections

- The site step is closed: the Unreal project is backed up (`ModelVIII-20261202T161250Z.zip`, 740 MB, verified) and the claim on its files released.
- Corrections after the approval: the street lights do light the road at twilight (it was reported that they barely do); the captions of the two street views were swapped on the sheets (the final three are redrawn); the dark shape in the golden-hour aerial was checked against the terrain and is a hill's shadow.
- The owner asked for both flaws below to be fixed before S16. Their causes are found: the leaves are cut-out pictures whose black background was drawn solid (not modelled leaves, as first reported), and the wires are thinner than a pixel from about 20 m ([session](docs/sessions/2026-12-02-claude-s15-look-fixes.md)).
- Built, not yet in the house's Unreal project: the plants' leaves cut out by Poly Haven's transparency maps with light passing through them (LOOK-005), and the power lines in a model of their own that stays about a pixel wide from afar (LOOK-004). Tried in a throwaway Unreal project first.
- Two flaws seen at full size and put on the backlog: the power lines look dashed (LOOK-004) and the plants look very dark (LOOK-005) ([session](docs/sessions/2026-12-01-claude-s15-step4.md)).

## 2026-12-01 — S15: the step 3 list (D047) and the neighbours

- The list for step 3 is ready for the owner's approval: simplified copies of this house on the new street's other lots, the existing houses behind from public maps, power poles and street lights, and five free plants from Poly Haven (each download asked for first). There is still no free palm ([session](docs/sessions/2026-12-01-claude-s15-step3.md), [plant previews](evidence/v3/s15-step3/plant-candidates.jpg)).
- The owner approved the step 3 list with its defaults ("Approve the list", D047).
- Part 1, the neighbours: simplified copies of this house stand on the new street's 29 other lots, mirrored on every other lot and in four paint colours, each carport on its driveway; the 53 existing houses nearby (50 behind the lot, 3 past the street's west end) stand as plain two-storey blocks on their mapped outlines. Checked in Blender ([six views](evidence/v3/s15-step3/blender-neighbours-check.jpg)). In Unreal every check passed, and the pictures show the street lined with houses on both sides and the existing houses behind ([sheet](evidence/unreal/2026-12-01-s15-neighbours/s15-neighbours-site-sheet.jpg)). The owner approved the neighbours ("Approve").
- Part 2, the street details: six concrete power poles along the far side of the street with their wires, a street light on every second pole (three; they come on only in the twilight look) and a yellow fire hydrant in the planting strip at the edge of the house's lot. Checked in Blender ([six views](evidence/v3/s15-step3/blender-street-check.jpg)) and in Unreal by day and at twilight ([day](evidence/unreal/2026-12-01-s15-street/s15-street-day-sheet.jpg), [twilight](evidence/unreal/2026-12-01-s15-street/s15-street-twilight-sheet.jpg)): at twilight the street lights' heads glow, but with a soft pool of light on the road under each (first reported, wrongly, as barely showing). The owner approved the street details as built ("Approve").
- Part 3, the plants: the owner approved five free Poly Haven downloads one at a time (a jacaranda, a dry-forest tree, a shrub, periwinkle and grass; 287 MB, all checked). 261 plants are placed by script: periwinkle in the bed beside the house's walk, beds and shrubs in the neighbours' front yards, young jacarandas in seven back yards, and trees and scrub scattered thinly on the empty land. Checked in Blender ([six views](evidence/v3/s15-step3/blender-plants-check.jpg)) and in Unreal ([pictures](evidence/unreal/2026-12-01-s15-plants/s15-plants-day-sheet.jpg)); the first pictures showed the far trees as bare branches (Unreal dropped their small leaves with distance), fixed by a setting that keeps their leaves. With Unreal using 16 GB of memory, over the 15 GB the list allowed, the owner chose fewer far plants: the trees and scrub on the empty land are halved (165 plants in all, none moved). The owner approved the plants ("Approve"); step 3 is done.
- Step 4 began: after a restart Unreal uses 9.0 GB with the whole site loaded, well under the 15 GB limit ([session](docs/sessions/2026-12-01-claude-s15-step4.md)); the list of stills, checklist, speed and backup is ready for the owner. The owner approved it: 24 final stills in three looks (day, golden hour, twilight), the checklist passed with notes, and Unreal runs as fast by day as before the site (a little slower outside at twilight), using 9–12 GB. The owner approved the site ("Approve the site", D048).

## 2026-11-30 — S15: step 2 approved; the far land and sea (D046)

- The owner approved the far land on the Unreal pictures ("Approve"). Next: the textures, each download asked for first.
- The first texture: the owner approved downloading ambientCG's Ground 109 (dry dirt with small pebbles, free CC0, 32 MB) for the dry ground. Checked and set on the ground. In Unreal it reads as dry dirt with pebbles up close; from above its repeat showed as a grid, now toned down. A first picture's odd marks at the porch were gone on the retake ([sheet](evidence/unreal/2026-11-30-s15-ground-texture/s15-ground-site-sheet.jpg)).
- The owner approved the dry ground ("Approve"). Next: the lawn grass, the street's asphalt and the broom-finish concrete, each download asked for first.
- The second texture: the owner approved downloading ambientCG's Grass 007 (a lawn with weeds and small bare patches, free CC0, 36 MB) for the lawns. Checked and set on the lawns. In Unreal its small brown stems first came out purple: the colour setting tripled the photo's blue to make the green duller. The lawn now keeps the photo's own colour, a little less green, and a new check refuses any colour setting that shifts a photo's colours like that. The stems are brown again and the lawn reads as a mown yard lawn with weeds ([sheet](evidence/unreal/2026-11-30-s15-lawn-texture/s15-lawn-site-sheet.jpg), [close up, before and after](evidence/unreal/2026-11-30-s15-lawn-texture/lawn-close-before-after.jpg)).
- The owner approved the lawns ("Approve"). Next: the street's asphalt and the broom-finish concrete, each download asked for first.
- The third texture: the owner approved downloading ambientCG's Asphalt 020 L (clean, smooth, dark grey asphalt, free CC0, 38 MB) for the street. Checked and set on the street at its present dark grey. In Unreal it reads as fine, even asphalt up close, in the same shade as before; from straight above a faint, soft repeat shows ([sheet](evidence/unreal/2026-11-30-s15-asphalt-texture/s15-asphalt-site-sheet.jpg), [close up, before and after](evidence/unreal/2026-11-30-s15-asphalt-texture/asphalt-close-before-after.jpg)).
- The owner approved the street ("Approve"). Next: the broom-finish concrete for the driveways, walks and sidewalks, its download asked for first.
- The fourth texture: the owner approved downloading ambientCG's Concrete 048 (a broom-finished concrete, free CC0, 29 MB) for the driveways, walks, sidewalks and curbs. Checked and set on its own site material, toned from beige to a light concrete grey; the house's own concrete is unchanged. In Unreal it reads as broom-finished concrete, a touch warmer than before; up close its 1 m repeat shows as a faint grid on the driveway ([sheet](evidence/unreal/2026-12-01-s15-concrete-texture/s15-concrete-site-sheet.jpg), [close up, before and after](evidence/unreal/2026-12-01-s15-concrete-texture/concrete-close-before-after.jpg)).
- The owner approved the paving ("Approve"): all four site textures are approved. Next: a backup of the Unreal project, then step 3 (neighbours, street details, plants).
- The owner closed Unreal and the project is backed up to iCloud Drive (576 MB, checked against its record; the oldest non-milestone backup moved to the Trash). Next: step 3, the neighbours, street details and plants, its list for the owner's approval first.
- The owner approved the ground, paving and walls and chose to close the ground's edge with real land ("Approve, real land").
- One more download from the same government elevation service (4.3 MB, under the owner's 5 MB limit): the land about 10 km around the lot at 20 m squares, from the mountains to the north to the sea about 8 km south. The lot's coordinates stay out of the project files.
- The far land joins the detailed ground with no gap, carries on to the horizon, and the sea lies at sea level beyond the shore. Checked by 9 new offline tests, a code review and in Blender, then placed in Unreal by the same line: both ends of the street now end in real hills and no view reaches the end of the ground ([session](docs/sessions/2026-11-30-claude-s15-far-land.md)).

## 2026-11-30 — S15 step 2 in Unreal: the site placed, its ground's edge to close

- This chat now asks before each action while Unreal runs (the project's rule for Unreal's MCP server), and Unreal was opened on the house.
- One line put the site into Unreal: the ground, the paving and the walls in their own sub-level, walkable in Play mode; the sun now lights the house from the rear right, as the north facing requires. The house check passed 19/19 and 16 pictures were taken ([sheet](evidence/unreal/2026-11-30-s15-step2/s15-step2-site-sheet.jpg)).
- The pictures match the Blender check, with one fault to fix: the ground stops 220 m from the lot, and past it a dark band shows at the end of the street and a black void in the views from above. The owner chooses the fix ([session](docs/sessions/2026-11-27-claude-s15-step2.md)).

## 2026-11-27 — S15 step 2: the ground, the paving and the walls (D045)

- The owner confirmed that the carport faces the new street to the north and approved the list. The house now faces about 8° (north) for the sun; the looks keep their dates and times.
- The site is built from the 2023–25 lidar around the lot: the ground over 440 × 440 m, and a new street with 30 lots, each with a lawn, a concrete driveway falling 5 % from the carport, a walk to the porch, a sidewalk, a planting strip that holds the water meter, valve and cleanout, a curb, and 1.8 m block walls at the sides and rear. The street follows its real slope (1.4 m up to the east, 2.6 m down to the west), so each lot sits at its own level; the house's lot keeps the house's level.
- Checked under the house in Blender, by 23 new offline tests and by a code review, whose findings are fixed. The lot's coordinates stay out of the project files. Next: the owner runs one line in Unreal ([session](docs/sessions/2026-11-27-claude-s15-step2.md)).

## 2026-11-27 — S15 step 1: the site survey (read-only)

- Morning check: PR #24 (S14) was merged on 2026-11-26; the handoff notes now say so. Unreal's content is unchanged since its last backup (only the merged settings file differs).
- S15, site and landscape, has started. The owner gave the house's map pin. Public data, with the owner's go-ahead (USGS 1 m lidar from 2018 and 2023–25, OpenStreetMap), shows the lot on the graded pad of a new subdivision just north of Hacienda Isabel: an interior lot, almost flat, with the existing houses' yards about 1.8 m lower behind it.
- The house probably faces the new street to the north (about 8°), the reverse of the assumed facing: on the looks' date the front would have no direct sun. The owner confirms before anything turns.
- Free CC0 plants that read as Puerto Rico's south coast were found on Poly Haven; no free realistic palm. A proposed step 2 list (ground, standard driveway and walk, sidewalk and street, block walls) waits for the owner ([session](docs/sessions/2026-11-27-claude-s15-survey.md)).

## 2026-11-26 — S14 done: the lighting review approved (D044)

- Three new times of day, each at the brightness the owner picked from sample pictures: morning (9:00 am, lights off), golden hour (5:30 pm, lights on; one stop darker outside than first estimated) and twilight (6:45 pm, every light on; one stop brighter).
- Twilight's sun, 5° below the horizon, no longer lights the house: only the sky does.
- A light-leak pass over 36 inside views, with the lights off under a low sun, found no leak. A faint shading band on some walls is noted for later (LOOK-003).
- Speed with every light on: shortening the ceiling lights' reach from 15 m to 8 m made every spot about 30 % faster with no visible change (the owner kept it). Interiors with all 29 lights stay slower than with none (PERF-001).
- The owner approved the lighting on review sheets of every S14 view at the four times of day. House check 19/19; milestone backup `ModelVIII-20261126T183044Z.zip` ([session](docs/sessions/2026-11-26-claude-s14-step3.md)).

## 2026-11-24 — S14 step 2: the closet fix (F-60), the new looks and inside/outside exposure (D043)

- The owner approved the step 2 list (D043). Bedroom 1's glass closet and the linen closet now reach the ceiling (F-60), in Blender and in Unreal (group 07 reimported; house check 19/19).
- Each look now has an inside and an outside exposure: outside pictures are exposed correctly by themselves (day: EV 11 inside, EV 14 outside); the porch and the carport count as outside.
- The three new looks went in as data; the white balance and tone curve are written down in LIGHTING.md, with a source row for every light, the sun and the sky ([session](docs/sessions/2026-11-24-claude-s14-step2.md)).

## 2026-11-24 — S14 step 1: the lighting survey (read-only)

- Morning check: PR #23 (S13) was merged on 2026-11-19 and CI on `main` passed; Unreal is unchanged since its last backup; the handoff notes now say so.
- S14, lighting design, has started. All 29 E-1 lights already have their Unreal light; the sun is real for the neighbourhood (orientation assumed); one time of day and one exposure exist.
- One finding, F-60: the glass fronts of bedroom 1's closet and the linen closet stop 5.1 cm under the ceiling slab with nothing above them, an open slit; A-6 gives them 8'-0" rough openings like every door. Two proposed checks (UF-100, UF-101) run on v3.1: 2 wrong, as expected before a fix ([session](docs/sessions/2026-11-24-claude-s14-survey.md)).
- Next: the owner approves the step 2 list (F-60, three new times of day, inside and outside exposure, a light-leak pass, speed, stills).

## 2026-11-18 — S13 done: the exterior stills and the owner's approval (D042)

- A thin dark line along the walls proved to be a 2 cm slit that Nanite drew at the long slabs' edges. The three concrete slabs now draw their fallback mesh, as the two floor sheets do (`floor fallback 5/5`); no geometry changed, and the ceilings are unchanged.
- The five outdoor lights were seen on at their E-1 places; the final exterior stills were taken; the review checklist passed with notes; house check 19/19 over 705 meshes. The owner answered "Approve the looks": the six S13 looks and the outdoor lights are `approved`.
- Milestone backup `ModelVIII-20261118T164307Z.zip` (516 MB, 1,627 files), verified; the prune moved `ModelVIII-20261116T204744Z.zip` to the Trash; claim released ([session](docs/sessions/2026-11-18-claude-s13-stills.md)).

## 2026-11-18 — S13 step 3: the exterior looks and lights in Unreal (D041)

- The owner decided six looks one at a time: a downloaded CC0 texture for the polished concrete (ambientCG Concrete 034, picked from four previews; size, SHA-256s and scan recorded), a smoother and lighter exposed concrete, 60 × 120 cm light-grey stone-look facade tile (RFI-008 provisional), a white reflective roof coating, dark tinted glass in a black frame for the garage door, and the five E-1 outdoor lights as inside.
- Data: `materials.json` (the texture set, four instances, two garage-door variants), `lighting.json` (five fixtures), `views.json` (four spots); the opaque masters gain `TextureAspect` for a 2:1 photo (default 1, no other material changes) ([session](docs/sessions/2026-11-17-claude-s13-looks.md)).
- In Unreal: build passed, look-dev 717/718 (floor fallback 2/2), 29 lights placed (609/609 checks), house check 19/19, 30 pictures from 15 spots. The owner kept two known limits: a faint 1.1 m repeat in the carport floor and garage glass lighter than the T-1 rendering. The looks stay `proposed` until step 4. Backup `ModelVIII-20261118T144306Z.zip` (516 MB, 1,627 files), verified; the prune moved `ModelVIII-20261113T190940Z.zip` to the Trash; claim released.

## 2026-11-17 — S13 step 2: the exterior rebuilt in Blender and Unreal, approved (D040)

- The owner approved the step 2 list ("Approve the list"). Both masters are rebuilt by `build_v3.py` with the new `scripts/exterior_detail.py` (18 offline tests): the frame around the master window is a 2'-6" box on the front plane with its 1'-8" left member (F-50); A-3's exposed concrete is a 1'-0" panel in the right wall (F-51); the slab edges are plaster (F-52); every window and glass door has A-6's frame sizes, sills and drips (F-53), windows D their two sashes (F-54), door 1 a 3'-0" pull bar (F-55); the roof drains have outlets (F-57). Found while building and fixed: two splash blocks floating at the floor's level (F-58) and overlapping surfaces on the facades that would flicker in Unreal (F-59). The roof stays flat (F-56 was not asked for).
- Room audits 284 ok of 286 (as before, plus EX-01…EX-17), master audit 25/25; the export changed groups 01, 02, 03, 04, 05 and 13 (39 objects added, none removed; 705 meshes). Pictures in `evidence/v3/s13-step2/` ([session](docs/sessions/2026-11-17-claude-s13-step2.md)).
- In Unreal: groups 01, 02, 03, 04, 05 and 13 reimported from this worktree after a no-change test, mesh rules, look-dev 717/718 (floor fallback 2/2), house check 19/19 over 705 meshes, 22 exterior pictures from eleven new spots. The owner approved: "Approve the changes". Backup `ModelVIII-20261117T182036Z.zip` (511 MB, 1,623 files), verified; the prune moved `ModelVIII-20261112T191905Z.zip` to the Trash; claim released.

## 2026-11-17 — S13 step 1: the exterior survey (read-only)

- S13, the exterior envelope, has started. The four facades, the roof and the carport of v3.1 were compared with A-3 (and its vectors), A-6, A-2, A-1, E-1 and T-1's rendering. Nothing in the model or in Unreal changed.
- Eight findings, F-50…F-57: the frame around the master window should be a 2'-6" box on the front plane (the model's top band is a 10" strip 2'-2" back); A-3's 1'-0" exposed-concrete piece at the right front is missing; the slab edges show concrete on every facade where the drawings plaster; window and door frames are hairlines with no sills or drips (A-6 details 1–2); windows D lack their two sashes; door 1 lacks its long pull bar; the roof is flat where A-2 draws falls; the drain outlets are missing. One drawing question, RFI-019 (window D's operation, window C's width).
- Ten proposed checks (`evidence/v3/s13-survey-checks.json`) run on v3.1: 1 ok, 5 wrong, 4 missing, as expected before a fix. Pictures in `evidence/v3/s13-survey/` ([session](docs/sessions/2026-11-17-claude-s13-survey.md)).
- Next: the owner approves the step 2 list (one Blender rebuild), then the looks and the five exterior lights (step 3) and the exterior stills (step 4).

## 2026-11-16 — S12 step 4: the room stills, a floor fix and the owner's approval (D039)

- In Unreal: the step 3 looks and the 18 room lights built, applied (676/677 slots) and placed (509/509 checks). The first stills showed the shower floors in the 60 cm floor tile, without their drains. Two ideas were tried and undone (restated switches; variants built straight from their masters). With `r.Nanite 0` the mosaic and drains appeared: Nanite drew the group 02 upper floor finish (16 m × 8 mm) over the 2 cm shower floors. `lookdev_assign.py` now keeps a component-level Nanite fallback on both thin floor sheets, groups 01 and 02 (`FLOOR_FALLBACKS`; check: floor fallback 2/2).
- 72 stills of 18 spots (`day` at 0 and -1, `day-lights-on` at -1 and -2); the review checklist passed with notes; house check 19/19. The owner approved: "Approve, concrete later". `approved`: the bath wall tile, porcelain, still water, brushed chrome, white shelving, the four S12 room variants and the 18 lights; the storage closet's `MI_Concrete_Polished` stays `proposed` for S13 (it reads as a formed concrete wall). The shared bath's mirror stays dark at a grazing angle (D008, accepted).
- Docs: LOOKDEV.md (the approval, the variants, the notes, both floor sheets), LIGHTING.md (the 18 fixtures), UPDATE_RUNBOOK.md and HANDOFF.md (the second fallback). Evidence in `evidence/unreal/2026-11-13-s12-looks/` ([session](docs/sessions/2026-11-13-claude-s12-looks.md)).
- Backup `ModelVIII-20261116T204744Z.zip` (510 MB, 1,582 files), verified; the prune moved `ModelVIII-20261112T011107Z.zip` to the Trash; claim released. S12 is done.

## 2026-11-13 — S12 step 3: the interior looks, data written (D039)

- The owner decided ten looks one at a time: stacked bathroom wall tile set out from the shower floors, a 5 × 5 cm mosaic on the shower floors, one piece per stair tread and riser, a silvered mirror in the shared bath, a smoother plaster on the ceilings only, plain white shelves, clear-glass closet doors (RFI-018 open), the closet concrete, porcelain and water judged on the stills, and the 18 E-1 lights of the S12 rooms. Written to `materials.json` and `lighting.json`; tests and code review passed; not yet run in Unreal ([session](docs/sessions/2026-11-13-claude-s12-looks.md)).

## 2026-11-13 — S12 step 2 in Unreal, approved

- No-change test from the new worktree passed; groups 01, 02, 03, 06, 07, 08, 09, 13 and 14 reimported; mesh rules on 684 meshes; 18 orphan meshes deleted; look-dev rebuilt with the three new instances and applied (676/677 slots); house check 19/19 with 666 meshes; twenty lit pictures from ten new `s12` spots. The owner approved the changes. Backup `ModelVIII-20261113T190940Z.zip` (verified); the prune moved `ModelVIII-20261111T223117Z.zip` to the Trash; claims released.

## 2026-11-12 — S12 step 2: the interior rebuild in Blender (D037, D038)

- F-49 (D038, the owner: "Yes, fix it first"): the code review found v2's front-facade frame running through the master shower, a 1'-1" ledge and a column; both pieces are removed from the bath, the frame on the bedroom's facade is kept (check UF-99, group 03 added to the reimport).
- The owner approved the survey's list ("Approve the list", the recommended choices). New `scripts/interior_detail.py` (21 offline tests) and `fix_interiors` in `build_v3.py`: the 3" tile base in every room A-6 lists (stepped on the stair); the showers' glass as 2'-6" panels; wall tile to the ceiling in the showers and behind the WCs; shower heads, valves and linear drains; wall-hung vanities with drawers, and a vanity in the half bath; the laundry's tub on legs; wire closet shelves with hanger rods on A-1's outlines and linen shelves; the hole by door 3 closed; the carport's and the storage closet's floors as polished concrete; the master WC's extra wall removed and door 7 at the partition; plaster on the stair's undersides and stair-well edges.
- Both masters rebuilt: 89 new build changes, the earlier 346 identical; room audits 267 ok of 269 with 41 new checks (the same two open items); master audit 25/25; export 666 meshes, groups 01, 02, 03, 06, 07, 08, 09, 13 and 14 to reimport. Three new materials with `proposed` Unreal instances (`MI_Tile_BathWall`, `MI_Concrete_Polished`, `MI_Metal_WireShelving`). Unreal updated on 2026-11-13 (the entry above) ([session](docs/sessions/2026-11-12-claude-s12-step2.md)).

## 2026-11-12 — S12 step 1: the interior survey (F-42…F-48, RFI-017, RFI-018)

- S12, the interior rollout, started at the owner's request ("Start S12"). Step 1 compared every interior S11 did not dress (the half bath, the ground-floor hall and stair, the storage closet, the upstairs hall, bedrooms 1–3, the master bedroom, the walk-in closets, closet 19, the linen closet, the laundry, both bathrooms and the master WC) with A-1, A-5, A-6, A-7, E-1 and P-1 and with the v3.1 export records. Nothing in the model or in Unreal changed.
- Seven new errors (ACCURACY_FINDINGS.md): both shower screens close their showers where the drawings show 2'-6" panels (F-42); an undrawn 4" wall in the master WC puts door 7 4" off its drawn opening (F-43); no vanity in the half bath (F-44); the laundry sink nearly twice the drawn width (F-45); a hole over the storage closet's wall by door 3, through to the carport (F-46); tile in the storage closet where A-6 asks for polished concrete (F-47); closet shelves floating off the walls instead of A-6's wire shelf and rod (F-48). Plus the 3" tile base in every room, shower wall tile and mosaic floors, shower heads and wall-hung vanities.
- Two drawing conflicts for the architect: A-5's written master-bath dimensions are 4" short of its own drawing (RFI-017), and the closet doors are glass in the schedule and mirror in a detail (RFI-018).
- 34 proposed checks (`evidence/v3/s12-survey-checks.json`) ran read-only on v3.1: 11 wrong, 23 missing, as expected before the fixes. A findings sheet is in `evidence/v3/s12-survey/`. The proposed step 2 Blender list and step 3 looks wait for the owner ([session](docs/sessions/2026-11-12-claude-s12-survey.md)).
- HANDOFF.md: S12 runs in the worktree `lucid-euler-1d129c`; the old line that said to stay in `modelo-viii-s08-export-22a6ad` is corrected, and the no-change reimport test comes first.

## 2026-11-12 — DOOR-001: the master walk-in closet's door and the laundry opening (D036, F-40, F-41)

- In Unreal, DOOR-001's first changes are reimported (groups 04, 06, 07, 09 and 14; nothing added or removed): mesh rules 644 meshes, materials 646/647, house check 19/19, and the owner saw eight lit `doors` pictures.
- The owner asked whether every door is exactly where the drawings put it. Each hinged door's swing arc was measured from A-1's vectors: A-1 centres every swing 1 1/2" inside its opening, and 10 of 14 doors sit so to within 2 mm (the master WC follows A-5's written chain, F-06; door 1 is RFI-001). Two did not: the master walk-in closet's door stood 3" in front of the partition line it belongs to (F-40), and the laundry opening was the type-6 2'-8" where A-1 and A-5 write 3'-0" (F-41, probably A-6's door 5; RFI-011 updated). The owner chose "Fix both now".
- `build_v3.py`: `fix_master_wardrobe_door` moves the closet door 3" back; `fix_laundry_door` widens the opening to 3'-0" from the rear hinge, the corridor wall ending 4" sooner. Trial build: only those 12 changes. Room audits 225 ok of 227 with UF-90…UF-92 (the same two open items); master audit 25/25; every door re-measured ([door-arc-check.json](evidence/unreal/2026-11-12-door-001/door-arc-check.json)). Exported: group 07 to reimport. A ninth `doors` picture spot faces the master bedroom's two doors.
- In Unreal: group 07 reimported (117 meshes, none added or removed), mesh rules 644, materials 646/647, house check 19/19, nine lit `doors` pictures ([sheet](evidence/unreal/2026-11-12-door-001/doors-unreal-lit-final.jpg)). The owner approved the doors ("Approve the doors"). Backup `ModelVIII-20261112T191905Z.zip` (510 MB, 1,548 files), verified; the prune moved `ModelVIII-20261111T170451Z.zip` to the Trash. DOOR-001 is done; claim released.

## 2026-11-12 — DOOR-001: the seven doors where A-1 draws them, and every door frame up to the ceiling (D035)

- The owner chose to fix the step 7 door check's findings ("Fix the doors now"). In the build scripts (`build_v3.py`): bedroom 3's door and its walk-in closet's door turned into the two rear walls at the hall end, hinged by the hall wall, which is now solid; the closet's rear wall shortened to its drawn 4'-4" and its shelves cut back 20 cm; the master bedroom's door moved 4" right into its drawn opening; door 3, the master bath's, the laundry's and bedroom 2's closet doors hung from their other jambs (F-32…F-38). The 15 frame heads that stopped 5 cm under the slab now reach it, closing the slit over each door (F-39).
- Both masters rebuilt: the trial build differed from the committed record only by those changes and E-1's hall switch E1-095, which now stands at its drawn place on the closed hall wall. Room audits 222 ok of 224, with 36 new checks for each moved door's wall, opening and hinge end and every door's head (the same two open items, ST-02 and PR-09); master audit 25/25. Every door redrawn over A-1 now matches ([the seven doors](evidence/unreal/2026-11-12-door-001/doors-after-7.png)).
- Exported: groups 04, 06, 07, 09 and 14 to reimport in Unreal. `views.json` has eight `doors` picture spots for the owner's check. Reimported the same day (next entry).

## 2026-11-11 — S11 step 7: the look is approved (LOOK-001, D034); the door check (F-32…F-39)

- Fresh editor pictures of the living, dining, kitchen and family room and the half bath's door (20 in all: 11 Lit, 9 World Normal) went through the phase 3 review checklist with the approved clip. Scale, materials, light, geometry, accuracy, honesty and motion pass in the area, with notes: a grainy ceiling plaster up close, square worktop and table edges, placeholder fridge and cooktop, coarse reflections in the rear glass up close, faint contact shadows under small furniture, and the placeholder outside ([every view](evidence/unreal/2026-11-11-s11-step7/step7-all-views.jpg), [close-ups](evidence/unreal/2026-11-11-s11-step7/step7-notes-closeups.jpg)). The clip measured steady: at most a 0.6 % brightness step between frames, no flicker.
- The owner approved the look ("Approve the look"). LOOKDEV.md records the approved treatment as the template for S12–S16; 10 instances and the light (`materials.json`, `lighting.json`) are now `approved`, 8 instances stay `proposed`. Nothing changed in Unreal (pictures only; the project still matches the last backup).
- The door check against A-1: 9 of 16 doors match. Bedroom 3's door and its walk-in closet's door stand in the wrong wall (as F-31 did), the master bedroom's door is 4" off its opening, five doors are hinged at the wrong end, and 15 door frames leave a 5 cm open slit under the slab ([the seven doors](evidence/unreal/2026-11-11-s11-step7/door-check-7.png); F-32…F-39, DOOR-001). Not fixed yet.

## 2026-11-11 — S11 fix F-31: the half bath's door 7 in its right wall (D033)

- The owner spotted that the ground-floor half bath "doesn't look right": an empty opening in the wall facing the hall. Against A-1 and A-5, door 7 stood in the wrong wall, the rear wall facing the living room, while its real opening in the right wall was empty. The fault came from v2 ([drawing, model and fix](evidence/unreal/2026-11-11-s11-powder-door/f31-drawing-model-fix.png)).
- Fixed in the build scripts (`fix_powder_door` in `build_v3.py`; the living room's tile base in `room_detail.py`): door 7 turned into the right wall's opening, hinged at the rear and opening into the bath; the rear wall closed. Both masters rebuilt; room audits 186 ok of 188 with five new checks (GF-44…GF-48) on which wall holds the door and its hinge side; master audit 25/25; groups 01 and 06 exported ([plan before and after](evidence/unreal/2026-11-11-s11-powder-door/f31-plan-preview-before-after.png)).
- In Unreal: groups 01 and 06 reimported, mesh rules and materials reapplied (646/647), house check 19/19 with door 7 measured in its opening, two pictures; the owner approved the door ([from the hall](evidence/unreal/2026-11-11-s11-powder-door/powder-door-from-hall-1280.jpg)). Backup `ModelVIII-20261112T011107Z.zip` (510 MB, verified); the prune moved `ModelVIII-20261110T041833Z.zip` to the Trash; claim released. [Session](docs/sessions/2026-11-11-claude-s11-powder-door.md).

## 2026-11-11 — S11 family room, layout B (STAGE-001, D032)

- The owner chose layout B for the empty family room, a lounge facing the TV outlet in the drawings plus a bar shelf, and approved the furniture list ([plan and models](evidence/unreal/2026-11-11-s11-family-room/)).
- Five Poly Haven CC0 models downloaded into their own quarantine folder and registered: a 2.44 m TV console, a coffee table, a bar shelf, wine bottles and a vase (34 files, every MD5 matched, scan clean). A 65" TV is built by script (`staging_pieces.tv`) with a glossy screen instance, `MI_Staging_Screen`.
- `staging.json`: download batches per model, shelf heights for the bar shelf, and 11 new pieces (29 in all). The fit test now checks the tile base as strips along the walls, pieces on shelves, and turned parts in a model.
- `views.json`: three family-room inspection spots; `kitchen-wide` moved 0.6 m forward, out of the bar shelf.
- In Unreal: the first placement failed safely (the TV console's file animates its doors, so its body came in as a skeletal mesh); the staging import now forces static meshes and skips animations. Then: 29 pieces placed, every new model within 0.05 cm of its file's size, three pictures, house check 19/19. The owner approved the room ([pictures](evidence/unreal/2026-11-11-s11-family-room/)). Backup `ModelVIII-20261111T223117Z.zip` (510 MB, verified); claim released. [Session](docs/sessions/2026-11-11-claude-s11-family-room.md).

## 2026-11-11 — S11 step 6: the stills and the clip (D031)

- The owner approved three 1080p renders of the lit living, dining and kitchen in the `day` look: a wide still, a close still of the wooden bowl on the marble, and a 12 s camera clip ([evidence](evidence/unreal/2026-11-10-s11-renders/)). Rendered with Movie Render Queue, switched on for the editor session only; the MP4 is made with macOS AVFoundation, which decodes every frame back.
- New: `unreal/cinematics/s11_renders.json`, `scripts/render_shots.py`, `scripts/unreal/render_s11.py` (place, `--check`, `--render draft|final`, `--remove`), `scripts/encode_clip.swift`, and a CI test (`test_render_s11.py`) that keeps every camera place at least 0.2 m from the house and the furniture. Two tool rows in TOOLING_SECURITY.md.
- Fixed before the first save: Unreal's Python compares structs such as camera binding IDs by identity, so a correct camera cut failed its check; structs are now compared by their exported text.
- Frame rate with the new lights: 28.5–36.6 fps (S10: 30.8–36.3). House check 19/19 with `--allow "Staging" "Lighting" "Render"`. Backup `ModelVIII-20261111T170451Z.zip` (383 MB, verified); claim released.
- The owner wants the house improved before more video: furnishing the empty family room is next (STAGE-001), and golden-hour and twilight looks are noted (LOOK-002). [Session](docs/sessions/2026-11-10-claude-s11-renders.md).

## 2026-11-09 — S11 step 5: light and exposure (D029, D030)

- The living, dining and kitchen are lit with the real sun for the owner's neighbourhood, Urbanización Hacienda Isabel in Santa Isabel, on 15 Feb at 3:30 pm. The house is assumed to face south (D029). A real-time sky light and a manual exposure of EV 11, chosen by the owner from two brackets, complete the daylight. The six E-1 ceiling lights are assumed LED flush mounts at 3000 K (RFI-007), off in the everyday look. The template's sun, sky light and haze are switched off.
- New: `unreal/lighting/lighting.json`, `scripts/lighting_math.py`, `scripts/unreal/lighting_place.py` (place, `--check`, `--remove`; 149 read-back checks), a CI test (sun position against an independent method), `docs/LIGHTING.md`, and a brightness bracket in `s11_views.py` (`--exposure-offsets`).
- In Unreal: sub-level `L_House_Lighting`, 12 pictures ([before and after](evidence/unreal/2026-11-09-s11-light/before-after-day-lights-on.jpg)), house check 19/19 with `--allow "Staging" "Lighting"`; the owner walked through it and approved the look. Backup `ModelVIII-20261110T041833Z.zip` (383 MB, verified); claim released.

## 2026-11-09 — S11 step 4: the staging (D028)

- The owner approved the staging mix: nine Poly Haven CC0 models (armchair, side table, coffee table, two plants, vase, succulent, bowl, cutting board) and simple pieces built by script where no suitable free model exists (sofa, oak dining table with four chairs, two counter stools, jute rug).
- Downloaded and checked (all MD5s matched, scan clean), registered, built (`exports/staging/s11/`) and laid out (`unreal/staging/staging.json`), with a new Unreal script to place them in their own sub-level and a CI test that keeps every piece clear of the house. [Session](docs/sessions/2026-11-09-claude-s11-staging.md).
- In Unreal: 18 pieces placed in `L_House_Staging`, six views ([pictures](evidence/unreal/2026-11-09-s11-staging/six-views-with-staging.jpg)), house check 19/19 with `--allow "Staging"`. Backup `ModelVIII-20261109T230249Z.zip`. Claims released.

## 2026-11-09 — F-30 fixed: the sink base is open under its bowls (D027)

- The rebuilt sink base's body went up through both sink bowls, so the bowls showed an oak floor about 5 cm down. With the owner's approval its body is now cut away under the bowls; nothing changes outside the closed cabinet.
- Both masters rebuilt (audits unchanged, master audit 25/25); only `Kitchen sink base` changed in the export. Group 09 reimported: mesh rules, look-dev apply and check, six views and house check (19/19) passed. [Sink before and after](evidence/unreal/2026-11-09-s11-step3/f30-sink-before-after.jpg). Backup `ModelVIII-20261109T151825Z.zip`. Claims released.

## 2026-11-09 — S11 step 3: the approved finishes, in Unreal

- The owner approved the finishes list. Changed in `unreal/lookdev/materials.json` and the scripts, not yet run in Unreal:
  - plaster as a flat paint colour (the photo's stains showed as black specks);
  - oak with half the grain contrast, through a new `TextureContrast` setting;
  - satin steel for the sink bowls and burners, through the first room variant and a new `object_overrides` list (faucet stays chrome);
  - backsplash set out with a full course on the stone band and a joint on the sink's centre line.
- Worktop: the owner chose ambientCG Marble 021, a free CC0 white marble. It was downloaded, checked, scanned and registered (ASSET_SOURCES.md, TOOLING_SECURITY.md), toned to a real white-stone brightness, and set on the worktop material. `lookdev_build.py` now takes textures from a second source. [Session](docs/sessions/2026-11-08-claude-s11-finishes.md).
- In Unreal: build, apply (7 kitchen slots), check (646/647), six views and house check (19/19) passed; [before and after](evidence/unreal/2026-11-09-s11-step3/six-views-before-after.jpg). Backup `ModelVIII-20261109T142459Z.zip`.
- New finding F-30: the sink cabinet's body fills the bottom of both sink bowls; the fix waits for the owner.

## 2026-11-08 — S11 step 3 started: review of Codex's scripts

- Claude's code review of Codex's changes to `lookdev_assign.py` and `s11_views.py`: no serious faults; three medium ones fixed.
  - `lookdev_assign.py` changes the ground-floor Nanite flag only after the material pass succeeds, and says so when a run does not check it.
  - `s11_views.py` ends a stranded picture run (and puts its settings back) instead of blocking every later run until Unreal restarts.
- Claude holds the Unreal content claim for step 3. [Session](docs/sessions/2026-11-08-claude-s11-finishes.md).

## 2026-11-06 — Codex pause and return to Claude

Recorded the owner-requested pause after the S11 floor correction, with the branch, live Unreal project, verified backup, open tests and next finish task in the [handoff](docs/sessions/2026-11-06-codex-pause-claude-handoff.md). The saved project matches the existing milestone backup. All binary claims are released.

## 2026-11-06 — S11 kitchen floor comparison

Fixed the concrete-looking bands across the ground-floor kitchen tile. Two camera angles isolated the tile component. After reopening, six views showed the saved result and the material and house audits passed. The verified milestone backup is `ModelVIII-20261106T224117Z.zip`. [Pictures and session](docs/sessions/2026-11-06-codex-s11-floor.md).

## 2026-11-06 — S11 paused after step 2: hand-over

- The owner stopped Claude's session after step 2 and is giving the project to ChatGPT for a while.
- **Backup:** the milestone `ModelVIII-20261106T220956Z.zip` (D020, before a hand-over). Its content is the same as `…215346Z.zip`.
- **Claims:** released (WORK_IN_PROGRESS.md).
- **Records:** the S11 session record has a "Hand-over" section. HANDOFF.md says to continue from the S11 branch (PR #20), not main, and why.

## 2026-11-06 — S11 step 2: the reference room's Blender detail (D026)

- **Owner approval:** the six-item list from step 1 (D026).
- **Build:** new `scripts/room_detail.py` (pure geometry, tested in CI by the new `scripts/test_room_detail.py`), called by `build_v3.py`'s new `fix_reference_room` after the engineer elements:
  - F-27: the island's top keeps the drawn 5'-2" × 3'-4" outline; the cabinet under it is 5'-0" × 2'-0", leaving a 1'-3" seating overhang (provisional);
  - F-28: the slabs' downward faces take `Warm white plaster`; no geometry moves;
  - F-29: a 3" tile base in the living, dining and family rooms and at the kitchen return;
  - the kitchen cabinets get doors and drawers with 3 mm reveals, 4" toe kicks set back 3", and bar handles and pulls (`<cabinet> | handles`), each cabinet within its old bounds;
  - the backsplash becomes a 4" stone band with 1'-8" of linear tile above it.
- **New materials:** `Kitchen backsplash tile` and `Cabinet hardware`, with `proposed` instances `MI_Tile_KitchenBacksplash` and `MI_Metal_CabinetHardware` (materials.json, material-map.json); the look-dev sample wall gains a row.
- **Build fix:** objects the build adds now get their world matrix at once. Before, `build-v3-record.json` logged local bounds for the 18 objects added since S06a, and the review scenes clipped them with stale positions; the two v3 review previews (`assets/previews/house-*-v3.png`) were regenerated.
- **Checks:** room audits 181 ok / 1 wrong / 1 missing of 183 on v3 and v3.1 (K-01…K-04 now measure the island's top; new K-16…K-21, FN-01, FN-02; nothing lost), master audit 25/25, export 14 groups and 644 meshes. Groups to reimport: 01, 02, 03, 09.
- **Look-dev fix:** `lookdev_graph.clear()`. UE 5.8's `delete_all_material_expressions` removes only about half the nodes per call, so each rerun of `lookdev_build.py` left about half of the old graph behind as orphan nodes (M_Arch_Opaque had 124 nodes after S10, then 185 and 216 after today's two runs). The two runs before the fix logged 793 "Failed to compile Material" warnings. The rerun with the fix brought the counts back to S10's (124, 85, 72, 71, 4) and logged none. New `scripts/test_lookdev_graph.py`, in CI.
- **In Unreal** (seven `py` lines, run by the owner; evidence in `evidence/unreal/2026-11-06-s11-step2/`):
  - groups 01, 02, 03 and 09 reimported: 14 meshes and 2 imported materials added, nothing removed;
  - mesh rules set on the 14 new meshes, 0 breaks;
  - look-dev on 646 of 647 slots (16 changed), check passed;
  - verify 19/19 with 644 meshes, largest drift 0.0001 cm;
  - 12 pictures, taken twice.
- **Floor flaw found:** parts of the tile floor render as the slab's concrete, and which parts changes with the camera and between runs. In Blender and in the FBX the tile sits 7.6 mm above the slab, and verify's bounds check passed; the cause is not established. Step 1's pictures had it too. Step 1 had put it down to a ceiling reflection; the record now says that was wrong. Step 3 starts with a read-only test to find the cause.
- **Backup:** `ModelVIII-20261106T215346Z.zip` (S11 steps 1 and 2); `--prune` moved one older backup to the Trash.

## 2026-11-05 — plan S11 started: the living/kitchen reference room (LOOK-001), step 1

- **Plan:** the owner chose to put a few `staging` pieces in the living, dining and kitchen during S11, before the light, and to leave the whole-house furnishing in S16 (D025; phase-3-realism.md and the plan log updated).
- **Inspection pictures:** new `scripts/unreal/s11_views.py` (read-only) takes HighResShot pictures from six new `s11` spots in `unreal/lookdev/views.json`, in Lit and World Normal, and puts the viewport and the editor's background preference back afterwards. `scripts/test_lookdev_data.py` checks the spots' ids and positions.
- **IMPORT-002:** no visible shading fault in the area's Normals view (`evidence/unreal/2026-11-05-s11/`); tangent bases are not shown directly.
- **Findings (ACCURACY_FINDINGS.md, S11 review):** F-27 the island cabinet fills the whole 3'-4" top, where A-5 draws about 2'-0" with a seating overhang (provisional reading); F-28 the ceilings are bare concrete, where A-6 specifies plaster with white matte paint; F-29 no 3" tile base. Fixes are proposed for step 2 (the Blender half of plan task 1), pending the owner's approval.
- **Unreal:** nothing changed or saved, so no backup was needed.

## 2026-11-04 — stair corrections from the owner's walkthrough (D024)

- **Findings:** the owner saw something standing on the stair landing and an opening at the top of the second flight. Checked against A-1 and A-7, both were v2 errors, and a third was found: no guard between the flights (ACCURACY_FINDINGS.md, stair review).
- **Build (`scripts/build_v3.py`):**
  - `fix_closet_side_wall` (F-24) lowers the storage closet's right wall from 5'-0" to 3'-7", under the landing;
  - `fix_stair_closet_wall` (F-25) adds the missing 3'-2" piece of the stair / walk-in closet wall, before the engineer elements;
  - `fix_stair_guard` (F-26) adds a 4" plastered guard wall between the flights, its top 3'-0 3/4" above the nosings, through a new `add_prism` helper;
  - a new `require_name` guard stops the build if Blender renames a new object (v2 holds unused objects with the names it would take).
- **Rebuilt:** both masters, the previews, the build and export-prep records. Stair switch E1-098 now sits on the new wall piece at its drawn spot (RFI-015 now lists five symbols).
- **Checks:** room audits 173 ok / 1 wrong / 1 missing of 175 (new GF-43, UF-57, UF-58, UF-59), master audit 25/25, export 14 groups and 630 meshes. Before/after pictures and the new checks run on v2 are in `evidence/v3/stair-review-2026-11-04/`.
- **Unreal:** groups 06, 07, 08 and 14 reimported, mesh rules and look-dev materials reapplied (630 of 631 slots), check 19/19. Evidence in `evidence/unreal/2026-11-04-stairs/`.
- **Questions:** new RFI-016 on the stair guards' type and finish and the handrail.
- **Backup:** `ModelVIII-20261105T032813Z.zip`.

## 2026-11-04 — plan S10: the look-dev foundation

- **Material system (D023):** `unreal/lookdev/materials.json` defines five master materials, 15 house instances and 3 look-dev helpers, with every parameter's default and sensible range.
  - `scripts/unreal/lookdev_build.py` builds them from stock nodes (`lookdev_graph.py`) and reads every value back. The parameters are mapping in metres, tint, roughness, normal, ambient occlusion, a procedural tile grid, macro variation, wood grain, metal and thin glass.
  - The rulebook is the new `docs/LOOKDEV.md`.
- **Textures:** four Poly Haven CC0 sets at 2K, approved by the owner, MD5-checked and scanned (ASSET_SOURCES.md, TOOLING_SECURITY.md):
  - painted plaster, Concrete Wall 008 and Oak Veneer 01;
  - the Kloofendal partly cloudy sky HDRI.

  Not in Git (D013). The tiles are procedural at the owner's sizes: floor 60 × 60 cm, facade 30 × 60 cm, both `proposed`.
- **On the house:** `scripts/unreal/lookdev_assign.py` puts an instance on every imported actor's material slot as an override (628 of 629; the 1 m cube is the exception). It can also check them or take them off. The check stayed 19/19.
- **Review level:** `scripts/unreal/lookdev_level.py` builds `L_LookDev`, with an HDRI sky, manual exposure, a tiled floor, a sample wall, a 1 m cube, a grey card and a chrome ball.
- **Frame rates:** `scripts/unreal/lookdev_fps.py` measures fixed spots during Play. The house runs at 30.8–36.3 fps at 1920 × 956, and `L_LookDev` at 60 fps, probably the editor's frame-rate limit.
- **Mesh rules:** `apply_mesh_rules.py` treats slots named "glass" or "water" (whole words) as translucent and sets Nanite both ways. The three WC water surfaces lost Nanite, and a false match on the roof's "waterproofing" slot was caught and reversed.
- **Tests:** `scripts/test_lookdev_data.py` (8 tests, in CI) checks the material data against the map, the ranges and the texture record. `scripts/unreal/s10_mesh_material_test.py` showed a mesh-asset material surviving a no-change reimport.
- **Backup:** `ModelVIII-20261104T152614Z.zip` (milestone, start of phase 3).

## 2026-11-03 — plan S09: the update loop, and the glass garage door

- **Garage door (D022):** `build_v3.py` gained `fix_garage_door`, a glass sectional door with four sections of six lites in a bronze frame, filling the modelled carport opening between the front columns, 19'-0" × 8'-0" (provisional, RFI-014). The master stages were rebuilt; the audits are unchanged. In Unreal, group 04 was reimported with the door.
- **Update runbook:** `docs/UPDATE_RUNBOOK.md`, followed in S09. It covers the decision, the build scripts, the rebuild and audits, the export, the reimport, the rules, the orphan clean-up, the check and the backup, plus rollback and test procedures.
- **Sub-level reimport fix (D021):** `import_house.py --reimport` now opens each group's sub-level on its own. With `L_House` open, every reimported actor was replaced and all Unreal-side material overrides were lost. With the fix, all of them survived.
- **Tools:**
  - `run_house_export.py` lists the groups to reimport, comparing bounds, a new shape fingerprint, materials and parents, and flags an FBX left by a test. It also has a test mode (`--model`, `--records`).
  - `make_test_revision.py` gained `--stretch`, `--delete` and `--rename`.
  - `verify_house.py` gained `--records` and an orphan-asset check.
  - `import_house.py` gained `--delete-orphans`.
  - New `scripts/unreal/s09_overrides.py` applies, checks and removes test overrides.
  - Export records now carry a geometry fingerprint per mesh.
- **Results:** the test (a move, reshape, delete and rename) arrived and was reverted. The final check passed 19/19 (628 meshes). Backup `ModelVIII-20261103T215420Z.zip`; the S03 archive was pruned to the Trash.

## 2026-11-03 — question sheet update; the carport door answered (D022)

- **RFI.md:**
  - RFI-006 is answered: the owner confirmed a glass sectional garage door (D022).
  - New RFI-014: that door's size, header, track headroom, motor position and glass.
  - New RFI-015: six electrical symbols that land on a window or past a wall end in the model (from S06b's placement).
  - RFI-010 now notes the roof A/C unit drawn on a drain, and the solar riser in the parapet.
  - RFI-001 now records A-1's 3'-8" Door 1 opening against A-6's 3'-3" rough opening.
  - New section: "What each open item could mean on site", a construction watch list.
- **D022:** records the carport answer, and the owner's confirmation that the walkthrough and the accuracy work stay in scope.

## 2026-11-02 — plan S08: the whole house in Unreal

- **Export:** `exports/house-v3.1/` holds 14 FBX groups from the v3.1 master: collections 01–09 and 12–15, plus the porch steps. That is 626 meshes and 4 empties. `scripts/run_house_export.py` exports them all and cross-checks the groups. `fbx_export.py` gained `include_collections`, `skip_hidden`, an optional scale reference, and handling of Blender's 63-byte name limit.
- **Unreal:**
  - `L_House` holds lighting and staging, with one always-loaded sub-level per group (D021). It is built by `scripts/unreal/import_house.py`, which also reimports groups.
  - The check is `scripts/unreal/verify_house.py`, which passed 18/18 with a maximum drift of 0.0001 cm. It covers the slabs, floor heights, toilet facings and window counts.
  - Plan pictures come from `scripts/unreal/house_screenshots.py`.
- **IMPORT-001 fixed:** the scripts no longer call `save_current_level()`, which checks a level out even with revision control off. No "Unable to Check Out" message appeared.
- **Mesh rules:** `apply_mesh_rules.py` takes `--groups` and several folders, and gives door handles no collision along with their leaves (D019 addendum). It now also saves the levels its changes mark as unsaved; that has not yet run on a real change.
- **Tests:** a no-change reimport of the porch steps passed; the powder-room check passes 8/8; the owner's Play test was fine.
- **Backup:** `ModelVIII-20261103T025955Z.zip` (milestone); the S02 archive was pruned to the Trash.

## 2026-11-02 — PR #10–#13 merged; Unreal backup cleanup rule (D020)

- At the owner's request, merged PR #10–#13 (S07a, S07b, S02, S03) into main in order, each CI-green, with merge commits; branches kept. main then equalled the S03 head, and CI on main passed.
- Added D020 and an AGENTS.md rule.
  - Unreal backups keep the 3 newest archives plus milestones.
  - `python3 scripts/archive_unreal.py --prune` moves the rest to the macOS Trash and marks them pruned in `unreal/archives.json`.
  - `--milestone` marks an archive to keep.
  - 2 new tests.
- Marked `ModelVIII-20261103T000702Z.zip` (the end of phase 0) as the first milestone. A first `--prune` moved nothing.

## 2026-11-02 — plan S03: PIPE-001 reimport proof

- **`scripts/fbx_export.py`:** new spec option `stable_mesh_names`. It gives each exported mesh, in memory, a modifier-free mesh named after its object, and checks the FBX geometry names. `run_fbx_export.py` gained `--record`.
- **New export:** `exports/pipe001-powder-room-v3.1/`, the PIPE-001 selection from the v3.1 master with stable names.
- **New scripts:**
  - `scripts/unreal/import_fbx_scene.py`: import into a new level with the house pipeline, "Preserve Editor Changed Properties", or reimport through the SceneImport asset;
  - `scripts/unreal/apply_mesh_rules.py`: exact-shape collision, Nanite off for glass and water, no collision on door leaves (set on the mesh);
  - `scripts/make_test_revision.py`: a throwaway copy of the master with objects moved, under `work/`.
- **Verify script:** `scripts/unreal/pipe001_verify.py` takes `--record` and `--output`, and checks mesh asset names.
- **Proof:** the v3.1 powder room imported into `L_PIPE001_PowderRoom_v31` with all 30 meshes named after their objects. A 5 cm lavatory edit and its revert were reimported, each passing 7/7 at 0.0 cm. Overrides, collision, Nanite and the door rule survived, and no asset was added or lost. PIPE-001 is done; the procedure is in BLENDER_TO_UNREAL.md.
- **After the code review:**
  - `import_fbx_scene.py` requires `--level` for reimports and exactly one SceneImport asset, builds the pipeline before the level, fails loudly and keeps one report per run;
  - `apply_mesh_rules.py` reads blend modes, gained a read-only `--check` and keeps one report per run;
  - the verify script fails on mesh actors outside the record;
  - the export checks for duplicate and clashing Unreal names, and the launcher warns when a test export overwrote the spec's FBX.
  A final run in Unreal passed: reimport, rules check 30/30, verify 8/8.
- **Findings:**
  - imported actors take their mesh's collision (`bUseDefaultCollision`), so collision rules belong on meshes and must be re-applied after reimports;
  - the template characters are wider than Door 7 (TOUR-001, S12);
  - door leaves have no collision (D019, provisional).
- **Backlog:** added IMPORT-001 (checkout dialogs) and IMPORT-002 (Normals review). PIPE-001 is done with exceptions.
- Archived the Unreal project again (`unreal/archives.json`).

## 2026-11-02 — plan S02: Unreal project baseline

- Moved the owner's Unreal project from the repository root to `unreal/ModelVIII/` (D013), with the editor closed.
  - The First Person pack is added, and `/Game/House/{Maps, Architecture, Materials, Textures, Fixtures, Staging, Lighting, Cinematics}` is created.
  - `pipe001_verify.py` passes 6/6 from the new place (`evidence/unreal/2026-11-02-s02-pipe001-verify-after-move.json`).
- Committed the `.uproject` and `Config/`. `.gitignore` now ignores Unreal `Content/`, `.uasset` and `.umap`, and `scripts/update_manifest.py` skips them.
- Config changes:
  - Lumen set explicitly to software ray tracing (D008);
  - the Android file server off, with an empty security token so none is committed.
- Added `scripts/archive_unreal.py` (archive, verify, restore, status) and its tests, `scripts/test_archive_unreal.py`, which now run in CI.
  - The first iCloud Drive archive is recorded in `unreal/archives.json`.
  - A restore test rebuilt an identical file tree (empty folders are not archived).
- Added docs/UNREAL_PROJECT.md: location, fixed settings, content layout, archive and restore. Auto exposure stays on until S09, recorded there with the reason.

## 2026-11-02 — plan S07b: Unreal-side format test; D018 confirmed

- Added `scripts/unreal/s07b_format_test.py`, run in the editor's Output Log. In scratch levels under `/Game/Tests/S07b`, it imports the 92-mesh test export three ways:
  - FBX with the default scene pipelines;
  - FBX with the "Preserve Editor Changed Properties" reimport strategy;
  - USD.

  It then makes six Unreal-side edits, each paired with a known Blender change, reimports after the Blender edits and records the results in `evidence/v3/unreal-format-test.json`. It refuses to run while another level has unsaved changes.
- `scripts/format_test.py` and `scripts/run_format_test.py` gained `--edit`, which applies the Blender edits in memory (two walls moved 10 cm, one wall's mesh raised 5 cm) into `work/format-test/edited/`. Both now write `source-objects.json` and `edits.json` beside the exports.
- Confirmed D018 with conditions for S08:
  - FBX per collection through Interchange scene import;
  - the "Preserve Editor Changed Properties" reimport strategy;
  - reimport through the SceneImport asset;
  - evaluated meshes exported under their object names;
  - collision added.

  USD lost on actor structure (one actor for everything), names and the extra assets its reimport creates. The USD Importer plugin was enabled for the test with the owner's approval, then disabled again.

## 2026-11-01 — PR #1–#9 merged; plan S07a: export-ready v3.1

- At the owner's request, merged PR #1–#9 into main in order. Each was CI-green, merged with a merge commit and had its branch kept.
- Added the export stage `python3 scripts/run_build_v3.py --stage export` (`scripts/prepare_export.py`), which builds `assets/models/Modelo-VIII-reviewed-v3.1.blend` from v3:
  - 391 mesh-data names now match their objects;
  - 595 meshes have 1 m-scale UVs, and none is without UVs;
  - normals are consistent, and 2 empty meshes were removed.

  project.json now points at v3.1. Audits are unchanged from v3 (room 169/1/1, master 25/25).
- Added `exports/material-map.json` (planned Unreal materials, proposed) and the Blender-side FBX/USD test (`scripts/run_format_test.py`).
- Recorded D018, provisional: FBX per collection, with modifiers applied under the original mesh names. The Unreal-side check is S07b.
- Split S07 into S07a (done) and S07b.

## 2026-11-01 — plan S06b: engineer-sheet elements in v3

- Added `scripts/place_elements.py`, called by the v3 build. It places the 169 elements of `evidence/v3/element-positions.json` in `assets/models/Modelo-VIII-reviewed-v3.blend` as generic housings, each on the wall, ceiling, floor or roof surface found from the model's geometry:
  - 29 light fixtures, 29 switches, 37 receptacles, 3 special outlets, 5 smoke detectors and 12 low-voltage outlets;
  - the meter socket, load centre and junction boxes;
  - 6 A/C heads and 6 roof units;
  - 9 roof drains and 8 splash blocks;
  - the hose bibs, cleanouts, water meter and valve box, roof vents and water heater;
  - a `proposed` solar water heater (RFI-010).

  Heights the sheets do not give are labelled `proposed`. Roof items stand wholly on the roof finish, clear of each other, and side-by-side devices are ganged.
- Added F-23, found while placing: the porch canopy that A-2 drains (drain A2-015) was missing, so E-1's porch light had no ceiling. It is added at 8'-1"–9'-7" per A-3.
- Added EP-01 to the room audit, and PR-20 for the canopy. EP-01 checks every element within ±5 cm of its table row (wall items along their wall), within 0.9 m overall and with unique IDs.
- Results: room audit of v3 169 ok / 1 wrong (ST-02, RFI-003) / 1 missing (PR-09, appliance models, S16) over 171 checks; v2 gives 123 / 27 / 21. Master audit 25/25. Previews and review scenes rebuilt.

## 2026-11-01 — plan S06a: v3 master with the architectural corrections

- Added `assets/models/Modelo-VIII-reviewed-v3.blend`, built from the unchanged v2 master by the new `scripts/run_build_v3.py` and `scripts/build_v3.py`. project.json now points at v3.
- Fixed F-01…F-06 and F-14…F-21, plus F-22, found while fixing: the bedroom 1 door sat sideways in a gap in the central partition.
- The changes:
  - **Walls and floors:**
    - the kitchen return wall (4");
    - the storage-closet walls and door 4;
    - the carport piers (10") and the grade (−0'-8");
    - the master-bedroom partition (3" back);
    - 6" parapets inside the roof outline;
    - the front slab edge raised to S-2's upturned curb.
  - **Kitchen:**
    - the right run (counter, tall cabinet, refrigerator space);
    - wall cabinets, bulkheads and backsplash.
  - **Fixtures:**
    - the shared-bath WC, laundry sink and master vanity;
    - a mirror and the laundry shelf.
  - **Openings:**
    - window G (1" lower);
    - the central partition extended;
    - the bedroom 1 door turned into its opening;
    - the bedroom 2 and master WC doors added.
- Results: room audit of v3 156 ok / 1 wrong / 12 missing, against v2's 123 / 27 / 19 on 169 checks (UF-54…UF-56 added), with no regressions. Master audit of v3 25/25. Reports are `evidence/v3/room-audit-v3.json`, `evidence/v3/master-audit.json` and `evidence/v3/build-v3-record.json`.
- Rebuilt the clipped review scenes and added the v3 floor previews. Purged 1,510 data blocks that v2 carried unused. Split plan S06 into S06a (done) and S06b (the engineer-sheet elements). The v2 tour file is marked stale.

## 2026-11-01 — plan S05b: room audit part b and engineer-sheet positions

- Extended `evidence/v3/room-expectations.json` from 117 to 166 checks. The new checks cover:
  - the master bedroom depth;
  - the A-5 kitchen, bathroom and laundry dimensions and heights;
  - the A-3 window heads and sills;
  - the S-2 front slab edge and the carport opening;
  - the A-2 parapets.

  `scripts/room_audit.py` can now measure object centres and accepts a per-check tolerance.
- Re-ran the audit on the unchanged v2 master: 123 ok, 24 wrong, 19 missing; the part a results are unchanged. Report in `evidence/v3/room-audit-v2.json`; findings F-14…F-21 appended to docs/ACCURACY_FINDINGS.md.
- Added `evidence/v3/element-positions.json`: 169 visible E/P/M and roof-drainage elements with model positions, rooms, mounts and per-room counts, for S06. It is made by two new scripts:
  - `scripts/extract_pdf_vectors.swift` (page vectors via macOS CoreGraphics, with page rotation);
  - `scripts/tabulate_sheet_elements.py` (checks each plan still registers on A-1, then detects the symbols).
- Compared the side facades with the A-3 corner options (both match). Added RFI-012 (A/C units against circuits) and RFI-013 (kitchen–stair wall), and extended RFI-003, RFI-005 and RFI-010. Updated the drawing register, backlog, validation notes and plan tracker. No model changed.

## 2026-11-01 — plan S05 part a: room-by-room accuracy audit

- Added `scripts/room_audit.py` with its launcher `scripts/run_room_audit.py`, a read-only Blender check of model faces, extents, levels and element presence. 117 drawing-sourced checks live in `evidence/v3/room-expectations.json`.
- Added `scripts/render_pdf_region.swift` for high-resolution sheet crops, using macOS PDFKit.
- Results on the unchanged v2 master: 95 ok, 8 wrong, 14 missing. Report in `evidence/v3/room-audit-v2.json`; findings F-01…F-13 in docs/ACCURACY_FINDINGS.md.
  - Wrong: the kitchen return wall and the storage closet / carport right bay, both confirmed against the A-1 vectors; the pier depth; the display grade.
  - Missing: two door leaves, the water heater, and the E/P/M and roof-drain elements.
- Added RFI-011 (door counts) and ACC-001 to the backlog. Split the plan's S05, inserting S05b for detail-sheet checks; documented the room audit in VALIDATION.md. No model changed.

## 2026-11-01 — plan S04: drawing register and RFI list

- Added docs/DRAWING_REGISTER.md, covering all 19 PDF pages: sheet ID, title, discipline, scale, what each controls, use so far, the visible E/P/S/M elements, and the A-6 finish schedule.
- Added docs/RFI.md, with ten RFIs for the architect and four owner questions, each with a stated provisional default. Topics:
  - doors and stair (quantified);
  - the area-conversion error;
  - corner-option side facades;
  - the carport door or motor;
  - light-fixture types;
  - facade tile and finish products;
  - roof equipment;
  - A/C units, the site, N.I.C. appliances and the finish source.
- Added `scripts/render_pdf_pages.swift`, which renders pages and extracts text with macOS's built-in PDFKit, so nothing is downloaded.
- Recorded D016, which clarifies that D012's "tile-selection sheet" is in fact the A-6 finish schedule plus the A-3 facade-tile note. Recorded the owner's answers as D017: A/C units modelled as generic; generic Puerto Rico site; N.I.C. appliances shown as staging; finish schedule followed. Updated MODEL_REFERENCE, BACKLOG, the plan tracker, STATUS and HANDOFF. No model, export or Unreal content changed.

## 2026-11-01 — plan S01: tool vetting and installation

- Reviewed and installed least-privilege tooling (D015):
  - **Epic plugin:** Epic's `unreal-engine-skills-for-claude-code` plugin v3.1.1, local scope; the installed files match the reviewed commit.
  - **Unreal MCP:** the engine's `ModelContextProtocol` with `EditorToolset` only, auto-starting on 127.0.0.1:8100 (port 8000 is Docker's).
  - **Smoke test:** an MCP read of the PIPE-001 level matched its import report.
- Hardened the Blender MCP already in use: pinned to `mcp-for-blender@2.2.6` and turned off its anonymous usage telemetry.
- Added `scripts/scan_quarantine.py`, an offline scanner for quarantined tools and downloads, and documented it in VALIDATION.md. Snyk agent-scan was not adopted because it uploads skill and tool text.
- Recorded verdicts in the TOOLING_SECURITY.md register and evidence in `evidence/tooling/`, and added MCP safety rules to BLENDER_TO_UNREAL.md. No model, export or Unreal content changed.

## 2026-11-01 — plan S00: owner scope decisions

- Recorded the owner's answers as D010–D014:
  - **Deliverables:** a cinematic video (1080p, about 90 s, music only), an in-editor walkthrough and stills.
  - **Accuracy scope:** visible light fixtures, plumbing and structure from the E/P/S sheets.
  - **Finishes:** the tile-selection sheet plus `proposed` finishes.
  - **Site:** illustrative.
  - **Storage:** Git for config and scripts, Unreal content in dated iCloud Drive archives (resolves STORE-001).
  - **Unreal project:** moves to unreal/ModelVIII with the First Person pack.
  - **Budget:** free/CC0 only.
  - **Tools:** S01 tools approved for vetting and install.
- Updated the plan tracker (S00 done), backlog (STORE-001, FIN-001, SITE-001, PLAN-001, TOUR-002) and the tool register. No model, export or Unreal content changed.

## 2026-11-01 — full-house build plan and tool security gate

- Added docs/build-plan/: a 21-session plan (S00–S20) in five phases, taking the whole house from the Blender master to a realistic, cinematic, 1:1 Unreal presentation:
  - foundations;
  - plan accuracy, including the engineers' S/E/P sheets;
  - full import;
  - realism;
  - walkthrough and cinematics.
  Each session has a cold-start brief, tasks, outputs, verification, exit criteria and owner gates.
- Added docs/TOOLING_SECURITY.md: review, quarantine, scan and register steps required before any skill, plugin, MCP server, add-on, tool or downloaded asset is used. Epic's official Unreal plugin for Claude Code is pre-reviewed; nothing was installed.
- Recorded D009, plus pointers in AGENTS.md, STATUS, HANDOFF, BACKLOG and README. No model, export or Unreal content changed.

## 2026-11-01 — PIPE-001 first Unreal import

- Added Unreal Editor Python scripts (`scripts/unreal/pipe001_import.py`, `pipe001_verify.py`) that import the powder room FBX into a new test level with Interchange and compare every mesh against the Blender export record.
- UE 5.8.4: 6 of 6 checks passed. 30 meshes match their Blender bounds with Y negated, cube 100 cm, slab 767.08 cm, powder toilet faces Unreal −Y. Report: `exports/pipe001-powder-room/unreal-import-check.json`.
- Recorded the macOS prerequisite (Xcode 26.1.1 plus Metal toolchain, even for Blueprint projects), the name mapping, unstable mesh asset names and the glass-on-Nanite warning. Reimport, collision and visual review are still pending; no Unreal content is committed.

## 2026-10-30 — PIPE-001 Blender-side FBX export

- Added a spec-driven, non-saving FBX export (`scripts/run_fbx_export.py`, `scripts/fbx_export.py`) that converts curve fixtures to mesh in memory, adds a 1 m reference and re-reads the written FBX.
- Exported the ground-floor powder room, ground slab and 1 m cube to `exports/pipe001-powder-room/` with a full export record. 10 checks passed: 100 cm unit factor, cube = 100 cm, all objects present, 30 meshes round-trip within 1 mm, master unchanged.
- No Unreal import yet; no geometry or model file changed.

## 2026-10-30 — publication verification

- Published the initial project and verified private visibility and matching local/remote main commits.
- Recorded the account's branch-protection limitation: CI checks and PR update rules exist, but a server-enforced merge gate is unavailable under the currently observed private-repository capability.
- Added remote verification commands so the next agent can check the current head and its CI result. No model files changed.

## 2026-10-30 — repository bootstrap

- Collected original drawings, editable reviewed v2 house, staged tour, video and previews into a private, portable repository layout.
- Preserved v1 outputs, original authoring snippets and drawing-review evidence with explicit historical labels.
- Added shared agent rules, provider entry files, current status, handoff, decision history, backlog, technical guides, source rights and contribution templates.
- Added standard-library repository checks, asset checksums and a non-mutating Blender audit entry point. GitHub Actions runs repository and PR handoff checks; Blender/Unreal visual review remains a separate step.
- Documented that Unreal setup/import/reimport is still pending. No geometry or visual design was intentionally changed during repository bootstrap.

## 2026-10-29 — reviewed model v2 (prior work)

- Corrected powder and primary toilet orientation; retained shared-bath direction and adjusted placement.
- Added bidet, second primary basin and laundry utility sink; corrected vanities, shower extents and kitchen sink/cooktop details.
- Rechecked slab levels, width and window module counts; regenerated affected floor previews and walkthrough shots.
- Retained door, stair, glazing, area and site-data questions. See archive/review-notes/revision-2-audit.md and evidence/v2/.

## 2026-10-29 — first house and marketing concept (prior work)

- Built a two-storey, four-bedroom, 2.5-bath visualization from the owner-confirmed plans.
- Added editable architectural systems, floor cutaways and a separate staged presentation scene.
- Produced a 60-second 720p concept tour with original synthesized music and room labels. Source frames were rendered at 6 fps and interpolated to 24 fps; this is not native 24 fps footage.

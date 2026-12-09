# Session: S19 step 1, the final film survey

## Identity

- Date/time/timezone: 2026-12-09 from about 12:00 AST (UTC−4); the survey from about 16:20.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Shell, Git, Python 3 and Swift (macOS PDFKit, to draw two
  crops of the drawings). Blender and Unreal were not opened, and no asset was changed.
- Human request and authorized scope: "Ok we are now on S19. Please review the github repository for steps of S19 and
  write yourself a prompt for it and tell me what we are doing. I am also curious about the side wall of the garage
  next to the entrance. Is there supposed to be the large opening there?", then "Start S19". So: the S19 start prompt
  (below), the answer about the carport's side, and step 1 only, a read-only survey in the pattern of S17's and S18's
  step 1, ending in a proposed step list for the owner's approval. Nothing past step 1 before the owner answers.
- Branch and starting commit: `agent/claude-s19-film-2026-12-09` from `main` at `89c6add` (PR #28's merge), in the
  worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad`.
- Files/claims owned: none. No binary was edited, so no claim was taken (WORK_IN_PROGRESS.md is empty).

## Changes

- Wrote this survey with the S19 start prompt. Added RFI-020 (the carport's open side now that it has a garage door)
  to docs/RFI.md, with two crops of the drawings in `evidence/v3/s19-survey/`. Updated STATUS.md, HANDOFF.md,
  CHANGELOG.md, BACKLOG.md (TOUR-002 in progress), the build-plan tracker (S19 in progress) and project.json's
  `next_milestone`. No script, model, Unreal content, look or staging changed.
- Ran `python3 scripts/make_score.py` so the owner can hear the film's music: it wrote the ignored
  `work/s18-music/score-s18.wav` (91.0 s, −24.8 dBFS), byte for byte the file S18 made (SHA-256 `499b7d5e…`), so the
  script is repeatable.

### The S19 start prompt

> Start S19, Sequencer and Movie Render Queue production (TOUR-002), in docs/build-plan/phase-4-cinematic.md. Read
> AGENTS.md, README.md, docs/STATUS.md, docs/HANDOFF.md, docs/DECISIONS.md (D061–D064 above all) and docs/BACKLOG.md
> first, then docs/CINEMATIC_PLAN.md, `unreal/cinematics/s18_shots.json` and `scripts/unreal/render_s18.py`. S18 is
> done and merged (PR #28, `main` at `89c6add`), so S19's dependency is met. Work on a new branch from `main`.
>
> The goal: the approved 14-shot, 91-second golden-hour film (D062–D064) rendered at 1920 × 1080, 30 fps, with the
> score, the opening title and the end card, decoded and checked frame by frame, then the owner's cut review (the
> plan's gate). The cameras do not move unless the owner asks (D064).
>
> Step 1 is read-only, as S12–S18 began. Survey and write down: the pre-render items D064 names (LOOK-007, the bedside
> lamps lit with a glowing shade, not just a light; LOOK-006, the bath vanity handles' fringe; LOOK-003, the faint band,
> rechecked at full size); the owner's open choices (the title's place line, the score, the carport's open left side);
> what the render needs (a `final` route in `render_s18.py`, whose `PRESETS` holds only `storyboard`; a test pass at
> 1080p; per-shot jobs or one master sequence; the 11 stills; time per frame and memory on the 16 GB Mac; frames to
> `work/`, never Git, finished files in iCloud per STORE-001); what the assembly needs (`scripts/encode_clip.swift`
> has no audio, titles, fades or joining of shots); and the validation (a full decode,
> `evidence/v3/video-validation.json`, a contact sheet, every shot reviewed). Then propose a short step list with
> defaults, in plain words with a table, for the owner's approval.
>
> The carport's open left side: A-1 draws a 9'-0" gap in the carport's left wall and A-3's left elevation marks it
> "OPEN"; the model matches. The drawings show an open carport, and the glass garage door was added later (D022), so
> the door does not close the garage. Record it as an RFI and ask the owner, before the final render, whether to keep
> the gap or close it.
>
> Write the session record, update STATUS, HANDOFF, CHANGELOG, BACKLOG and the plan's tracker, run
> `python3 scripts/check_project.py`, open a draft PR, and ask the owner to approve the list. Do not open Unreal,
> claim the project, render or download anything before that approval. Unreal work later: claim it; launch with
> `-EnablePlugins=MovieRenderPipeline`; open `L_House` first (Unreal opened by path starts in the starter level); run
> `lighting_place.py --look golden-hour`; hide the scale cube; review each new script before the owner runs one `py`
> line at a time, with the full line in the closing message; back up with Unreal closed (`archive_unreal.py`,
> `--milestone` at the end, then `--prune`); `verify_house.py` needs `--allow "Staging" "Lighting" "Render" "Film"`.

## Where the project stood

- `main` = `89c6add`: S00–S18 are done and merged. The storyboard of 14 golden-hour shots was approved on 2026-12-08
  (D064); its milestone backup is `ModelVIII-20261208T163559Z.zip`. Unreal is closed. No claim is held.
- S19 depends on S18 only: done.

## What S19 must produce (from the plan)

From `docs/build-plan/phase-4-cinematic.md` (S19, size L, owner gate: cut review):

| Plan item | What it means here |
| --- | --- |
| Goal | The final film at the approved spec, decoded and checked frame by frame |
| Task 1 | One master level sequence with a shot track per shot; cine cameras with real lenses, slow moves and focus set by hand. The 14 cameras and per-shot sequences already exist from S18 (418/418 checks) |
| Task 2 | A test render of every shot at 1080p with fewer samples; fix flicker, ghosting and exposure |
| Task 3 | The final render to `work/` (never Git); the settings and time per frame recorded; encoded to the delivery format; music and title cards added |
| Task 4 | Decode the whole file; record duration, size, codec, frame rate and audio; a contact sheet with one frame per shot; every shot reviewed against the checklist |
| Task 5 | The owner's cut review; changes recorded; ideally one round |
| Outputs | The film (stored per STORE-001; a small proxy may go in Git), a render settings record, `evidence/v3/video-validation.json`, the contact sheet |
| Exit | TOUR-002 done |

Also due in S19, from earlier decisions: the 11 stills (CINEMATIC_PLAN.md, D062), the bedside lamps lit (D062, LOOK-007),
LOOK-006 fixed before the renders (D061) and LOOK-003 rechecked at full size (D064).

## The carport's side opening (the owner's question)

The owner asked whether the large opening in the carport's side wall, next to the entrance, is meant to be there.

| Source | What it shows | Picture |
| --- | --- | --- |
| A-1, first floor plan (PDF page 2) | The carport's left wall is solid for 6'-0" beside the porch, then a dashed line with no wall for **9'-0"**, then the front pier (4'-2" plus the 10" column, 5'-0" in all). The carport is 20'-0" × 21'-0" | [A-1 crop](../../evidence/v3/s19-survey/A1-carport-left-side-crop.jpg) |
| A-3, left corner option (PDF page 4) | The same gap drawn as a crossed panel labelled **"OPEN"**, 8'-1" high, under the band at the porch | [A-3 crop](../../evidence/v3/s19-survey/A3-left-option-carport-crop.jpg) |
| T-1, the developer's rendering (PDF page 1) | Seen from the other (right) front corner, so this side does not show | — |
| The model (v3.1, `exports/house-v3.1/01-gf-shell/export-record.json`) | `Carport left front pier \| wall` x 1.268–1.420 m, y 0–1.524 m; `Porch return \| wall` from y 4.267 m; nothing between, 2.743 m (9'-0") wide and 2.438 m (8'-0") high to the slab | [S13's left still](../../evidence/unreal/2026-11-18-s13-stills/left.jpg) |

- **Verdict:** the opening is drawn on purpose, and the model matches A-1 (`verified against source`). Its height is
  8'-0" in the model against A-3's 8'-1", the same 1" family as RFI-003's front heights. S13's survey had noted it
  (ACCURACY_FINDINGS.md, "The carport's left side").
- **Why it is there:** the drawings show an open carport (A-1 labels it "CARPORT"); the gap joins it to the covered
  walk under the upper floor that leads to the porch and Door 1, so one can walk from the car to the front door under
  cover.
- **The conflict:** the owner later chose a glass sectional garage door across the front (D022, after T-1 and A-3's
  front elevation). With the door down, the 9'-0" side gap still leaves the carport open to the walk, so the door
  does not close or secure the garage. No sheet resolves this; it is recorded as **RFI-020**.
- **What changes if it is closed:** a 6" wall in the gap, plastered outside like the house (a Blender change through
  UPDATE_RUNBOOK.md and the room audit, group 01 reimported, the 29 neighbours' copies checked, the hose bib and the
  wall light E1-037 on the pier unchanged). The walk to the porch is outside the carport, so the front door stays
  reachable. Shot 3 (the porch walk) sees this side, so its storyboard frames would be redrawn for the owner. If it
  is kept, nothing changes.
- **Default until answered:** keep the gap as drawn.

## Before the final render

| Item | What it is | Where things stand | Proposed handling |
| --- | --- | --- | --- |
| LOOK-007, bedside lamps | Eight table lamps and a desk lamp (`unreal/staging/staging.json`), unlit. Each table lamp is a black foot and stem with a white drum shade 0.30 m across, open top and bottom (`staging_furniture.table_lamp`); the desk lamp's shade is black metal | The film's look has every light on (D062). At EV 10 a 450-lumen lamp adds about 20–140 lux by the bed against about 2,200 lux for mid-grey, so a light alone barely shows; a glowing shade does (S18 step 3) | A warm light inside each shade, placed from data by `lighting_place.py` in every look with the lights on, and a glowing shade material. The shade shares "Staging cotton" with the bedding and towels, but on the lamp's own mesh that slot is the shade alone, so only the lamps change. Before-and-after pictures of the master bedroom and bedroom 1 |
| LOOK-006, bath handles | The vanities' bar handles show a yellow-green fringe at roughness 0.3 (Lumen's traced reflections stop at 0.4) | Three objects use `Cabinet hardware`: `Primary vanity v2 \| handles`, `GF powder vanity \| handles`, `UF shared vanity v2 \| handles` (export records, group 09). The satin variant `MI_Metal_CabinetHardware_Appliance` (0.5) fixed the same fault on the appliances (D054) | Data only: an `object_overrides` row giving the three the satin variant, then `lookdev_assign.py --apply` and `--check`. The kitchen's handles keep 0.3. Before-and-after pictures of the master and half baths |
| LOOK-003, the band | A faint step at picture rows 216 and 864 of 1,080 in editor pictures | Not seen in the storyboard frames at 960 × 540 (S18 step 3), where a one-pixel step would be halved | Measured again in the first full-size frames; if it shows, fixed before the final render |
| The carport's side | RFI-020 (above) | Drawn open; the model matches | The owner's choice; default: keep as drawn |
| The title's place line | "Santa Isabel, Puerto Rico" or the neighbourhood's name (CINEMATIC_PLAN.md) | Not yet chosen | Default: "Santa Isabel, Puerto Rico" |
| The music | `scripts/make_score.py`'s lengthened score, 91.0 s, about −25 dBFS | Made in S18; not yet approved by the owner | The owner listens to `work/s18-music/score-s18.wav`; default: use it as is |

## What the render needs

| Item | What is there | What S19 adds |
| --- | --- | --- |
| Cameras and sequences | 14 `Film <shot>` cine cameras and one level sequence per shot in `L_House_Cinematics` and `/Game/House/Cinematics/S18`, 30 fps, linear keys (the last shot eased), checked 418/418 (S18) | Nothing, unless the owner moves a shot (D064) |
| Render script | `scripts/unreal/render_s18.py`: `--render storyboard` makes one-frame Movie Render Queue jobs at 960 × 540, hides the scale cube, checks the frames and writes a report. `PRESETS = ("storyboard",)` | Whole-shot jobs at 1920 × 1080 (every frame of a shot, numbered from the sequence's frames), the frame check for a whole range, and a stills mode (each listed shot's middle frame) |
| Settings | `s18_shots.json` already holds `final`, S11's approved settings: 16 passes spread over each frame for a move (no TSR), 64 for a still, 64 and 120 warm-up renders, cinematic quality, LOD 0, textures fully loaded | A `draft` setting for the test pass: one TSR pass a frame at full size |
| Master sequence (plan task 1) | None: one level sequence per shot | **Proposed: no master sequence.** Movie Render Queue on this Mac writes no video (the reason `encode_clip.swift` exists), so the film is joined outside Unreal anyway; per-shot jobs mean a failed or changed shot is rendered again alone. Recorded as a change to task 1 if the owner agrees |
| Time | Storyboard: about 2 s a one-frame job at 960 × 540, most of it each job's warm-up. S11's final moving clip: 2.9 s a frame (inside, `day`, lights off). With every light on the house draws about 1.7 times slower (PERF-001) | Estimates, to be measured on one shot first: the draft pass about 15–45 minutes for 2,580 frames; the final pass about 2–4 hours (overnight is fine); the 11 stills about 10 minutes |
| Disk | 99 GB free on the Mac's disk today | A 1080p PNG frame is about 3–6 MB, so about 8–15 GB a pass. Frames stay in ignored `work/` |
| Memory | 16 GB; the editor used about 11 GB with the staging (S16 step 6) | Per-shot jobs keep a crash to one shot; memory noted during the first final shot |
| Light | The golden-hour look placed (D062), the scale cube hidden per render (the script does it) | The lamps (LOOK-007) placed in it before rendering |

## What the assembly needs

`scripts/encode_clip.swift` (macOS AVFoundation, no FFmpeg, no download) writes an H.264 MP4 from one folder of
numbered PNG frames, decodes every frame back, and can make a contact sheet and a JSON report. It does not read audio,
join several shots, fade, or draw text. The film needs all of these, so S19 adds a sibling script (proposed name
`scripts/assemble_film.swift`, the same tools) that:

- reads the 14 shots' frame folders in the film's order from `s18_shots.json`;
- fades in from black over the first second (CINEMATIC_PLAN.md);
- draws the opening title over shot 1 from 1.5 s for 4 s, fading in and out (white text in a font that comes with
  macOS, such as Avenir Next; no download);
- adds the 5 s end card (white on black, fading in and out) with its seven lines from the data file;
- writes H.264 1920 × 1080 at 30 fps with the score as AAC stereo audio;
- decodes every video frame and the audio back and fails unless the frame count (2,730), size, frame rate and both
  durations (91.0 s) match;
- writes the contact sheet (one frame from the middle of each shot, the title and the card) and a JSON report.

It is tested offline first on small made-up frames, and code-reviewed before use.

## Validation needed (docs/VALIDATION.md and the plan)

- Decode the whole file (the script above, the substitute for FFmpeg's full decode, as in S11 and S17).
- Record duration, size, codec, frame rate and audio in `evidence/v3/video-validation.json`.
- A contact sheet, one frame per shot.
- Look at every shot moving, against the checklist: flicker, ghosting, exposure, light leaks, the LOOK-003 band, the
  bedside lamps, no mirror facing the camera, the scale cube hidden, the neighbours kept distant, the title and card
  spelled right.
- Storage (STORE-001): the full film in iCloud Drive `Modelo VIII Unreal archives/renders/<date>-s19/` beside S17's
  capture, a small proxy in `evidence/` if its size allows, the frames kept in `work/` until the owner approves.

## Proposed step list (for the owner's approval)

Defaults are in bold; each is the owner's choice.

1. **This survey** (done).
2. **The fixes before filming**, in Unreal (claim the project first): **the bath handles' satin finish (LOOK-006)**;
   **the bedside lamps lit with glowing shades in every lights-on look (LOOK-007)**; and the carport's side only if
   the owner chooses to close it (**default: keep it open as drawn**, RFI-020 asked of the architect). The scripts are
   reviewed before the owner runs them; before-and-after pictures for the owner's approval.
3. **The render and assembly scripts, offline:** `render_s18.py` gains the full-size draft, final and stills modes;
   `assemble_film.swift` joins the shots with the title, end card and music. Tested on made-up frames and
   code-reviewed. No Unreal.
4. **A draft cut**: every shot rendered at 1920 × 1080 with the quick setting, joined with the music, title and card.
   The owner watches the whole draft film and asks for changes (timing, title, music) before the slow render; the
   full-size frames are checked for flicker, ghosting, exposure and the LOOK-003 band.
5. **The final render**: one shot first to measure the time a frame and memory, then all 14 shots with the `final`
   setting (likely overnight), then the 11 stills.
6. **The final film**: joined and fully decoded; `video-validation.json`, the contact sheet, every shot reviewed; the
   film copied to iCloud and a small proxy in Git.
7. **The owner's approval of the film** (the plan's gate): recorded as a decision; TOUR-002 and S19 done; a milestone
   backup with Unreal closed and the claim released. The PR stays a draft until the owner asks to merge.

The other defaults: the title's place line **"Santa Isabel, Puerto Rico"**; the music **as made** (listen first);
**no master sequence**, per-shot render jobs (above); delivery as **an MP4, H.264 1920 × 1080 at 30 fps with AAC
stereo**.

Order change from the plan, for the owner to accept: the plan reviews the cut after the final render; this list puts a
draft cut in front of the owner first (step 4), so any change of timing, title or music costs a quick draft, not a
second multi-hour render. The final film still goes to the owner for approval (step 7).

## Evidence

- Read: `docs/build-plan/README.md` (S19's row), `docs/build-plan/phase-4-cinematic.md` (S19), D010, D022, D054,
  D061–D064, `docs/CINEMATIC_PLAN.md`, `docs/BACKLOG.md` (LOOK-003, LOOK-006, LOOK-007, PERF-001, TOUR-002),
  `docs/RFI.md` (RFI-003, RFI-006, RFI-014), `docs/ACCURACY_FINDINGS.md` (S13 survey), `docs/VALIDATION.md`, the S18
  survey and step 3 records.
- `unreal/cinematics/s18_shots.json` (presets, cards, music, stills), `scripts/unreal/render_s18.py` (its modes and
  job building), `scripts/encode_clip.swift` (its header), `scripts/make_score.py`, `unreal/staging/staging.json` (the
  nine lamps), `scripts/staging_furniture.py` (the lamp models), `unreal/lighting/lighting.json` (looks and fixture
  types), `unreal/lookdev/materials.json` (the hardware instances and overrides), the house export records (the
  carport's walls and the objects on `Cabinet hardware`).
- The drawings' crops, made with `swift scripts/render_pdf_region.swift "assets/plans/Modelo VIII PDF - Santa
  Isabel.pdf" 2 529 491 1058 913 3 <out>` (A-1) and `... 4 960 120 1440 520 3 <out>` (A-3), saved as JPEG in
  `evidence/v3/s19-survey/`. All 19 pages were also drawn to the scratch folder (`render_pdf_pages.swift`) to read
  T-1, A-1 and A-3.
- `df -h /`: 99 GB free.

## Validation

- `python3 scripts/update_manifest.py` registered the two crops (773 files); `python3 scripts/check_project.py`: PASS
  (repository files, asset hashes, Python syntax, document links). The change check with `--base origin/main --head
  HEAD` was run after committing.
- Not run: Blender, Unreal, any render. The render times above are estimates from S11 and S18 until step 5 measures
  one shot.

## Open questions

- RFI-020 (new): the carport's open side with the garage door; the owner's choice for the film.
- RFI-014 (the garage door's size and header) and RFI-003 (the front heights) stay open.
- Whether Movie Render Queue's full-size frames show the LOOK-003 band, and the final render's time a frame with every
  light on: measured in steps 4 and 5.
- The title's place line and the music: the owner's choice.

## Next action

The owner approves the step list (or changes a default) and answers the carport question (keep or close). Then step 2,
the fixes before filming, starting with the bath handles (data only) and the bedside lamps. No claim is held; Unreal
stays closed until step 2 begins.

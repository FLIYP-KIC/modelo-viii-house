# Session: S18 step 1, the shot list and storyboard survey

## Identity

- Date/time/timezone: 2026-12-07 from about 17:30 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), started by the session that closed S17. Shell, Git and Python
  3 only; Blender and Unreal were not opened, and no asset was changed.
- Human request and authorized scope: start plan session S18, the shot list and storyboard, and do step 1 only, a
  read-only survey in the pattern of S17's step 1: what S18 must produce, what already exists to build on, which rooms
  and views are worth showing, the open issues that could show on camera, and a proposed step list with defaults
  ending at the owner's storyboard approval. Nothing past step 1 before the owner answers.
- Branch and starting commit: `agent/claude-s18-storyboard-2026-12-07` from `main` at `956195b` (PR #27's merge), in
  the worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Files/claims owned: none. No binary was edited, so no claim was taken (WORK_IN_PROGRESS.md is empty).

## Changes

- Wrote this survey. Updated STATUS.md, HANDOFF.md, CHANGELOG.md and the build-plan tracker (S18 in progress). No
  script, model, Unreal content, look or staging changed.

## Where the project stood

- `main` = `956195b`: S00–S17 are done and merged. S17's walkthrough was approved on 2026-12-07 (D060); its milestone
  backup is `ModelVIII-20261207T203726Z.zip`. Unreal is closed. No claim is held.
- S18 depends on S14 (lighting, D044), S15 (site, D048–D049) and S16 (staging, D057): all done.

## What S18 must produce (from the plan)

From `docs/build-plan/phase-4-cinematic.md` and the plan tracker (S18, size S, owner gate: storyboard approval):

| Plan item | What it means here |
| --- | --- |
| Goal | An approved plan for the film before any expensive rendering (S19 renders it) |
| `docs/CINEMATIC_PLAN.md` | Total length; a shot list (number, room, purpose, lens in mm, camera move, duration, time of day, key light); transitions; the music plan (D010: music only, no voice); title cards with the honesty labels |
| Storyboard | One grey-shaded or quick-lit frame per shot, at low resolution |
| Owner review | Present it, record the approval and any changes |
| Verification | Every shot maps to a finished, checklist-passed area |
| Exit | The owner approves the storyboard |

Also due here, from the scope decisions:

- **Length and size (D010):** about 90 s at 1080p. **Frame rate: 24 or 30 fps, to be chosen in S18.**
- **Stills (D010):** the owner set no count; the default, four exterior views plus one per main room, is to be
  confirmed with the storyboard in S18.
- **Realism brief:** human eye height, restrained wide lenses, slow deliberate moves, a fixed exposure, modest depth
  of field.

## What already exists to build on

| Item | What is there | Source | State |
| --- | --- | --- | --- |
| Render route | Movie Render Queue, started per editor session with `-EnablePlugins=MovieRenderPipeline` (the project file is unchanged); cine cameras and one level sequence per shot in the sub-level `L_House_Cinematics` and `/Game/House/Cinematics/S11`; 8-bit PNG frames into `work/`; `scripts/encode_clip.swift` makes the MP4 with macOS AVFoundation and decodes every frame back (FFmpeg is not installed) | D031, `render_s11.py`, `encode_clip.swift` | proven in S11 |
| Shot data and maths | `unreal/cinematics/s11_renders.json`: a full-frame 16:9 filmback (36 × 20.25 mm, so lenses mean what they do on a real camera), 24 fps, 1920 × 1080, three shots (a 20 mm wide still, a 50 mm close still, a 12 s 24 mm eased move), `draft` and `final` presets, and limits: 0.2 m clearance, eyes 1.0–1.7 m, under 0.35 m/s and 12°/s. `scripts/render_shots.py` (standard library) does the camera maths and checks clearance against the house's export boxes and the staging; `test_render_s11.py` tests it offline | S11 step 6 | proven; built for one look and three shots |
| Render speed | Final quality in the S11 living room, `day` look: stills 28.5–32 s each (64 passes), the moving clip **2.9 s a frame** (16 passes) | `evidence/unreal/2026-11-10-s11-renders/4-render-final.json` | measured once, inside, lights off |
| Looks | `unreal/lighting/lighting.json`, all on 15 Feb at the site: `day` 3:30 pm (EV 11 inside / 14 outside, lights off); `day-lights-on` (the same, every interior light on); `morning` 9:00; `golden-hour` 5:30 pm (EV 10 / 13.5, lights on); `twilight` 6:45 pm (EV 5 / 6, lights on, the street lights lit) | D030, D043, D044 | approved |
| View sets | `unreal/lookdev/views.json`: `s16-stills` (14 furnished room views), `s15` (8 street, porch, rear and aerial views), `s13` (15 facade views), `s14` (11). `scripts/unreal/s11_views.py` takes editor pictures of a set; it has **no lens setting** (the editor's own field of view) | S13–S16 | approved pictures exist for each |
| Staging | 78 pieces in `L_House_Staging` (S11's and S16's), labelled `staging`; nine public-domain paintings by Oller and Campeche | D057, D051–D053 | approved |
| Site | The lot from public maps (lidar ground, the new street, 29 copies of this house, 53 existing houses as plain blocks, poles, wires, three street lights, 165 plants, far land and sea) | D045–D049 | approved |
| The S17 walk | An 80 s Play walk, as a small game-view copy and a frame sheet in `evidence/unreal/2026-12-07-s17-step6/` | D060 | a route reference only; the film uses slow cine-camera moves, not a hand-held walk |
| Music | `assets/audio/original-ambient-score.wav`: the v2 video's own synthesized score, 60.0 s, 48 kHz stereo, no third-party recording, made by a 34-line script (`archive/session-scripts/tour/create_music.py`: 18 bars at 72 bpm, pad and soft piano) | v2 tour notes, manifest | registered; **30 s short of the film** |
| Old video | `assets/video/Modelo-VIII-walkthrough-v2.mp4`: 60 s, 720p, 24 fps, from v2 (stale) | STATUS | concept only |

What the S11 route does not yet do, and S18/S19 will need: more than three shots, a different look per shot (a look is
set for the whole level, so shots must be rendered in groups, one look at a time, and joined in the edit), cameras above
1.7 m for the street and aerial shots, title cards, dissolves, and music in the MP4 (`encode_clip.swift` reads no audio).

## Which rooms and views are worth showing

Judged on the approved pictures (S15's final stills in golden hour and twilight, S16's 28 final stills).

| Rank | Area | Why | Best light | Source of approval |
| --- | --- | --- | --- | --- |
| High | Front from across the street | The house among its street; at twilight its glass garage door and upper window glow while the neighbours stay dark. In golden hour the front is in shade: it faces north (D045), so on 15 Feb the sun never reaches it | twilight | S13 (D042), S15 (D048) |
| High | Walk to the porch and Door 1 | Arrival; the lit doorway at twilight is the strongest exterior picture | twilight (golden hour also good) | S15 (D048) |
| High | Living, dining and kitchen (open plan) | The S11 reference area: the best-developed finishes, the rear glass and lawn, sun patches; the marble and bowl close-up | day | LOOK-001 (D034), D057 |
| High | Family room | Sofa, bar shelf and painting 3, continuous with the kitchen | day | D032, D057 |
| High | Master bedroom | King bed, sun patch, paintings 5 and 6, the view out | day | D039, D057 |
| Medium | Aerial over the new street | Establishes the place and the hills; the neighbours are copies and the existing houses plain blocks, so keep it high and short | golden hour | D046–D048 |
| Medium | Rear yard over the wall | The lit dining room and terrace at twilight | twilight | D048 |
| Medium | Stair | A natural link between the floors; the guards are as modelled, not specified (RFI-016) | day | S12 (D039) |
| Medium | Master bath | A selling room, but its vanity handles show LOOK-006 | day, wide | D039, D057 |
| Medium | One secondary bedroom (bedroom 1) | Bedrooms 2 and 3 look almost the same; one is enough | day | D057 |
| Low | Half bath, shared bath, laundry, upstairs hall, closets, carport inside, storage closet | Small, plain or cramped; the shared bath's mirror shows a green blur (D008); the half bath's handles show LOOK-006 | — | approved, but weak on film |

## Open issues that could show on camera

| Issue | What it is | Effect on the film | Proposed handling |
| --- | --- | --- | --- |
| LOOK-003 | A faint band, fixed at picture rows 216 and 864 of 1,080 in every editor picture: probably how the editor picture is drawn or captured, not the walls | Unknown in Movie Render Queue frames: the S11 renders were not measured for it | Measure one storyboard frame (step 3); if it shows, it becomes an S19 fix before the final render |
| LOOK-006 | The bath vanities' bar handles show a yellow-green fringe | Shows on any close or medium view of the master or half bath vanity | Keep the master bath wide; **fix it before S19's renders** (a small separate job: give the handles the 0.5 roughness variant, before/after pictures, the owner's approval) |
| PERF-001 | 13.6–24.5 fps with every light on | Not a picture fault: an offline render waits as long as it needs. Lights-on shots take longer to render | Plan for an overnight final render; measure render time per look in step 3 |
| Street lights | Three 5,000 lm cobra heads, lit only in `twilight`; the owner kept them as built (D048, asked again 2026-12-03) | Visible in the twilight street shots, as approved | No change |
| Bedside lamps unlit (D050) | The lamps are objects only | A bedroom with the room lights on and the lamps dark looks wrong | Bedrooms only in `day`; no bedroom shot at twilight |
| The 1 m scale cube | Stands half inside the west side wall; it returns whenever the level reopens | Visible from the west side and the air | Hide it before every storyboard and final render (the line in the [S15 look-fixes session](2026-12-02-claude-s15-look-fixes.md)) |
| Mirrors | The shared bath's mirror shows a green blur (D008) | Any mirror in frame | Keep mirrors out of frame |
| Neighbours | 29 simplified copies of this house and 53 plain blocks | Close views would show they are stand-ins | No camera close to a neighbour; the aerial stays high |
| Window glints | Small glints on the master bedroom's window frames with the lights on (S16 step 6) | Lights-on views only | Bedrooms in `day` |

## A first shot list (for the step 2 plan to refine)

Sixteen shots and an end card, about 91 s at 30 fps (2,730 frames; the owner's choice, below). Lenses on the full-frame filmback; moves slow and
eased, within the S11 limits except where noted. Positions start from the approved view sets and are refined and
checked in step 2.

| # | Look | Place | Purpose | Lens | Move | s |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | golden hour | High over the new street, the hills behind | Establish the place; the opening title over it | 24 mm | slow push toward the lot (an aerial, above the 1.7 m limit) | 7 |
| 2 | golden hour | The front from across the street | The house in its street | 28 mm | slow push in | 6 |
| 3 | golden hour | The walk to the porch | Arrival | 20 mm | slow move along the walk toward Door 1 | 6 |
| 4 | day | Living room from the front hall | The open plan to the dining room and the rear glass | 20 mm | slow walk-in | 7 |
| 5 | day | Dining room and the rear glass | Light and the lawn | 24 mm | slow sideways track | 6 |
| 6 | day | Kitchen, wide from the family room | Island, worktops, appliances | 20 mm | slow arc | 6 |
| 7 | day | The marble worktop and the wooden bowl | A close finish detail | 50 mm | slow push, focus on the bowl | 4 |
| 8 | day | Family room | Sofa, bar shelf, painting 3 | 24 mm | slow track | 5 |
| 9 | day | The stair from the hall | The link upstairs | 20 mm | slow tilt up | 4 |
| 10 | day | Master bedroom | King bed, sun patch, paintings 5 and 6 | 20 mm | slow push | 7 |
| 11 | day | Master bath, wide | Vanity and towels, mirror out of frame | 20 mm | slow pan | 5 |
| 12 | day | Bedroom 1 | One secondary bedroom | 24 mm | slow push | 5 |
| 13 | twilight | The rear yard over the wall | The lit dining room and terrace | 28 mm | slow push | 6 |
| 14 | twilight | The walk to the porch | The glowing doorway | 20 mm | slow push toward Door 1 | 6 |
| 15 | twilight | The front from across the street | The hero view; the closing title over it | 28 mm | slow pull back | 7 |
| 16 | — | End card | The honesty labels and the credits | — | still | 4 |

Total 91 s. The arc runs from late afternoon outside, through the house by day, to twilight outside.

## Proposed step list (for the owner's approval)

Defaults are in bold; each is an owner choice.

1. **This survey** (done).
2. **The written plan, offline.** `docs/CINEMATIC_PLAN.md` and a shot data file (`unreal/cinematics/s18_shots.json`,
   in the S11 file's form, with a look per shot): the total length (**about 90 s**), the frame rate (**30 fps**, the owner's choice on
   2026-12-07; the survey's first default was 24), every shot from the first
   list above with its lens, move, duration, look and key light, the transitions (**cuts inside a scene, a one-second
   dissolve where the time of day changes, a fade in and out**), the music (**the original synthesized score
   lengthened to the film by a new repository script in the same style; no download**), the title cards (**an opening
   title, then an end card with the honesty labels: "Virtual staging: furniture and art are illustrative", "Finishes
   proposed, not final product selections", "Site from public maps, not surveyed; neighbouring houses illustrative",
   "Architectural visualization, not construction documents"; and the paintings' credit: Francisco Oller and José
   Campeche, public domain**), and the stills list (**four exterior views and seven rooms: living, dining, kitchen,
   family room, master bedroom, bedroom 1, master bath**). An offline, tested check measures every camera path's
   clearance from the house and the furniture, its speed, turn rate and eye height, and the total timing; plan
   drawings show every camera path on each floor. The owner reads it and may change shots. No Unreal.
3. **The storyboard frames in Unreal.** Claim the project; generalise the S11 render script to read the S18 file (code
   review before the owner runs it); place the cine cameras and sequences in `L_House_Cinematics`, checked by
   read-back; hide the scale cube; render **each shot's first and last frame at 960 × 540 with the quick `draft`
   preset**, one look at a time (golden hour, day, twilight). The same cameras are S19's starting point. Measure one
   frame for the LOOK-003 band and note the render time per look. Back up with Unreal closed.
4. **The storyboard.** A sheet per scene with every shot's frames, lens, move, duration and look, the 90 s timing and
   the lengthened score to listen to. Shots the owner wants changed are moved and re-rendered.
5. **The owner's storyboard approval** (the plan's gate): recorded as a decision; S18 done in the tracker; a backup if
   Unreal changed. The PR stays a draft until the owner asks to merge.

Separate from this list, the owner's choice: **fix LOOK-006 before S19's renders** (default), or leave the vanities as
they are and keep them small in frame.

## Evidence

- Read: `docs/build-plan/phase-4-cinematic.md` and `docs/build-plan/README.md` (S18's row), D010–D014, D029, D031,
  D044–D046, D050, D057–D060, `docs/BACKLOG.md` (LOOK-003, LOOK-006, PERF-001, TOUR-002), `docs/REALISM_BRIEF.md`,
  `docs/VALIDATION.md`.
- `unreal/cinematics/s11_renders.json`, the headers of `scripts/unreal/render_s11.py` and `scripts/render_shots.py`,
  `scripts/unreal/s11_views.py`'s options, `unreal/lookdev/views.json` (sets `s13`, `s15`, `s16-stills`),
  `unreal/lighting/lighting.json` (looks).
- `evidence/unreal/2026-11-10-s11-renders/4-render-final.json` (render times), `evidence/unreal/2026-12-07-s17-step6/`
  (the walk), `evidence/unreal/2026-12-03-s15-look-fixes/s15-stills-golden-hour.jpg` and `…-twilight.jpg`,
  `evidence/unreal/2026-12-06-s16-step6/s16-step6-day-ground.jpg` and `…-day-upper.jpg` (looked at for the ranking).
- `assets/audio/original-ambient-score.wav` (read with Python's `wave`: 2 channels, 48 kHz, 16-bit, 60.0 s) and
  `archive/session-scripts/tour/create_music.py` (read, not run).

## Validation

- `python3 scripts/check_project.py`: PASS (repository files, asset hashes, Python syntax, document links); the change
  check with `--base 956195b --head HEAD` was run after committing.
- Not run: Blender, Unreal, any render. The render-time figures are S11's (inside, `day`); exterior and lights-on render
  times are unknown until step 3. Whether Movie Render Queue frames show the LOOK-003 band is unknown until step 3.

## Open questions

- The first shot list's positions come from the approved view sets; their clearance and speeds are not checked until
  step 2.
- Cameras for shots 1 and 2 stand above the S11 limit of 1.7 m: step 2 gives such shots their own limits.
- Render time outside and at twilight is unknown (PERF-001 makes lights-on shots slower).
- LOOK-003 and LOOK-006 stay open; DRAW-002 and RFI-016 (the stair) stay open.

## Next action

**The owner's first answer (2026-12-07):** "Can we do 30 frames a second": yes. The frame rate default is now
30 fps. It means a quarter more frames to render than 24 (2,730 against 2,184 for 91 s); at S11's measured 2.9 s a
frame (inside, `day`) the final render grows from about 1.8 to about 2.2 hours, more for the lights-on and twilight
shots (unmeasured). The storyboard frames, the music and the camera speed limits do not change. The rest of the list
awaits the owner's approval.

The owner approves the step list (or changes a default). Then step 2, the written plan, offline. No claim is held;
Unreal stays closed.

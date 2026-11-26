# Session: S14 step 1, the lighting survey

## Identity

- Date/time/timezone: 2026-11-24, about 10:30–11:15 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Blender 5.2.3 LTS in the background, read-only, for the room
  audit's two proposed checks; macOS PDFKit and CoreGraphics through `swift` for A-6. Unreal was not opened.
- Human request and authorized scope: the owner asked for a full check of where the project stands ("do a full check of
  where we are at today … Review the plan, rules, and notes"), then answered "Start S14 lighting". Step 1 is read-only,
  as S12's and S13's were: compare what Unreal's lighting already has with plan S14's tasks, look for light leaks in the
  model, and propose the next steps. No build change until the owner approves.
- Branch and starting commit: `agent/claude-s14-lighting-2026-11-24` from `main` at `26e3048` (PR #23's merge), in the
  worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Files/claims owned: none. No binary was edited, so no claim was taken.

## Where the project stood (the morning check)

- `main` = `26e3048`: the owner merged PR #23 (S13) on 2026-11-19 and CI on `main` passed. That day the owner also
  walked through the house in Unreal for a call; no session record was written and nothing was saved: the archive
  status says the project is unchanged since `ModelVIII-20261118T164307Z.zip`. HANDOFF and STATUS still asked whether
  to merge PR #23; this change corrects them.
- `python3 scripts/check_project.py`: PASS. No claims in WORK_IN_PROGRESS.md. Unreal closed.
- Unreal's SceneImport assets read the FBX files of this worktree (since S13 step 2); keep it. The worktrees
  `lucid-euler-1d129c` and `modelo-viii-s08-export-22a6ad` are no longer read.

## Changes

No geometry, no Unreal content and no lighting data changed. Records only:

- **New finding F-60** in [ACCURACY_FINDINGS.md](../ACCURACY_FINDINGS.md) ("S14 step 1"), with two proposed checks,
  [s14-survey-checks.json](../../evidence/v3/s14-survey-checks.json), run read-only on v3.1:
  [s14-survey-audit.json](../../evidence/v3/s14-survey-audit.json), 2 wrong as expected. They are not in
  `room-expectations.json` yet.
- **Evidence** in [evidence/v3/s14-survey/](../../evidence/v3/s14-survey/): `lighting-survey.json` (the frame-gap
  scan, the house's side bearings and the sun's place on 15 February by the hour) and `A6-doors-schedule.png`.
- STATUS, HANDOFF (also: PR #23 merged), CHANGELOG, BACKLOG (LOOK-002 planned in S14), the build-plan tracker (S14 in
  progress) and this record.

## Method

- **Lights against E-1:** the 29 `light outlet` rows of `evidence/v3/element-positions.json` (E-1) against the 29
  `fixtures` of `unreal/lighting/lighting.json`: every E-1 light has its Unreal light, and no light lacks an E-1 row.
  E-2's five smoke detectors and twelve low-voltage outlets are not lights.
- **Sun:** `lighting_math.solar_position` for the site (D029) on 15 February at the times in `lighting-survey.json`;
  sides from `bearing_of_house_direction` with the assumed `plan_y_bearing_deg` 6.
- **Light leaks in the model:** a scan of the v3.1 export records' bounds (329 walls, jambs, mullions, rails, glass
  and door leaves): any piece whose top stops 0.2–12 cm under a slab's underside, and whether another object fills the
  gap above it. 93 such pieces; 77 are filled (door frames under F-39's raised heads, the stair's fixed light under
  its head wall); 16, all parts of the closet fronts 8 and 9, are not.
- **A-6:** its doors schedule rendered with `swift scripts/render_pdf_region.swift "assets/plans/Modelo VIII PDF - Santa
  Isabel.pdf" 7 120 1300 800 1710 1.6 <out.png>` (PDFKit's text of the sheet comes out of order).
- **Checks:** `python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.1.blend --spec
  evidence/v3/s14-survey-checks.json --output evidence/v3/s14-survey-audit.json`. The master's SHA-256 was
  `e34eafe62f8b…` before and after.

## Evidence

- [lighting-survey.json](../../evidence/v3/s14-survey/lighting-survey.json): the frame-gap scan (16 open gaps, all
  closets 8 and 9), the four sides' bearings, the sun on 15 February from 07:00 to 18:50.
- [A6-doors-schedule.png](../../evidence/v3/s14-survey/A6-doors-schedule.png): doors 8 (10'-0") and 9 (5'-9") have
  8'-0" rough openings and 7'-10" doors, like every door.
- [s14-survey-checks.json](../../evidence/v3/s14-survey-checks.json) and
  [s14-survey-audit.json](../../evidence/v3/s14-survey-audit.json): UF-100 and UF-101, wrong (16'-4" for 16'-6").

## What plan S14 asks, and what exists

| Plan S14 task | What exists (S11–S13) | Left for S14 |
| --- | --- | --- |
| 1. Daylight: sun and sky from the site, date and time; two or three key times | Real sun and sky for the neighbourhood (D029), 15 Feb 3:30 pm (`day`); orientation assumed (front to the south) | More times of day (LOOK-002). Label every still's orientation "assumed" |
| 2. One Unreal light per E-sheet fixture; type, lumens, colour from a schedule; IES only from vetted downloads | All 29 E-1 lights (6 + 18 + 5), assumed types (RFI-007, no schedule), 3000 K, no IES | Nothing to place. LIGHTING.md lists 24 in tables; the five outdoor lights and the sun and sky need rows |
| 3. Exposure per area, manual; white balance and tone mapping once | One unbound volume at EV 11 for the whole map; outside pictures darkened by `s11_views --exposure-offsets -3`; white balance and tone curve at Unreal's defaults, not written down | An inside and an outside exposure; write the white balance and tone curve down |
| 4. Light-leak pass: corners, wall/ceiling junctions, window reveals; fix in Blender | Door-frame slits (F-39) and Nanite slits at slab edges (D039, D042) already fixed | F-60 (below), then a picture pass for what only Unreal shows |
| 5. Performance at 1080p and memory; Lumen changes only with before/after evidence | S10 baseline 30.8–36.3 fps (no lights); S11 with six lights 28.5–36.6 fps | A measure with all 29 lights and the new looks, and memory |

## Finding F-60

The glass sliding fronts of bedroom 1's closet (door 8, 3.05 m) and the linen closet (door 9, 1.75 m) stop 5.1 cm
under the roof slab, and nothing fills the strip: an open slit across each front at the ceiling. A-6 schedules both
with an 8'-0" rough opening and 7'-10" doors, as every door; the 2" over the doors is the frame's head. F-39's
`fix_door_heads` raised the heads of objects named `Door …` and `Interior door | …` only, so these two, named
`Closet 8 | …` and `Closet 9 | …`, kept v2's gap. Inside a lit room the slit shows as a dark line along the ceiling, and
the closets' light leaks out through it.

## The sun on the assumed lot (15 February)

| Time (AST) | Sun from | Up | Lights |
| --- | --- | --- | --- |
| 9:00 am | 116° (east-south-east) | 28° | the right side (96°) and the front (186°) at a slant |
| 12:30 pm | 175° (south) | 59° | the front, steeply; little sun inside |
| 3:30 pm (`day`) | 237° (south-west) | 38° | the front and the left side's living and dining windows (276°) |
| 5:30 pm | 252° (west-south-west) | 12° | the left side, low and warm; the front at a raking angle |
| 6:24 pm | — | 0° | sunset |
| 6:45 pm | below the horizon | −5° | twilight, about 20 min after sunset |

## Proposed step 2 list (for the owner's approval)

| # | What | Where | Notes |
| --- | --- | --- | --- |
| 1 | F-60: raise closets 8 and 9's frame heads to the slab, as F-39 did for the doors; add UF-100 and UF-101 to the audit | Blender (`build_v3.py`), group 07 reimport | One small rebuild and reimport |
| 2 | Three new looks: `morning` (9:00 am, lights off), `golden-hour` (5:30 pm, lights on), `twilight` (6:45 pm, every light on) | `lighting.json` | LOOK-002. Each exposure picked by the owner from a bracket, as EV 11 was |
| 3 | An inside and an outside exposure: EV 11 inside the house, EV 14 outside (the −3 used for exterior pictures), each look with its own pair | `lighting.json`, `lighting_place.py` | A volume around the house with a short blend at the doors, so a walk outside does not flash white |
| 4 | Write down the white balance (Unreal's 6500 K daylight, so 3000 K lamps look warm) and the tone curve (Unreal's filmic default); no setting changes | LIGHTING.md | Also removes a doubled line in DefaultEngine.ini |
| 5 | Light-leak pass in pictures: every room's corners, ceiling edges and window reveals, inside, in `golden-hour` with the lights off and brightened, where a leak shows best | Unreal, pictures only | Any leak is fixed in Blender, not hidden |
| 6 | Speed and memory with all 29 lights on, in `day-lights-on` and `twilight` | `lookdev_fps.py` | Lumen settings change only with before/after numbers |
| 7 | Source rows in LIGHTING.md for the five outdoor lights, the sun and the sky; stills labelled "orientation assumed" | LIGHTING.md, stills | Plan's checks: every light has a source row |
| 8 | Stills per key time for the owner's lighting review | Unreal | Outside, the ground stays black until S15 (site): the evening looks will read best after it |

## Validation

- `python3 scripts/check_project.py`: PASS (before and after the records).
- The room audit's two proposed checks ran on the unchanged v3.1: 2 wrong, as expected before a fix. The house's own
  audit is unchanged (284 ok of 286).
- The master's SHA-256 did not change; no export, no Unreal run.

## Open questions

- The owner approves the step 2 list, or changes it (times of day, the inside/outside exposure, the order).
- RFI-007 (no fixture schedule) and RFI-018 (closet doors glass or mirror) stay open; F-60's fix does not depend on them.
- The house's orientation stays an assumption (SITE-001); a lot or a north arrow would move every sun angle.

## Next action

The owner answers on the step 2 list. Then step 2: F-60 in Blender and group 07's reimport (Unreal already reads this worktree's FBX
files), then the looks and exposure in Unreal, the leak pass, speed, and the stills for the lighting review.

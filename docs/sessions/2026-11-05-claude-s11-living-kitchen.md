# Session: plan S11, the living/kitchen reference room (LOOK-001), in progress

## Identity

- **Date/time/timezone:** started 2026-11-05 14:44, America/Puerto_Rico. Report file names inside `work/` carry UTC times.
- **Agent/tool:** Claude Code desktop app (Claude Opus 5.5), with Unreal Engine 5.8.4 on the owner's M4 Mac mini (16 GB). The owner runs every Unreal step by pasting `py` lines into the Output Log; the agent reads the editor log and reports, and looks at the Unreal window by screen capture.
- **Human request and authorized scope:** "Start S11" on a new branch from main, after PR #18 and #19 were merged at the owner's request.
  - Presentation materials go on imported actors or in the persistent level; imported geometry is never moved or edited in Unreal.
  - Textures and models are free/CC0 only (D014), each downloaded only after the TOOLING_SECURITY.md checks, an ASSET_SOURCES.md entry and the owner's approval.
  - Be honest about the realism this Mac can reach (D008).
- **Owner answers during the session:**
  - furnish now or later: a few `staging` pieces in the living, dining and kitchen during S11; the whole house stays in S16 (D025);
  - start step 1 (the `py` line was run five times; see Evidence).
- **Branch and starting commit:** `agent/claude-s11-living-kitchen-2026-11-05` from main at `da326b9`, in the Claude Code worktree used since S08.
- **Files/claims owned:** claimed in WORK_IN_PROGRESS.md: the v3.1 master (rebuilt by scripts only) and the Unreal content of `unreal/ModelVIII` (main checkout).

## S11 steps

The session works in steps, each with its own owner gate. They map to the plan's S11 tasks (phase-3-realism.md) like this:

| Step | Plan task | What | State |
| --- | --- | --- | --- |
| 1 | Task 1, first half | Inspection: compare the area with A-5 and A-6; the Normals-view check (IMPORT-002) | done |
| 2 | Task 1, second half | Blender detail and the fixes F-27…F-29, both rebuild stages, audits, export, reimport (UPDATE_RUNBOOK.md) | waiting for the owner's approval of the list |
| 3 | Task 2 | Materials (instances in `materials.json` only) | — |
| 4 | Task 3 | A few `staging` pieces (D025) | — |
| 5 | Task 4 | Light and manual exposure | — |
| 6 | Task 5 | The 1080p stills and clip (Movie Render Queue) | — |
| 7 | Task 6 | Checklist and the owner's look decision | — |

## Changes

- **Plan:** D025 (a few staging pieces in S11). phase-3-realism.md: S11 gains the staging task before the light, step 1 names the Normals-view check, and S16 notes D025. The plan change log has the row.
- **Inspection pictures:** `scripts/unreal/s11_views.py` (new, read-only). It opens `L_House` if needed, then for each spot moves the level viewport camera, waits, and takes a HighResShot in Lit and in World Normal. It checks the view-mode enum and the background preference before changing anything, and puts back the camera, view mode, game view and that preference afterwards, each on its own. Six `s11` spots with ids are in `unreal/lookdev/views.json`; `scripts/test_lookdev_data.py` checks their ids and that they sit inside the ground floor.
- **Findings:** ACCURACY_FINDINGS.md gains an S11 review section with F-27 (island depth), F-28 (ceilings) and F-29 (tile base).
- **Records:** BACKLOG (IMPORT-002, LOOK-001), STATUS, HANDOFF (also: the main checkout is at `da326b9`), CHANGELOG, project.json's date, WORK_IN_PROGRESS (claim), the manifest.

## Evidence

- **Drawings:** A-5 (PDF page 6) kitchen plan and elevations 1–4, read at 7200 px with `scripts/render_pdf_pages.swift`; A-6 (PDF page 7) finish schedule; A-1 (PDF page 2) ground floor. The island crops are `evidence/drawing-crops/A5-kitchen-plan-hi.png` and `A5-elevation-4-hi.png`.
- **What A-5 shows that the model lacks** (for the step 2 list):
  - base cabinets with slab doors, vertical bar handles, a four-drawer stack on the sink run and three drawers between two doors on the island's aisle face, over a recessed toe kick;
  - wall cabinets with doors and handles (a pair of lift-up doors in the middle of the sink wall) and a 1'-6" cabinet over the refrigerator;
  - a 4" band above the worktop under a 1'-8" linear-tile backsplash (the model has one 2'-0" stone panel);
  - the microwave, convection oven and refrigerator, which are N.I.C. and stay `staging` placeholders until S16 (PR-09).
- **Step 1, first picture run** (`work/s11-step1/run1-interrupted/`, 4 of 12; `work/` is not in Git, so runs 1–4 are described here, not stored): the editor was closed during the run (`CLOSE_SLATE_MAINFRAME` at 19:13:28 UTC, after the second spot), so the run wrote no report. The script had changed nothing. Seen in the 4 pictures:
  - Normals view: the kitchen pieces shade smoothly, with no black patches or faceting; the bevelled worktop edges blend correctly.
  - The ground-floor ceiling is the upper slab's underside, `Upper floor slab | 6 in`, whose one material is `Concrete`, so it renders as form-work concrete (`MI_Concrete_Exposed`). A-6 specifies 3/8" smooth cement plaster with white matte paint on ceilings.
  - Near the camera the floor shows a hard-edged band of that concrete: most likely the screen-traced reflection of the ceiling in the 0.35-roughness tile, since the ceiling is on screen above it.
  - The worktop reads as plain white plastic; the cooktop's chrome burners read as two discs and two holes.
  - `EditorSetViewportRealtime(True)` raised a handled ensure ("No realtime override was found"); the call was removed from the script.
- **Runs 2–4** (19:37, 19:47 and 21:50 UTC; reports in `work/s11-step1/run*-no-pictures.json`): each issued its first HighResShot and stopped after 20 s with no picture, while the editor dropped to about 3 frames a second. Each picture was written minutes later (19:40, 20:00), when the editor drew again. Cause, from the engine source (EditorEngine.cpp, UE 5.8): with the editor preference "Use Less CPU when in Background" on (the default), every tick adds a realtime override that stops all viewport drawing while the editor is not the front app, and the owner had switched back to the chat app after pasting the line. The script now turns that preference off in memory for the run and restores it afterwards, never saving it.
- **Run 5** (22:13 UTC, `evidence/unreal/2026-11-05-s11/1-step1-views.json` and two contact sheets): `passed`, 12 of 12 pictures in 54 s, with the owner back in the chat app. The preference was on before the run (`throttle_in_background_before: true`). That it, the camera and the view mode were put back rests on the script's restore code, which logs any failure; the report has no separate "restored" flag, and the run logged none. The editor preference files were unchanged by the run (`1-step1-editor-settings.txt`: SHA-256 before and after).
  - **Normals view (IMPORT-002):** no visible shading fault in this area: smooth, even colours on every surface in all six views, with no dark patches, faceting or seams; the bevelled worktop edges and the kitchen sink base's stone top (one of the three "degenerate tangent" meshes) shade cleanly in Lit too. The World Normal view shows normals, not tangent bases, so the tangent warnings are covered only by how the normal-mapped surfaces look in Lit.
  - **Contact sheets:** each shows, left to right and top to bottom, the report's order: kitchen-wide, kitchen-island, kitchen-sink-wall, kitchen-from-living, living-to-dining, dining-wall-base.
  - **Lit view:** the concrete ceiling (F-28) everywhere, and its reflection as a hard-edged band on the floor near the camera; a bluish cast overall (template sky light, auto exposure); dark speckles in the plaster (dining wall, close up); oak grain coarse and high-contrast; the stainless sinks are mirror chrome and show the oak cabinets above them; the worktop reads as plain white plastic; no tile base at the wall foot (F-29); the ceiling fixtures are plain white boxes.

## Validation

- `python3 -m py_compile` and `ruff check` on the new script; `python3 -m unittest scripts/test_lookdev_data.py` (8 tests, OK).
- `python3 scripts/update_manifest.py`, then `python3 scripts/check_project.py`: PASS.
- No Blender or Unreal content was changed, so no room audit, export, reimport, verify or backup was needed for step 1.

## Code review

**First pass**, on `s11_views.py` before the owner ran it, and on the plan changes. No CRITICAL findings:

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | HIGH | The view-mode calls set every pane of the level editor, but only the active pane's mode was read back | The docstring and start line state that the run needs the default single viewport |
| 2 | MEDIUM | If `unreal.ViewModeIndex` were missing, the restore would fail at its first line and skip the rest | Preflight check before any change; each restore step in its own try |
| 3 | MEDIUM | `get_level_viewport_camera_info` can return `(False, …)`, which the check did not catch | Handled |
| 4 | MEDIUM | `editor_set_viewport_realtime(True)` cannot switch Realtime on | Removed (it also raised a handled ensure in run 1) |
| 5–13 | LOW | `_running` not cleared if the report write failed; no stop when Play starts; a weak file-size check; no first-warmup option; ids not validated; level left open unsaid; `work/` not in Git; a possible label in the World Normal pictures (none appeared); warmup bounds | All done except the label, which did not appear |

**Second pass**, after the background-preference change. No CRITICAL or HIGH findings. The preference is the class default object the engine reads each tick, and nothing in its change path writes a config file. One MEDIUM: if the setup after the preference change raised, nothing would be put back. Fixed: the three changes come last, in a guarded block that restores and re-raises. LOW items also done: the timeout message says the request stays queued; the run folder is removed if the run never starts; "keep part of the window visible, do not minimize".

**Third pass**, on the whole staged change before the commit. No CRITICAL findings:

| # | Severity | Finding | Done |
| --- | --- | --- | --- |
| 1 | HIGH | "Step 2" in the docs meant the Blender half of plan task 1, but a plan reader would take it as task 2 (materials); HANDOFF promised a step list the record did not have | The "S11 steps" table maps each step to its plan task; task 1 in phase-3-realism.md names F-27…F-29; the findings column, HANDOFF and CHANGELOG say which half of task 1 |
| 2 | MEDIUM | "No fault from the import warnings" claimed more than World Normal shows (normals, not tangent bases) | Reworded to "no visible shading fault" in BACKLOG, STATUS, HANDOFF, CHANGELOG and here; the contact sheets' order is stated |
| 3 | MEDIUM | The settings-file hashes and runs 1–4 had no committed evidence; the restore had no flag in the report | Hashes in `1-step1-editor-settings.txt`; runs 1–4 marked as described, not stored; the restore claim says it rests on the script's code |
| 4 | MEDIUM | "wrong (provisional reading)" is not a severity used elsewhere | "wrong"; "provisional" stays in the fix cell |
| 5 | LOW | The model name in WORK_IN_PROGRESS and this record | Kept: this session runs on Claude Opus 5.5 |
| 6 | LOW | The claim is broader than step 1 needs | Kept as the session-wide claim, with its 2026-11-08 check-in |
| 7 | LOW | The test fails with a KeyError if `s11` is missing | A clear assertion first |

## Open questions

- **Owner:** approve the step 2 Blender list (F-27…F-29 and the cabinet detail), the island reading in particular, since A-5 gives no dimension for the cabinet or the overhang.
- RFI-007 (light fixture types) and RFI-009 (tile products) stay open; S11 uses `proposed` choices.

## Next action

- Step 2, once the owner approves the list: build-script changes for F-27…F-29 and the cabinet fronts, both rebuild stages, the audits, the export, then a reimport of the changed groups with the mesh rules and look-dev materials reapplied (UPDATE_RUNBOOK.md).

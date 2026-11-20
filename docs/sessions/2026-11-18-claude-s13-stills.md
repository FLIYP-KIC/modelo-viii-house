# Session: S13 step 4, the exterior stills and the owner's approval

## Identity

- Date/time/timezone: 2026-11-18, about 11:40–12:50 AST (UTC−4), the session that ran S13 steps 1–3.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5); Unreal 5.8.4, with the owner pasting each line in the Output Log's
  Cmd box and the agent reading the log and reports after each.
- Human request and authorized scope: the owner answered "Start step 4", then "Approve the looks".
- Branch: `agent/claude-s13-exterior-2026-11-17` (draft PR #23), worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Files/claims owned: `unreal/ModelVIII/Content` (main checkout), claimed in WORK_IN_PROGRESS.md and released at the end.

## Changes

- **The thin dark line along the walls (D042):** close-ups showed a slit about 2 cm tall at the top of the upper slab's edge,
  on the right, left and rear walls. The model has no gap there (slab top and wall foot are both at z 2.5908 m, no bevel). With
  `r.Nanite 0` the slit was gone on every wall, so it comes from how Nanite draws the 16 m slabs. `lookdev_assign.py`'s
  `FLOOR_FALLBACKS` now also holds the three concrete slabs (groups 01, 02, 03), which draw with their fallback mesh; the
  report reads `floor fallback 5/5`. No geometry changed and nothing was reimported.
- **`unreal/lookdev/materials.json`:** the six looks of D041 are `approved` (status is not sent to Unreal). 25 instances are
  `approved`, 2 `proposed` (the ground, S15; the appliance metal, S16), 3 `staging`.
- **`unreal/lookdev/views.json`:** the spot groups `s13-check` (the walls close up) and `s13-lights` (the outdoor lights).
- Docs: D042, LOOKDEV.md, LIGHTING.md, UPDATE_RUNBOOK.md, STATUS, HANDOFF, CHANGELOG, BACKLOG, the tracker (S13 done), project.json.

## Unreal runs (2026-11-18)

| Line | Result |
| --- | --- |
| `s11_views.py --spots s13-check --modes lit --exposure-offsets -3` | 5/5, the "before" close-ups |
| `r.Nanite 0`, the same pictures, `r.Nanite 1` | 5/5: the slit gone on every wall with Nanite off |
| `lookdev_assign.py --apply` (with the three slabs added) | passed: 717/718 slots, 0 changed, 0 mismatched, floor fallback 5/5 |
| the same pictures with Nanite on | 5/5: the slit gone |
| `lighting_place.py --look day-lights-on` | passed: 29 fixtures on, 609/609 checks |
| `s11_views.py --spots s13-lights --modes lit --exposure-offsets -3 -1` | 8/8: all five outdoor lights on, at their E-1 places |
| `lighting_place.py --look day` | passed: 29 fixtures off, 609/609 checks |
| a scratch script (`set_visibility`, not saved) hid the 1 m scale cube for the stills | 1 component hidden; back when the level reopens |
| `s11_views.py --spots s13 --modes lit --exposure-offsets -3 -1` | 30/30, the final pictures |
| `verify_house.py --allow "Staging" "Lighting" "Render" --output work/s13-step4-verify.json` | **19/19** over 705 meshes; copied to `exports/house-v3.1/unreal-import-check.json` |

The carport ceiling looked dark in the lights-on picture, so the same cameras were compared before and after the slab fix: the
carport, the master bedroom and the storage closet match within 1–4 of 255 levels. The fix did not change the ceilings.

- **Backup:** Unreal quit cleanly; `ModelVIII-20261118T164307Z.zip` (516 MB, 1,627 files, a milestone: the end of S13), verified from
  this branch's record; the prune moved `ModelVIII-20261116T204744Z.zip` to the Trash; the main checkout's `archives.json` restored
  to its commit. Claim released.

## Evidence

- [evidence/unreal/2026-11-18-s13-stills/](../../evidence/unreal/2026-11-18-s13-stills/): the [exterior stills sheet](../../evidence/unreal/2026-11-18-s13-stills/s13-exterior-stills.jpg), six full-size
  stills, [the outdoor lights on](../../evidence/unreal/2026-11-18-s13-stills/outdoor-lights-on.jpg), [the slit before and after](../../evidence/unreal/2026-11-18-s13-stills/wall-slit-before-after.jpg) and the reports.

## Validation

The review checklist ([phase 3](../build-plan/phase-3-realism.md)) on the final pictures:

| Check | Result | What was looked at |
| --- | --- | --- |
| Scale | pass | The 60 × 120 cm tile, windows, doors and steps read at real size |
| Materials | pass, with a note | The carport floor's faint 1.1 m repeat, kept by the owner (D041) |
| Light | pass, with notes | Outside pictures need 3 stops less than the interior's EV 11; the shaded walls read slightly blue from the sky; the ceilings' soft blotches are software Lumen's (D008) |
| Geometry | pass, with a note | The slit is gone. A one-pixel hairline stays at 8'-0" (2.44 m) where the ground-floor wall meets the slab's underside, seen only close up. The water meter's and the valve's boxes stand alone on the black ground until S15 |
| Accuracy | pass | House check 19/19, toilet facings and window counts included |
| Honesty | pass | The provisional items are listed below |
| Motion | not applicable | No clip in S13 |

The owner saw the stills, the lights and the checklist and answered **"Approve the looks"** (D042). Automated: `test_lookdev_data.py`,
`test_lighting.py`, `check_project.py`. Not run: the frame rate with the new looks (S14), an evening look (LOOK-002).

## Open questions

Conflicts still visible on the stills, for the architect or developer: the front's height and depth (RFI-003: the band over the
carport, its 8'-0" against 7'-1" opening, the 19'-6" volume), the facade tile's product (RFI-008), the garage door's size and
installation (RFI-014), the outdoor fixtures' types (RFI-007), window D's operation and window C's width (RFI-019) and the side walls
of an interior lot (RFI-005).

## Next action

S13 is done. The owner decides whether to merge PR #23; next in the plan are S14 (lighting design) and S15 (site and landscape).

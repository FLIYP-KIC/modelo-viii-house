# Claude: S11 fix F-31, the half bath's door 7 (D033)

## Identity

2026-11-11, America/Puerto_Rico (AST, UTC−4). Claude (Opus 5.5), in the worktree
`.claude/worktrees/modelo-viii-s08-export-22a6ad` on `agent/claude-s11-living-kitchen-2026-11-05`, draft PR #20. It
started at `31831cc`, the end of the family room ([family-room session](2026-11-11-claude-s11-family-room.md)), in the
same session. The owner asked to start S11 step 7 and, at the same time, reported: "I noticed that the bottom bathroom
door/wall doesn't look right. There is an opening where maybe the door should be? or part of the wall is missing."

Done: the owner approved the door in Unreal on 2026-11-11 ("Approve the door"; D033).

## Changes

**What was wrong.** Compared with A-1 (PDF page 2) and A-5's half bath plan, door 7 stood in the wrong wall: in the
rear wall, facing the living room, while the right wall's 2'-3" opening, facing the hall inside the carport door, was an
empty full-height gap. A-1 dimensions the right side 2'-9" (the 6" front wall and 2'-3" of right wall), the 2'-3"
opening and the 4" rear wall, and draws the door hinged at the rear with its leaf opening into the bath against the rear
wall; E-1 puts the bath's switch beside that opening (E1-051). The fault came from v2; the room audit had checked the
bath's size, never which wall holds the door. Finding F-31 in ACCURACY_FINDINGS.md;
[the drawing, the model and the fix](../../evidence/unreal/2026-11-11-s11-powder-door/f31-drawing-model-fix.png) were
sent to the owner, who chose "Yes, fix it first" (D033).

**The fix, by UPDATE_RUNBOOK.md:**

- `scripts/build_v3.py`: `fix_powder_door` (F-31) turns door 7's six parts 90° into the right wall's opening (frame
  y 6.934–7.620 m on the wall's centre line, hinge at the rear, handle at the front) and runs the rear wall to x 3.556 m.
  It runs after F-06, which copies door 7 to the master WC from its v2 place, and refuses to finish if the frame does
  not land in the opening (within 1 mm) or the handle is not at the end it turns to the front.
- `scripts/room_detail.py`: the living room's tile base (F-29) continues along the closed wall and around its corner to
  the opening.
- `evidence/v3/room-expectations.json`: GF-44…GF-48 (door 7's leaf on the right wall's centre line, its frame starting
  where the wall ends, its 2'-3" opening, the rear wall's 5'-0", and its handle near the front, so the hinge is at the
  rear). On the old model GF-44…GF-47 were all `wrong`; GF-48 tells a door hung the other way round.
- `scripts/test_staging.py`: door 7's swing is now inside the bath. `unreal/lookdev/views.json`: two `powder` spots for
  the pictures (`scripts/test_lookdev_data.py` checks them).

**Trial build** (`work/f31/trial-v3.blend`): against the committed record only the seven F-31 changes and the tile
base's new extent differ; the master WC's door, the engineer elements and every other object are unchanged.

**Rebuilt and checked:** both masters; room audits 186 ok / 1 wrong / 1 missing of 188 on v3 and v3.1 (the same two
open items as before, ST-02 and PR-09; the five new checks ok); master audit 25/25. The export printed
**"Groups to reimport in Unreal: ['01', '06']"** (01: the tile base; 06: door 7's six parts and the rear wall); 14
groups, 644 meshes. The ground-floor preview shows the change
([before and after](../../evidence/unreal/2026-11-11-s11-powder-door/f31-plan-preview-before-after.png)).
Code at `f80f019`, pushed before the owner ran anything in Unreal.

**In Unreal** (UE 5.8.4, opened 2026-11-11 20:19 AST from the .uproject by path; the owner pasted each `py` line;
results from the editor log and the `work/` reports). The runbook's "before" house check was not run separately: the
family room's check at 17:29 the same day (19/19) and backup `ModelVIII-20261111T223117Z.zip` showed Unreal matched
the previous exports, and nothing changed in Unreal between that and this reimport.

| When (AST) | Line | Result |
| --- | --- | --- |
| 20:20 | open `L_House` | 0 map errors |
| 20:21 | `import_house.py --reimport --only 01 06` | both groups done, each sub-level opened on its own; 31 and 14 meshes before and after, none added or removed |
| 20:22 | `apply_mesh_rules.py` | 644 meshes, 0 rule changes, 0 breaking a rule |
| 20:22 | `lookdev_assign.py --apply` | passed, 646/647 slots, 0 changed: the overrides survived the reimport |
| 20:23 | `lookdev_assign.py --check` | passed, 646/647, 0 mismatched |
| 20:23 | `verify_house.py --allow "Staging" "Lighting" "Render"` | **19/19**; 715 level actors, 682 mesh actors (as after the family room); door 7's frame at x 345.8–350.1 cm, y −762.0 to −693.4 cm (the model's y 6.934–7.620 m), the rear wall to x 355.6 cm |
| 20:28 | `s11_views.py --spots powder --modes lit` | passed, 2 pictures |

**The owner's approval.** Both pictures were sent; the owner approved the door ("Approve the door").

**Noted for step 7:** every door in the house, door 7 included, stops at 2.388 m with a 5 cm gap under the slab (the
ground floor's 2.438 m ceiling; upstairs the same under the roof slab). It is v2's simplification, not this fix's.

**After the approval:** the owner quit Unreal; backup `ModelVIII-20261112T011107Z.zip` (510 MB, 1,548 files) was made
from the main checkout and verified, the live project matched it, and its record was copied into this branch's
`unreal/archives.json`; the prune moved `ModelVIII-20261110T041833Z.zip` to the Trash. The full house check is copied to
`exports/house-v3.1/unreal-import-check.json`. The claim (the masters, the exports, groups 01 and 06 in Unreal) is
released.

## Evidence

- `evidence/unreal/2026-11-11-s11-powder-door/`: `f31-drawing-model-fix.png`, `f31-plan-preview-before-after.png`;
  [the door from the hall](../../evidence/unreal/2026-11-11-s11-powder-door/powder-door-from-hall-1280.jpg) and
  [the closed wall from the living room](../../evidence/unreal/2026-11-11-s11-powder-door/powder-wall-from-living-1280.jpg)
  (1280 × 720 copies of the 1920 × 1080 pictures); reports in run order `1-reimport-01-06.json`, `2-mesh-rules.json`
  (per-mesh rows left out), `3-lookdev-apply.json`, `4-lookdev-check.json`, `5-house-verify-summary.json` (rows kept
  for door 7 and the bath's walls), `6-powder-views.json`; `editor-log-summary.txt`. Paths shortened to `<repo>`,
  `<project>` and `~`.
- Drawing crops: `evidence/drawing-crops/powder-plan.png` (A-1), `A5-powder.png`.
- Records: `evidence/v3/build-v3-record.json`, `room-audit-v3.json`, `room-audit-v3.1.json`, `master-audit.json`,
  `exports/house-v3.1/*/export-record.json`.

## Validation

- `ruff check scripts`, every `scripts/test_*.py` and `python3 scripts/check_project.py`.
- Code review before the owner runs anything in Unreal: no CRITICAL or HIGH. Fixed: the records said "reimported" before the
  reimport; the checks could not tell a door hung the other way round (GF-48 added). Noted: the fit check allows 1 mm.
- In Unreal: the seven lines in the table; house check 19/19 with door 7 measured in its opening.
- Review of the records before the last commit: no CRITICAL, HIGH or MEDIUM. Fixed: HANDOFF's stale code checkpoint and
  a home-folder path there. Left: the same kind of path in the 2026-11-06 Codex hand-over record.
- Not tested: walking through door 7 in Play (its leaf has no collision, D020's door rule; the opening is 63.1 cm).

## Open questions

- Whether to close the 5 cm gap above every door frame (a house-wide v2 simplification).
- The passage beside the bath (A-1's 3'-2") has no tile base yet; it follows in S12 with the other rooms (F-29).

## Next action

S11 step 7: the checklist and the owner's look decision (LOOK-001), with fresh pictures of the area.

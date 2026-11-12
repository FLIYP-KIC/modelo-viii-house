# Claude: S11 fix F-31, the half bath's door 7 (D033)

## Identity

2026-11-11, America/Puerto_Rico (AST, UTC−4). Claude (Opus 5.5), in the worktree
`.claude/worktrees/modelo-viii-s08-export-22a6ad` on `agent/claude-s11-living-kitchen-2026-11-05`, draft PR #20. It
started at `31831cc`, the end of the family room ([family-room session](2026-11-11-claude-s11-family-room.md)), in the
same session. The owner asked to start S11 step 7 and, at the same time, reported: "I noticed that the bottom bathroom
door/wall doesn't look right. There is an opening where maybe the door should be? or part of the wall is missing."

In progress: the Blender half is done; the reimport in Unreal waits for the owner.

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

## Evidence

- `evidence/unreal/2026-11-11-s11-powder-door/`: `f31-drawing-model-fix.png`, `f31-plan-preview-before-after.png`.
- Drawing crops: `evidence/drawing-crops/powder-plan.png` (A-1), `A5-powder.png`.
- Records: `evidence/v3/build-v3-record.json`, `room-audit-v3.json`, `room-audit-v3.1.json`, `master-audit.json`,
  `exports/house-v3.1/*/export-record.json`.

## Validation

- `ruff check scripts`, every `scripts/test_*.py` and `python3 scripts/check_project.py`.
- Code review before the owner runs anything in Unreal: no CRITICAL or HIGH. Fixed: the records said "reimported" before the
  reimport; the checks could not tell a door hung the other way round (GF-48 added). Noted: the fit check allows 1 mm.
- Not yet: the reimport in Unreal, the house check and the pictures.

## Open questions

- The passage beside the bath (A-1's 3'-2") has no tile base yet; it follows in S12 with the other rooms (F-29).

## Next action

The owner reimports groups 01 and 06 in Unreal, then S11 step 7: the checklist and the look decision (LOOK-001).

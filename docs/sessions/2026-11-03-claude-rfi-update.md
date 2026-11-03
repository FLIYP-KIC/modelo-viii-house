# Session: question sheet update and the carport door answer

## Identity

- Date/time/timezone: 2026-11-03, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5).
- Human request and authorized scope:
  - The owner asked "Make sure we are adding these finds of where there is misalignment in the plans to our engineer/architect question sheet. That way when we build the house we know exactly what potential problems are going to come up", then "Start S09 after the update".
  - The owner also answered the carport question: "it does have a garage door that looks to be transparent glass. each glass piece has a break to it in order for it to go up like a normal garage door".
  - The owner kept the walkthrough and the accuracy work: "I would like to do the walk through video and keep that. I want to keep the accuracy work as well."
- Branch and starting commit: `agent/claude-rfi-update-2026-11-03`, cut from main at `3ebcfa2` (the merge of PR #15).
- Files/claims owned: documents only. No model or Unreal content changed.

## Changes

- **RFI.md:**
  - RFI-006 is answered by the owner.
  - New RFI-014, the garage door's size, header, track headroom, motor position and glass. A-3's 7'-1" opening against S-2's flush slab at 8'-0" bears on whether an overhead door has room for its tracks. The model's door fills the modelled 8'-0" opening.
  - New RFI-015, six E-1 symbols that land on windows F, G and E, at the bedroom 3 glazed bay, or past wall ends when placed on the model. These are taken from ACCURACY_FINDINGS.md, where S06b had recorded them as moves, but they were never on the question sheet.
  - RFI-010 gained M-1's condensing unit M1-006 drawn on A-2's drain A2-011, and P-1's solar riser stub in the parapet.
  - RFI-001 now records A-1's 3'-8" Door 1 opening (the model's, GF-35) against A-6's 3'-3" rough opening for a 3'-6" door.
  - New section "What each open item could mean on site": the site risk and the trades affected, for each open RFI.
- **D022:** the carport answer, the door's provisional modelling for S09, and the owner's confirmation of D010's deliverables and D011's accuracy scope.
- **Records:** STATUS, HANDOFF, CHANGELOG, manifest.

## Evidence

- Every RFI value comes from existing records: RFI.md, ACCURACY_FINDINGS.md (part b and S06b "Found while placing"), and the S06b session. No drawing was re-read in this session.
- **Review pass (code-reviewer):** it found the conflict M1-006 on drain A2-011 missing from the sheet; it is now in RFI-010.
  - It caught a misreading: the first draft said Door 1 could not fit its opening, but A-1's opening is 3'-8".
  - It also caught an overstatement: drain A2-015 sits on the porch roof A-2 draws (F-23), so it is not a drawing conflict.
  - All three are corrected. Every "conflict in drawings" row in ACCURACY_FINDINGS.md maps to an RFI.

## Validation

- `python3 scripts/check_project.py`, `test_handoff_policy.py`, and a review pass before the commit.

## Open questions

- RFI-014 and RFI-015 for the architect and engineer, alongside the other open RFIs. The owner forwards them.

## Next action

S09: add the glass garage door through the build scripts as the real design change, re-export the affected group, reimport, and write the update runbook.

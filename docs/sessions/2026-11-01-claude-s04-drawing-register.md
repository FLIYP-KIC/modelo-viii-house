# Session: plan S04, drawing register and RFI list

## Identity

- Date/time/timezone: 2026-11-01, evening, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5); macOS PDFKit through `swift` (Xcode 26.1.1) for page rendering and text.
- Human request and authorized scope: the owner said "continue on our build path". S02 is blocked until PR #1 merges, so this session ran S04, which depends only on S00. It is documentation only: no model, export or Unreal change.
- Branch and starting commit: `agent/claude-s04-drawing-register-2026-11-01` from the S01 commit (PR #4; stack #1 → #2 → #3 → #4).
- Files/claims owned: none. The source PDF was only read.

## Changes

- New: docs/DRAWING_REGISTER.md, docs/RFI.md and scripts/render_pdf_pages.swift.
- Updated:
  - DECISIONS.md: D016, the D012 finish-source clarification;
  - MODEL_REFERENCE.md: pointer to the register and the P-tag note;
  - BACKLOG.md: DRAW-001…005 rows;
  - the build-plan tracker and the S04 brief;
  - STATUS, HANDOFF and CHANGELOG.
- Page images and text went to ignored `work/drawings/`, about 13 MB, not committed. No crops were added; each RFI cites the sheet and page instead.

## Evidence

- **Rendering:** PDFKit read 19 pages. Pages 1, 13, 14 and 15 carry a 270° rotation flag, and 18 pages have extractable text. Page 12 (M-1) has none, so it was reviewed visually.
- **Sheet identity:**
  - The sheet IDs come from the T-1 index on PDF page 1 and match each page's title block.
  - The text-extracted labels P-1…P-9 turned out to be the plumbing legend's fixture tags. That corrects the plan's earlier assumption of nine plumbing sheets: there are three.
- **Sheets viewed visually:** T-1, A-1, A-2, A-3, A-6, A-7, P-1, M-1, E-1, S-1 and S-2. The others were indexed from their extracted text and title blocks: A-4, A-5, P-2, P-3, E-2, E-3, S-3 and S-4.
- **Quantified conflicts:**
  - Stair (A-7): 15 risers × 6 7/8" = 103.125" against an 8'-6" (102") floor-to-floor, so 1 1/8" over. The views are at 1/2" = 1'-0", with 11" treads and a landing at riser 7.
  - Areas (A-1): the m² column equals sq ft × 0.3048 for every row, e.g. 739.45 → 225.38. The correct conversion, × 0.092903, gives 68.70, and a total of 215.52 m² rather than 707.10.
  - Door schedule (A-6): door 1 is 3'-6" wide in a 3'-3" rough opening; door 4 is 3'-2" in a 3'-0" opening, as a sliding door.
- **Consistency checks that passed:**
  - S-1 overall 25'-2" × (2'-3" + 50'-2") = 52'-5", matching the v2 slab (7.6708 × 15.9776 m).
  - The A-6 window counts (D 13, E 2, F 3; A/B/C/G 1) match MODEL_REFERENCE.
  - Sheet size 2592 pt = 36 in at 72 pt/in, so 1/4" = 1'-0" gives 18 pt/ft, matching D002.
- **New scope facts:**
  - M-1 (mechanical, A/C) exists and was not in D011's list (OQ-1).
  - A-3 draws the side facades only as corner options (RFI-005).
  - A-3, E-1 and T-1 together suggest a carport door with a motor (RFI-006).
  - E-1 has no fixture schedule (RFI-007).
  - P-1 implies a rooftop solar water heater (RFI-010).
  - A-3 sets ground at −0'-8" below the first floor.

## Validation

- `python3 scripts/check_project.py`: see the final run. Document links in the new files are covered.
- The register has 19 rows, one per PDF page, with no gaps. Every RFI cites sheet and page.
- Not done, by design: room-by-room measurement, element counts and positions. Those are S05.

## Open questions

- RFI-001…RFI-010 for the architect remain open, with defaults stated in docs/RFI.md.
- The owner answered OQ-1…OQ-4 in this session (D017): model A/C units as generic; generic Puerto Rico site; show N.I.C. appliances as staging; follow the A-6 finish schedule (D016 confirmed).
- PR #1–#4 are open. S02 needs PR #1 merged.

## Next action

S05, the room-by-room accuracy audit. Build `scripts/room_audit.py` and `evidence/v3/room-expectations.json` from the register's sheets, then measure the v2 master without editing it, applying the RFI defaults. Separately, the owner can forward the RFI section of docs/RFI.md to the architect. The working copy is saved and no claim is held.

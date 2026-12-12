# Session: S20, the film without the white spots, and the map credit

## Identity

- Date/time/timezone: 2026-12-12, from about 00:10 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Shell, Git, Python 3 (numpy, scipy, Pillow), Swift with macOS
  AVFoundation and WebKit. Blender and Unreal were not opened.
- Human request and authorized scope: the owner's answer to step 5's question: "Add the credit first. Can you also put the
  draft film in as well", and why the final film has "more random white spots that move around" than the draft: "based on
  how we stitched it together or the photos that were taken?"
- Branch: `agent/claude-s20-handover-2026-12-10` (draft PR #30), in the worktree
  `.claude/worktrees/s12-interior-looks-19759c`.
- Files/claims owned: none.

## Changes

- **The white spots: the pictures, not the assembly.** Frames decoded from both films equal their pictures, so joining the
  pictures added nothing. S19's final pictures have the spots and the draft's do not: every 15th frame compared, about 5 to
  16 a frame in nine shots, about none in the others.
  - *What they are:* a soft white disc, 8.4 to 10.0 px wide in every shot, near or far, at the window and door frames'
    corners, centred on one very bright pixel. It comes and goes as the camera moves.
  - *Likely cause:* Unreal's bloom, at its default as the project never set it, spreads that pixel. The two renders differ
    only in the passes and the anti-aliasing: the draft has one pass with TSR, which holds the pixel down; the final has 16
    without. **This is read from the pictures and the settings; it was not tested in Unreal.**
  - *Corrected:* S19 logged them (LOOK-008) as the sky through hairline gaps, "no brighter than the sky", and its check
    for bright specks counted only single pixels, so it passed. The frames' joins need no change in Blender for this.
- **The repair** (new `scripts/repair_film_glow.py`, 21 tests): finds the discs in the difference between the final and
  the draft by their measured shape, follows each from frame to frame, and puts the draft's pixels there, with a feathered
  edge. 18,924 repairs in 1,962 of the 2,580 frames, and 93 in nine of the 11 stills. Three shots (the kitchen detail, the stair,
  the master bath) are S19's files unchanged: the tool mistook a tap's reflection, a glossy door and a wall's edge for spots.
- **The end card** gains "Map data © OpenStreetMap contributors (openstreetmap.org/copyright)" (`s18_shots.json`,
  CINEMATIC_PLAN.md; the test requires it).
- **The new film,** `Modelo-VIII-film-s20.mp4`: 219,989,659 bytes, SHA-256
  `f79157882e3df1e3dab226283e4e5e03bfd6166e22c11db49c92856ee1937d44`; same 14 shots, length and music. Not yet approved.
- **iCloud Drive:** new `renders/2026-12-12-s20/` (the film, 11 stills). The delivery folder now has the new film, the
  repaired stills, the draft film as `Modelo-VIII-film-draft-s19.mp4`, and a new summary PDF; 15 files and the checksum list. Its
  copy of S19's film was removed; that film, its stills and its draft are unchanged in `renders/2026-12-10-s19/`.
- DELIVERY.md, STATUS, HANDOFF, BACKLOG (LOOK-008, "Next improvements" 4 and 10), DECISIONS (under D069), CHANGELOG,
  README, the plan tracker and `project.json` (`film_candidate`) brought up to date.

## Unreal steps

None.

## Evidence

- [Before and after](../../evidence/release-2026-12/film-s20/corners-before-after.jpg),
  [the film's record](../../evidence/release-2026-12/film-s20/film-s20.json),
  [its decode report](../../evidence/release-2026-12/film-s20/film-s20-decode.json),
  [its contact sheet](../../evidence/release-2026-12/film-s20/film-s20-sheet.jpg),
  [the repairs per shot](../../evidence/release-2026-12/film-s20/repair-report.json),
  [delivery.json](../../evidence/release-2026-12/delivery.json).

## Validation

| Check | Result |
| --- | --- |
| The film and its proxy: every frame and the sound decoded | 10 of 10 checks each |
| The decoded film against its pictures | 56 frames, four a shot: mean difference at most 0.20 of 255 outside the title, no spot added |
| Spots left, by a counter separate from the repair tool's, every 5th frame | front 9.4 a frame to 0.0, bedroom 1 7.5 to 0.0, walk 4.3 to 0.03, kitchen 4.4 to 0.2, family 4.7 to 0.2, rear 7.4 to 1.4, master 11.2 to 2.1, living 14.5 to 2.7, dining 13.0 to 3.3; the strongest of what remains looked at: leaves, bottles, shadows and edges, no spots |
| Shimmer where the film was repaired | less frame-to-frame jitter than S19's film in all ten repaired shots; ten consecutive frames looked at in five shots |
| The stills | the repairs looked at corner by corner, up to six in each still; the aerial and the master bath are S19's files |
| The end card | looked at; every line inside the picture |
| The delivery folder | 15 of 15 files match `SHA256SUMS.txt`; the originals unchanged |
| The PDF | one US Letter page; looked at |

- `python3 scripts/test_repair_film_glow.py` (skipped in CI, which has no numpy), `test_cinematic_s18.py`,
  `test_film_cut.py`: pass. `python3 scripts/update_manifest.py`, then `python3 scripts/check_project.py`: PASS.
- Two independent code reviews: the first, before the final pass, found a failed run could pass for a complete one and thin
  bright lines could be erased; the second asked for size and name checks before writing. All fixed, with tests.
- **Not checked:** the film's motion and sound by watching (the owner's part; Claude cannot play video); the cause, in Unreal;
  that iCloud has finished uploading.
- The proxy (23.6 MB, `work/s20-film/final-proxy.mp4`) is not in Git yet; it goes in once the owner accepts the film.

## Open questions

- **Unexplained:** in the draft film the first wine bottle on the bar shelf is dark green (looked at in the living room and
  family room shots); in the draft's own pictures on disk, in the final and in the new film it is pale yellow. Nothing in
  the records explains it. It has nothing to do with the spots, and nothing was changed for it.
- LOOK-003, PERF-001 and the 19 open RFIs stay open; so does LOOK-008's render setting, for any later final render.

## Next action

Step 6: the owner watches `Modelo-VIII-film-s20.mp4` and accepts the release, or says what to fix (D070). Then the proxy goes
into Git, `project.json` points at the new film, and S20 is marked done. The tag and the merge of PR #30 wait for the owner's
word. No claim is held.

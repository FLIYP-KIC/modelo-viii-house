# Session: after the release, the main checkout and the film's frames

## Identity

- Date/time/timezone: 2026-12-12, from about 13:05 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5). Shell, Git, Swift. Blender and Unreal were not opened.
- Human request and authorized scope: "Yes, update it" (the project folder on the Mac), then "Also remove the 18GB of film
  frames".
- Branch: `agent/claude-s20-closeout-2026-12-12`, from `main` at `ea954a5` (`release-2026-12`).
- Files/claims owned: none.

## Changes

- The main checkout was fast-forwarded from `df6dbb5` to `ea954a5`. It was clean, and Unreal was closed.
- Three folders of frames were moved to the macOS Trash, not erased. The space is freed when the owner empties the Trash:

| Folder | Pictures | Size |
| --- | --- | --- |
| S19's draft, `work/s18-renders/20261209T231243Z-draft/` in the worktree `modelo-viii-s08-export-22a6ad` | 2,580 | 6.2 GB |
| S19's final, `work/s18-renders/20261210T010114Z-final/`, same worktree | 2,580 | 6.1 GB |
| S20's repaired frames, `work/s20-film/frames/` in `s12-interior-looks-19759c`; in the Trash as `ModelVIII-s20-repaired-frames` | 2,591, with 11 stills | 5.7 GB |

- Kept: S19's rendered stills (26 MB), both films' cut lists and reports in `work/`, and everything in iCloud.

## Unreal steps

None.

## Evidence

- [The film's record](../../evidence/release-2026-12/film-s20/film-s20.json), [delivery.json](../../evidence/release-2026-12/delivery.json).

## Validation

| Check | Result |
| --- | --- |
| Before removing: S19's film, its draft and S20's film in iCloud | each has its recorded SHA-256 |
| The delivery folder | 15 of 15 files match `SHA256SUMS.txt` |
| iCloud's own upload state | every file uploaded in the delivery folder and the S19 and S20 render folders |
| S20's stills | 11 of 11 equal to the iCloud copies |
| The folders removed | only PNG frames and `repair-report.json`, which is in Git; none was tracked by Git |
| The Unreal project after the update | unchanged since `ModelVIII-20261210T140513Z.zip` |

- `python3 scripts/update_manifest.py`, then `python3 scripts/check_project.py`: PASS, here and in the main checkout.

## Open questions

None new.

## Next action

None planned. [Next improvements](../BACKLOG.md#next-improvements) lists what could follow. To repair or re-cut the film, render
it again in Unreal first (S19: the draft took 17 minutes, the final about three hours). No claim is held.

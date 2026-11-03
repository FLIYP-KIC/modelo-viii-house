# Session: merge of PR #10–#13 and the Unreal backup cleanup rule (D020)

## Identity

- Date/time/timezone: 2026-11-02, night, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5).
- Human request and authorized scope: "Merge #10-#13", then "lets add a cleanup rule into our written rules for the project". This followed the owner's question about why S03 made two iCloud backups.
- Branch and starting commit: `agent/claude-archive-cleanup-rule-2026-11-02`, cut from main at `0c66d1f` (the merge of PR #13).
- Files/claims owned: no model or Unreal content changed.

## Changes

- **Merges:** PR #10–#13 were open, CI-green and mergeable. Each was retargeted to main and merged in order with a merge commit; branches were kept. main then had the same tree as the S03 head, and CI on main passed.
- **Rule:** D020 in DECISIONS.md, plus a rule in AGENTS.md.
  - **Keep:** the 3 newest Unreal archives, and every milestone (end of a plan phase, before a bulk change, before a hand-over).
  - **Prune:** move the rest to the macOS Trash, never deleting outright, and mark them `pruned_utc` in `unreal/archives.json`.
- **Script:** `scripts/archive_unreal.py` gained `--prune`, which acts only when the newest archive verifies, and `--milestone`. Two tests in `scripts/test_archive_unreal.py` cover them.
- **Record:** in `unreal/archives.json`, the existing entries gained `milestone`. `ModelVIII-20261103T000702Z.zip` (end of phase 0) is the first milestone.
- **Docs:** UNREAL_PROJECT, HANDOFF, STATUS (merge note), CHANGELOG, manifest.

## Evidence

- `python3 scripts/archive_unreal.py --prune` printed "Nothing to prune (D020 keeps them all)", because there are 3 archives.
- `--status`: unchanged since `ModelVIII-20261103T000702Z.zip`.
- Merge commits: #10 `641a938`, #11 `38d3e43`, #12 `5174507`, #13 `0c66d1f`.

## Validation

- `python3 scripts/test_archive_unreal.py`: 17 tests OK, 1 slow test skipped.
- **Code-reviewer pass:** no way was found for the newest archive or a milestone to be moved. All findings are fixed:
  - entries whose zip is not on this Mac were marked pruned anyway; they are now reported and left unmarked;
  - the Trash name fallback could overwrite; a numbered, non-overwriting name replaces it;
  - kept archives were not checked; they must now be present;
  - the record is saved after each move;
  - `--milestone` is rejected outside a new archive;
  - tests were added for a missing file, a Trash name collision and a missing kept archive.
- `ruff`, `check_project.py`, `test_handoff_policy.py` and /verify ran before the commit.

## Open questions

None.

## Next action

S08, the full-house export and import, in a new session.

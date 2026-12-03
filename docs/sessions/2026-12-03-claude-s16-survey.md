# Session: S16 step 1, the furnishing survey

## Identity

- Date/time/timezone: 2026-12-03 from 18:47 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), started from the S15 session to begin S16.
- Human request and authorized scope: start S16 (furnishing and virtual staging). First re-ask the owner the open
  street-lights question from S15 step 4 with the right figure, and correct the notes that still called PR #25 a
  draft. Then step 1, read-only, as S12–S15 began: what the plan's S16 asks for, the backlog items assigned to it, a
  proposed step list for the owner's approval. Nothing is built, downloaded or opened in Unreal before that approval.
- Branch and starting commit: `agent/claude-s16-furnishing-2026-12-03` from `main` at `cb68ba5` (PR #25's merge), in
  the worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad`; draft PR.
- Files/claims owned: none. No binary is edited in this step, so no claim is taken.

## Where the project stood

- `main` = `cb68ba5`: the owner merged PR #25 (S15 and its look fixes, D045–D049) on 2026-12-03. STATUS, HANDOFF and
  the build-plan tracker still called it a draft that "merges when the owner chooses"; this change corrects them.
- Unreal is closed, in the `day` look. `archive_unreal.py --status` in the main checkout: "ModelVIII is unchanged since
  the last archive, ModelVIII-20261203T222742Z.zip" (a milestone, recorded on `main`).
- Unreal's SceneImport assets read the FBX files of the S15 worktree `.claude/worktrees/s12-interior-looks-19759c`
  (since S13 step 2). Keep it until S16's first reimport, which starts with the no-change test
  (`import_house.py --reimport --only 10`) from this worktree.

## Changes

### The street lights (a note under D048)

The owner kept the three 5,000 lm street lights in S15 step 3 after being told they barely brighten the road. That was
wrong (S15 step 4, Corrections item 2): at twilight the asphalt under the near light reads 56 of 255 (red) against 20–23
away from it. The owner was shown the crop
([twilight-road-under-the-light.jpg](../../evidence/unreal/2026-12-01-s15-stills/twilight-road-under-the-light.jpg))
and asked, with four buttons: keep as built, dimmer (about 3,000 lm), brighter (about 8,000 lm) or off.

**Answer: "Keep as built".** The three cobra heads stay at 5,000 lm, lit only in `twilight`. `lighting.json`
`site_fixtures` is unchanged; nothing changes in Unreal. Recorded as a note under D048 in DECISIONS.md.

### The merged-PR notes

STATUS, HANDOFF, CHANGELOG, the build-plan tracker (S15's row: merged; S16's row: in progress) and `project.json`
(`next_milestone`, which still listed LOOK-004 and LOOK-005 as open; `status_updated`) now say PR #25 was merged on
2026-12-03 as `cb68ba5`, after D049.

No geometry, no Unreal content and no lighting data changed.

## Evidence

- The owner's answer, given in this session with the crop above.
- `gh pr view 25`: state `MERGED`, merged 2026-12-03T22:34:09Z, merge commit `cb68ba5`.

## Validation

- `python3 scripts/check_project.py` and `python3 scripts/check_project.py --base origin/main --head HEAD` before
  pushing (results in the PR).
- Not run: Blender, Unreal (nothing in them changed).

## Open questions

- None added by the street-lights answer. The survey's questions follow in this record.

## Next action

Step 1, the survey: read the plan's S16, the backlog items assigned to it (F-08, PR-09 appliance models, bedroom
furniture, staging), the existing staging and its sources, and write the proposed step list here for the owner's
approval.

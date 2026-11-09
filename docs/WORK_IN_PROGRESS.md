# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| Blender masters `assets/models/Modelo-VIII-reviewed-v3.blend` and `…-v3.1.blend`, and the `exports/house-v3.1` FBX files | Claude (Opus 5.5) | S11 F-30 fix (D027); `agent/claude-s11-living-kitchen-2026-11-05`, worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad` | 2026-11-09 10:40 AST | 2026-11-10 12:00 AST | [PR #20](https://github.com/FLIYP-KIC/modelo-viii-house/pull/20), [session](sessions/2026-11-08-claude-s11-finishes.md) |
| Unreal `unreal/ModelVIII` content: `/Game/House/Materials`, the `L_House` sub-levels (look-dev overrides) and group 09's imported assets (F-30 reimport) | Claude (Opus 5.5) | S11 step 3, finishes and F-30; `agent/claude-s11-living-kitchen-2026-11-05`, worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad` | 2026-11-08 15:00 AST | 2026-11-10 12:00 AST | [PR #20](https://github.com/FLIYP-KIC/modelo-viii-house/pull/20), [session](sessions/2026-11-08-claude-s11-finishes.md) |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

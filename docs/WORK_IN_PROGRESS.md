# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| Unreal `unreal/ModelVIII` content: `/Game/House/Staging` (new models and a material instance), the staging sub-level `L_House_Staging`, the staging import pipeline `/Game/House/Pipelines/Staging_GLTFAssets_CombineAll` | Claude (Opus 5.5) | S11 family-room staging (STAGE-001, layout B); `agent/claude-s11-living-kitchen-2026-11-05`, worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad` | 2026-11-11 15:16 AST | 2026-11-12 15:00 AST | [PR #20](https://github.com/FLIYP-KIC/modelo-viii-house/pull/20), [session](sessions/2026-11-11-claude-s11-family-room.md) |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

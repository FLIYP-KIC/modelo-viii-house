# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `assets/models/Modelo-VIII-reviewed-v3.blend`, `assets/models/Modelo-VIII-reviewed-v3.1.blend` (rebuilt by script) | Claude Code (Claude Opus 5.5) | S16 step 3, the appliances (D051), `agent/claude-s16-furnishing-2026-12-03` | 2026-12-05 11:15 AST (UTC−4) | 2026-12-05 23:00 AST (extended at 20:42, the backup and records still to do) | PR #26 |
| Unreal `unreal/ModelVIII` content in the main checkout (group 09's sub-level and meshes; the SceneImport assets re-pointed to this worktree by the no-change test) | Claude Code (Claude Opus 5.5), the owner running the lines | S16 step 3, group 09's reimport (D051), `agent/claude-s16-furnishing-2026-12-03`, worktree `.claude/worktrees/modelo-viii-s08-export-22a6ad` | 2026-12-05 11:50 AST (UTC−4) | 2026-12-05 23:00 AST (extended at 20:42, the backup and records still to do) | PR #26 |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

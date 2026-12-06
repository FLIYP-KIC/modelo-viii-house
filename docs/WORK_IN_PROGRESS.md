# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| Unreal project, main checkout `unreal/ModelVIII/` (content and levels, `L_House_Staging` first) | Claude Code (Opus 5.5), S16 step 5 session | S16 step 5: step 4's staging pieces and paintings into Unreal (D055), `agent/claude-s16-furnishing-2026-12-03` | 2026-12-06 09:36 AST | 2026-12-06 18:00 AST | Draft PR #26 |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

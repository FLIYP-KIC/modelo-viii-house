# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `unreal/ModelVIII` Content: L_House (its sub-level list), the new sub-level `L_House_Site`, `/Game/House/Site`, the three `MI_Site_*` instances | Claude (Claude Code) | S15 step 2, the site in Unreal; `agent/claude-s15-site-2026-11-27` | 2026-11-27 AST | 2026-12-01 (renewed 2026-11-30, Unreal opened) | PR #25 |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

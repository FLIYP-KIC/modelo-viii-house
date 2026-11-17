# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `unreal/ModelVIII/Content` (main checkout), the two v3 masters and `exports/house-v3.1/` | Claude Code (Opus 5.5) | S13 step 2: the exterior rebuild and its Unreal reimport (groups 01, 02, 03, 04, 05, 13), `agent/claude-s13-exterior-2026-11-17`, PR #23 | 2026-11-17 13:00 AST | 2026-11-18 18:00 AST | [step 2 session](sessions/2026-11-17-claude-s13-step2.md) |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| Unreal project `unreal/ModelVIII/` (main checkout): L_House, its sub-levels, new `/Game/House/Walkthrough/` assets | Claude Code (desktop app) | S17 walkthrough (TOUR-001), branch `agent/claude-s17-walkthrough-2026-12-06` | 2026-12-07 (AST, UTC−4) | 2026-12-07 22:00 AST | [PR #27](https://github.com/FLIYP-KIC/modelo-viii-house/pull/27) |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

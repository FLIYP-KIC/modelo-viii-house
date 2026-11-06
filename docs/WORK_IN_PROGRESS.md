# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `assets/models/Modelo-VIII-reviewed-v3.blend` and `-v3.1.blend` (rebuilt by scripts only) and Unreal `/Game/House` (sub-levels, look-dev materials, new staging sub-level and lights) | Claude Code (Opus 5.5) | S11 living/kitchen reference (LOOK-001), `agent/claude-s11-living-kitchen-2026-11-05` | 2026-11-05 14:44 AST | 2026-11-08 | this branch's PR |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

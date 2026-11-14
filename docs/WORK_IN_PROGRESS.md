# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| Unreal content in the main checkout (`unreal/ModelVIII/Content`: `/Game/House/Materials`, `/Game/House/Lighting`, `L_House` and its sub-levels `L_House_Lighting` and the group levels whose actor overrides change) | Claude | S12 steps 3-4, the looks and the room stills; `agent/claude-s12-looks-2026-11-13` | 2026-11-13 AST | 2026-11-14 | [session](sessions/2026-11-13-claude-s12-looks.md) |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

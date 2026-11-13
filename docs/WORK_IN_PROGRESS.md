# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `assets/models/Modelo-VIII-reviewed-v3.blend`, `assets/models/Modelo-VIII-reviewed-v3.1.blend` | Claude Code (S12 side session) | S12 step 2 rebuild (D037), `agent/claude-s12-interior-2026-11-12` | 2026-11-12 18:30 AST | 2026-11-13 12:00 AST | PR #21 |
| `unreal/ModelVIII/` content (main checkout) | Claude Code with the owner | S12 step 2 reimport, same branch | after the rebuild | 2026-11-13 12:00 AST | PR #21 |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

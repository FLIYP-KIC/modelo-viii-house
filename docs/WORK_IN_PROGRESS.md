# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `unreal/ModelVIII/Content/House/Maps/L_House.umap`, `L_House_Cinematics.umap`, `L_House_Lighting.umap` (the golden-hour look), new `Content/House/Cinematics/S18/*.uasset` (14 level sequences) | Claude Code (Claude Opus 5.5) with the owner running the scripts | S18 step 3, storyboard frames (`render_s18.py`); branch `agent/claude-s18-storyboard-2026-12-07` | 2026-12-07 22:41 AST | 2026-12-08 22:00 AST | PR #28 |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

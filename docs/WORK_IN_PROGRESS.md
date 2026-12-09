# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `unreal/ModelVIII/Content/House/Maps/L_House.umap`, `L_House_Lighting.umap` (the golden-hour look with the bedside lamps), `L_House_Staging.umap` (the table lamps' shade slot), `L_House_09_Fixtures.umap` (the vanity handles' instance), new `Content/House/Lighting/MI_LightFace_TableLampShade_1500nits.uasset` | Claude Code (Claude Opus 5.5) with the owner running the scripts | S19 step 2, the fixes before filming (LOOK-006, LOOK-007); branch `agent/claude-s19-film-2026-12-09` | 2026-12-09 17:35 AST | 2026-12-10 22:00 AST | PR #29 |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

# Work in progress and binary ownership

At bootstrap on 2026-10-30 there are **no active model-editing claims**. Repository packaging copied existing assets without changing the house design.

Before editing a binary, check this file and remote issues/PRs. Add a row or an issue linked here. Give the claim a check-in time; an expired time means check with the worker/owner, not permission to overwrite their work.

| Asset | Worker / agent | Task and branch | Started (timezone) | Next check-in | Coordination link |
| --- | --- | --- | --- | --- | --- |
| `unreal/ModelVIII` Content: `L_House_Site`, `L_House_Plants`, `/Game/House/Site`, `/Game/House/Plants`, the look-dev masters and instances | Claude (Claude Code) | LOOK-004 and LOOK-005, the wires and the plants; `agent/claude-s15-site-2026-11-27` | 2026-12-02 AST | 2026-12-05 | PR #25 |

These records do not enforce locks. Agents in separate clones can race. Serialize edits to the same .blend/.uasset/.umap and preserve independent alternatives when a collision occurs. Release claims in the finishing session record. Shared-scene collections inside a Blender file can affect multiple scenes; consider that ownership before editing.

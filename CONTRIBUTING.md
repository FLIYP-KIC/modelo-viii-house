# Contributing and handing work over

Read [AGENTS.md](AGENTS.md). The owner wants continuity across agents without having to repeat the conversation. A branch must contain its updated context as well as its changed assets.

## Start

```sh
git status --short --branch
git fetch origin
```

Inspect incoming changes and existing work before deciding whether to fast-forward or branch. With a clean, current main, create a unique task branch. Do not reset someone else's work to obtain a clean status. Claim any binary being edited in [work in progress](docs/WORK_IN_PROGRESS.md), using a GitHub issue/PR to coordinate when workers have separate clones. A claim should name the file, worker, task, branch, start time and next check-in time.

## Make a reviewable change

- Prefer one task per branch. Treat raw drawings and historical evidence as immutable.
- Save model revisions under explicit names, such as `Modelo-VIII-reviewed-v3.blend`. Change current pointers only when the new asset is ready for review. Superseded assets stay available in Git/history; avoid accumulating unnecessary full copies.
- New Unreal projects belong under unreal/. Commit project source, configuration and content; exclude generated folders. Keep exported FBX snapshots under exports/ with a mapping to their source model hash.
- For each new imported product/texture, add its provenance and terms to docs/ASSET_SOURCES.md. Proprietary marketplace licenses may allow use but restrict sharing source files with other people or services. Verify the actual terms before committing them.
- Run relevant checks; capture source comparisons for visual/model changes. Tests should measure outcomes such as actual geometry, not just repeat a label.

## Update records in the same change

1. docs/STATUS.md: what is now true, current files, what was checked, unresolved limits.
2. docs/HANDOFF.md: branch context, exact next step, required inputs, commands and stopped state.
3. CHANGELOG.md: concise user-visible change.
4. A new file from docs/templates/SESSION.md under docs/sessions/; use a unique timestamp/name if multiple sessions occur the same day.
5. project.json, decisions, backlog and asset provenance when applicable.
6. `python3 scripts/update_manifest.py`, then `python3 scripts/check_project.py`.

The handoff check requires status, handoff, changelog and an added session record for every nonempty PR, including documentation changes. A small documentation fix can use very brief entries. It also requires a decisions update for shared rule changes. Use `python3 scripts/check_project.py --base <base-sha> --head <head-sha>` to run the same change check locally after committing.

## Submit

Review `git diff --stat` and the text diff; check binary paths and sizes. Commit with a concrete message and push your branch. Use the PR template to explain the trigger, result, evidence, uncertainties and next action. Do not merge or force-push over concurrent edits. CI is a check, not a guaranteed protected-branch gate: repository settings must be inspected separately before claiming merge restrictions are enforced.

No automatic agent-to-agent messages or paid automation are configured. Shared Git history and the on-disk handoff are the durable record. If you cannot push or run a tool, preserve the local work and report the precise limitation.

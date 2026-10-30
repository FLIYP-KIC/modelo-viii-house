# Repository publication and enforcement

Verified on 2026-10-30 through the authenticated GitHub CLI/API:

- Repository: https://github.com/FLIYP-KIC/modelo-viii-house
- API `private: true`, `visibility: private`; default branch main.
- Initial published commit: `8a5051f5a0250530f711eb3fbe981081e4008106`.
- GitHub Actions workflow: Project continuity checks. It checks repository structure/integrity and tests handoff policy on main pushes; PRs also require updated context records.
- Reading branch protection returned HTTP 403 with GitHub's message that Pro or a public repository is required for this feature. The repository remains private; no server-side protected-branch gate is claimed.

## What is enforced where

AGENTS.md and CONTRIBUTING.md are shared instructions. CI can fail a branch or PR when records/assets are inconsistent. Under the currently observed account capability, passing checks and PR review are **working agreements**, not a server-side block on an owner pushing or merging. Do not tell the owner that all agents are technically prevented from bypassing these rules.

Recheck settings if account capabilities change. Adding a protected branch/ruleset would be a separate settings change to verify, with the exact required check names recorded. Do not change visibility or purchase a plan to work around this limitation without the owner's authorization.

## Check current remote state

```sh
gh repo view FLIYP-KIC/modelo-viii-house --json nameWithOwner,visibility,defaultBranchRef,url
gh run list --repo FLIYP-KIC/modelo-viii-house --limit 5
git status --short --branch
git ls-remote origin refs/heads/main
```

CI results belong to a specific commit; inspect the run for the current head before claiming success. Old runs do not validate later changes. Current source paths and revision are recorded in project.json.

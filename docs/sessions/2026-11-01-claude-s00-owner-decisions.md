# Session: plan S00, owner decisions and scope lock

## Identity

- Date/time/timezone: 2026-11-01, evening, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5).
- Human request and authorized scope: the owner asked to see the build plan and start Phase 0. This session is S00 only: ask the scope questions, record the answers. Nothing was installed, downloaded or modelled.
- Branch and starting commit: `agent/claude-s00-owner-decisions-2026-11-01` from `2119137` (PR #2 tip; stacked on PR #2 and PR #1, both open).
- Files/claims owned: none.

## Changes

- docs/DECISIONS.md: added D010 (deliverables and audio), D011 (engineer-sheet scope), D012 (finishes and site), D013 (storage and Unreal project location; resolves STORE-001) and D014 (budget and tool approvals).
- docs/BACKLOG.md: PLAN-001 accepted; STORE-001 decided; FIN-001 approach decided; SITE-001 illustrative; PIPE-001 and TOUR-002 notes updated.
- docs/build-plan/: status set to accepted, S00 tracker row marked done, a change-log row added, and S17's packaged-app step marked not needed.
- docs/TOOLING_SECURITY.md: the register notes the D014 approvals. Verdicts are unchanged, since reviews happen in S01.
- STATUS, HANDOFF and CHANGELOG updated. No geometry, export, Unreal content or project.json change.

## Evidence

The owner answered three multiple-choice rounds in the Claude Code app on 2026-11-01. The answers, verbatim option labels:

| Question | Answer |
| --- | --- |
| Deliverables | Cinematic video, Walkthrough, Still images (Shareable app not selected) |
| Video spec | 1080p, about 90 s |
| Engineer-sheet items | Light fixtures (E sheets), Plumbing fixtures (P sheets), Visible structure (S sheets) |
| Finishes | Drawings + proposals |
| Site | Illustrative for now |
| Storage | Archive + Git for config |
| Unreal project | Move to unreal/, add First Person |
| Budget | Free / CC0 only |
| S01 tools | Epic Unreal plugin + MCP, Re-review Blender MCP, MCP security scanner |
| Archive location | iCloud Drive |
| Audio | Music only |

The owner did not set the frame rate or the number of stills. D010 records the defaults (24/30 fps chosen in S18; four exterior views plus one per main room) and labels them as defaults.

## Validation

- `python3 scripts/check_project.py` and the PR continuity check: see the commit and PR.
- No Blender, Unreal or video checks apply.

## Open questions

- Before archiving in S02, check the free iCloud Drive space; the project is currently about 270 MB and will grow.
- FIN-001: actual product picks arrive over time. SITE-001: real lot data, if the owner supplies it later.
- PR #1 and PR #2 are open. S02 needs PR #1 merged.

## Next action

Run S01 (tool vetting and installation) per docs/build-plan/phase-0-foundations.md. The read-only reviews and the quarantine downloads are approved by D014. The `/plugin install` command must be run by the owner in Claude Code, or approved when an agent proposes it. S04 can start in parallel. The working copy is saved and no claim is held.

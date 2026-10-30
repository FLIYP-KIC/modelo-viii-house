# Handoff to the next agent

Updated: 2026-10-30. Last completed task: private-repository bootstrap, publication verification and shared working records. See [bootstrap session](sessions/2026-10-30-codex-repository-bootstrap.md) and [publication verification](sessions/2026-10-30-codex-publication-verification.md).

## Begin here

Read AGENTS.md and STATUS.md, inspect Git state, fetch if possible, and confirm the owner's next task. The repository's current files and project.json replace assumptions from an agent's private memory. Only continue changes the owner has authorized.

The next planned modeling milestone is a **one-room Blender → FBX → Unreal import/reimport proof**, followed by one photorealistic living/kitchen reference. See [ordered setup](BLENDER_TO_UNREAL.md). No Unreal project has been created or validated yet.

## Practical sequence

1. Run `python3 scripts/check_project.py` from the repository root. Inspect the canonical Blender file with `python3 scripts/run_blender_audit.py` if Blender is available. Record any skipped tool checks.
2. Check the installed Blender, UE, operating-system and graphics-tool versions; do not assume the previous Mac environment exists in another agent's workspace. Baseline was Blender 5.2.3 LTS on an M4 Mac mini with 16 GB memory.
3. Start from assets/models/Modelo-VIII-reviewed-v2.blend and its architectural scene. Work in a new revision/copy. Do not start from archive/v1/ or a clipped review scene.
4. Export a small bathroom plus a 1 m scale reference into exports/. Include evaluated curve fixtures as meshes in an export copy, preserve room/component separation and keep mapping records. Verify a metre becomes 100 cm, with correct facing and slab heights.
5. In Unreal, import with a reimport-capable scene hierarchy. Keep Unreal lighting/staging separate. Demonstrate a small Blender edit and reimport while retaining presentation materials; keep before/after evidence. Confirm collision permits door and stair access.
6. Save version/tool settings and evidence. Update the four handoff records, manifest and current pointers if applicable. Submit the branch for review.

## Do not lose these facts

- Three toilets intentionally face different directions; see MODEL_REFERENCE.md. The previous generic orientation caused a real error.
- Some tour geometry is shared between scenes inside one .blend; the two saved .blend files are not linked copies.
- Review scenes are clipped snapshots; regenerate them after architecture changes.
- The existing video is a staged concept assembled from multiple shots, not a continuous playable walkthrough.
- No finish palette, manufacturer fixture set, actual site orientation/survey, or Unreal integration has been approved as final.
- Historical scripts assume old machine paths and in-memory state. The archived snippets are not a complete rebuild recipe. Use the saved v2 model for continuation.

## Repository collaboration state

No ongoing binary editing claim is carried forward by the bootstrap. Read WORK_IN_PROGRESS.md and remote PRs before starting. Publication/private visibility was verified; the GitHub URL is recorded in project.json. The current private-account capability returned a Pro requirement for branch protection. CI and PR rules do not constitute a server-enforced merge block; see REPOSITORY_SETTINGS.md. Session documents deliberately avoid their own final commit hash; use Git history to obtain the actual final commit and CI result.

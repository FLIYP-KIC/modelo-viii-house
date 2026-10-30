# Session: private project repository bootstrap

## Identity

- Date: 2026-10-30, America/Puerto_Rico.
- Agent/tool: Codex desktop; exact model build not recorded.
- Request: create a new private GitHub repository for this house project and shared rules/documents so other agents can continue transparently.
- Starting state: the original workspace was not a Git repository; new repository assembled in a separate named folder. No model-editing claim needed for copied bytes.

## Changes

Collected the original PDF, vector extraction, current v2 Blender files, current video/previews/audio, v1 outputs, historical authoring snippets and audit evidence. Added canonical shared policy and small provider entry files, current status/handoff, decisions, backlog, source/provenance records, collaboration workflow and Blender-to-Unreal guide. Added repository checks, asset manifest, read-only Blender auditing and PR templates/CI. No house geometry or final finish selection was intentionally changed.

## Evidence

Prior notes and reports were read from the original project, then copied into archive/review-notes/ and evidence/. Source identity and owner confirmation are documented; no old private chat transcript or credential/configuration backup was uploaded. Checksums register exact copied bytes. New Blender audit reports identify their input file hashes.

## Validation

- Passed: `python3 scripts/run_blender_audit.py --output evidence/v2/bootstrap-master-audit.json` with Blender 5.2.3 LTS, 25 checks.
- Passed: `python3 scripts/run_blender_audit.py --model assets/models/Modelo-VIII-marketing-tour-v2.blend --output evidence/v2/bootstrap-tour-audit.json`, 25 checks.
- Passed: `python3 scripts/test_handoff_policy.py -v`, six real temporary Git-history scenarios.
- Passed: `python3 scripts/update_manifest.py` registered 54 files, then `python3 scripts/check_project.py` verified file structure, checksums, audit freshness, Python syntax and local document links. Publication/private visibility and remote CI are verified separately after pushing; Git/Actions establish those actual results. No Unreal execution or fresh full-video decode was performed during this packaging task; prior video evidence is preserved and copied assets are hash-checked.

## Open questions

Existing drawing, site, finish and Unreal questions remain in BACKLOG.md. Unreal installation/import/reimport has not been demonstrated. Archived scripts are not a supported clean rebuild. Branch protection is not asserted; shared policy/CI and server-side enforcement are different things.

## Next action

After publication, use HANDOFF.md for the next authorized modeling task: verify tools, prove one-room FBX/reimport and then develop a living/kitchen realism reference. No binary-editing claim remains active. The final commit and remote URL are discoverable through Git history and project.json; inspect Git/CI to establish actual publication status.

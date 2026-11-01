# Session: plan S05 part a, room-by-room accuracy audit

## Identity

- Date/time/timezone: 2026-11-01, night, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5); Blender 5.2.3 LTS in the background for the audit; Blender MCP read-only for the inventory; macOS PDFKit through `swift` for sheet crops.
- Human request and authorized scope: the owner said "continue on with the next steps" and asked to push all completed commits. All five session branches were already pushed with nothing outstanding, and CI was green on PR #1–#5. The scope is S05: measure the v2 master against the drawings without editing it.
- Branch and starting commit: `agent/claude-s05-room-audit-2026-11-01` from the S04 commit (PR #5; stack #1→#5).
- Files/claims owned: none. The v2 master was read only; its SHA-256 `56ac8340…` was identical before and after.

## Changes

- New scripts:
  - `scripts/room_audit.py` (Blender side, read-only);
  - `scripts/run_room_audit.py` (launcher, `--disable-autoexec`, outputs only under work/ or evidence/);
  - `scripts/render_pdf_region.swift` (crops a sheet rectangle at chosen pixels per point).
- New evidence:
  - `evidence/v3/room-expectations.json`: 117 checks, each citing its sheet and PDF page and naming the model faces measured;
  - `evidence/v3/room-audit-v2.json`: the results against v2.
- New docs: docs/ACCURACY_FINDINGS.md.
- Updated:
  - RFI.md: RFI-011;
  - BACKLOG.md: ACC-001;
  - VALIDATION.md: room audit section;
  - the build plan: S05 split, S05b inserted, tracker, change log, dependency graph;
  - STATUS, HANDOFF, CHANGELOG;
  - the manifest.
- Working files in ignored `work/`: the model inventory JSON, A-1 crops and audit runs.

## Evidence

- **Model inventory (v2, through MCP):** wall, slab, opening and fixture objects with world bounds. The model axes match A-1: +X left to right, +Y from the carport front to the rear.
- **Expected values:** read from A-1 at 3 px/pt crops (rear, middle and front of each floor), A-3 levels, A-6 sills and door types, and A-7 treads. Endpoints were mapped to model faces using the D002 plan mapping.
- **Cross-checks of every geometric "wrong" item** against `plan-vectors.json` (bold lines, in pdfplumber top-origin coordinates):
  - kitchen return wall drawn at x 4.468–4.570 m;
  - storage closet front wall drawn at y 6.401–6.553 m (x 5.535–7.518 m);
  - closet right wall drawn at x 6.781–6.882 m.

  The pier depth rests on the A-1 dimension string 10"; the grade, on A-3's −0'-8".
- **Results:** 95 ok, 8 wrong and 14 missing.
- **Corrections during the session:** two spec or matcher errors were fixed before the final run:
  - UF-32 measured the wrong face of the bedroom front wall;
  - presence checks now accept `<name> | …` part prefixes for fixture assemblies without a parent object.

  The first run's report was replaced; the final run is the evidence.
- **Door count:** a full count found ten type-6 doors on A-1 against nine in the A-6 schedule. Door 5 is not located on the plans. Recorded as RFI-011.

## Validation

- `python3 scripts/run_room_audit.py --output work/room-audit-v2.json`: RAN, 117 checks, and the master hash is unchanged.
- The checker reproduces the known-good values: slab 7.6708 m, upper floor 8'-6", roof 16'-11", window module openings. The existing `run_blender_audit.py` still covers WC facings and D/E/F counts; it was not re-run because no model changed.
- `python3 scripts/check_project.py`: see the final run before commit.
- Not checked (moved to S05b, listed in the spec's `not_checked`):
  - master bedroom depth;
  - A-5 details;
  - elevation heights;
  - structure;
  - E/P/M positions;
  - the corner option.

## Open questions

- RFI-001…005, RFI-010 and RFI-011 stay open with their defaults. ACC-001 tracks the fixes for S06.
- PR #1–#5 are open; S02 needs PR #1 merged.

## Next action

S05b: extend `evidence/v3/room-expectations.json` with the `not_checked` items and tabulate the E/P/M positions into `evidence/v3/element-positions.json`. Then S06 creates `Modelo-VIII-reviewed-v3.blend` and fixes F-01…F-13. The working copy is saved and no claim is held.

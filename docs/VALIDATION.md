# Validation and evidence

## Repository checks (Python 3.11+, no packages)

```sh
python3 scripts/update_manifest.py
python3 scripts/check_project.py
```

Update the manifest only after intentional changes to registered assets/evidence; review the diff. It records SHA-256 and bytes, not quality approval. check_project verifies required documents, safe existing project pointers, the complete registered inventory, matching hashes, Python syntax, local Markdown links and obvious forbidden credential files/token patterns in maintained text. It also requires passing model/presentation audit records whose input hashes match the current .blend files; changing a model requires fresh evidence and updated project.json validation pointers. CI verifies those records, not the actual execution or honesty of their author. The token scan is a narrow check, not a comprehensive secret detector.

For PR handoff checks after committing:

```sh
python3 scripts/check_project.py --base <base-sha> --head <head-sha>
```

Every nonempty PR must include changes to docs/STATUS.md, docs/HANDOFF.md and CHANGELOG.md plus a new session record with the template's required sections. Rule/adapter changes also require docs/DECISIONS.md. GitHub Actions runs this same check with read-only permissions. It does not enforce review/merge policy by itself.

Run `python3 scripts/test_handoff_policy.py -v` to exercise six temporary Git-history cases, including missing handoffs, incomplete records, rewritten history and undocumented rule changes. CI runs these policy checks too.

## Blender regression audit

```sh
python3 scripts/run_blender_audit.py
python3 scripts/run_blender_audit.py --model assets/models/Modelo-VIII-marketing-tour-v2.blend --output work/tour-audit.json
```

The runner discovers Blender from BLENDER_BIN, PATH, or the normal macOS application path. It runs in the background with automatic embedded scripts disabled, inspects the selected file and does not save it. Reports default to ignored work/. Promote a relevant report into evidence/<revision>/ with its input hash; then refresh the manifest.

Checks compare evaluated slab geometry, intended WC vectors AND actual tank-to-bowl mesh centres, primary basin presence, D/E/F glass panel counts and external image/linked-library availability. It records scenes, object counts and the input file hash. Missing dependencies fail the audit. These checks deliberately cover prior regression points; they do not prove all rooms or fixture products match drawings. A changed design may legitimately require an updated expected value, supported by a source reference and decision.

## Room audit (drawing dimensions)

```sh
python3 scripts/run_room_audit.py
python3 scripts/run_room_audit.py --model <revision.blend> --output work/room-audit-<rev>.json
```

This compares the model with dimension strings and element presence from the drawings, using the checks in `evidence/v3/room-expectations.json`. Each check names the cited sheet and PDF page and the model faces measured, using object bounds along X, Y or Z. Tolerance is ±1 cm.

- **Statuses:** `ok`, `wrong`, `missing` and `error`. Findings are results, not script failures. The launcher exits non-zero only if the audit could not run or an object named in the spec is missing.
- **Safety:** it opens the model in background Blender with auto-run scripts disabled and never saves it.
- **Limits:** a passing row means the model matches that dimension string; it says nothing about rooms or elements the spec does not cover. The spec's `not_checked` list states the gaps. On 2026-11-01 the v2 master gave 95 ok, 8 wrong and 14 missing (docs/ACCURACY_FINDINGS.md).

## FBX export checks

```sh
python3 scripts/run_fbx_export.py --spec exports/pipe001-powder-room/export-spec.json
```

The runner opens the master in background Blender with automatic scripts disabled, exports the spec's selection and never saves the .blend. It writes the FBX and a record under exports/. Checks cover selection, curve-to-mesh conversion, the FBX unit factor (100 cm per unit), the 1 m reference measured inside the file, the FBX model list, re-import into an empty Blender file with bounds within 1 mm, and an unchanged input hash. A Blender re-import shows the file is self-consistent; it does not show how Unreal reads it. FBX files embed an export time, so each run changes the FBX hash; refresh the manifest after a deliberate re-export.

## Unreal import checks

Inside the Unreal Editor, in the Output Log with the Cmd box selected:

```text
py "<repo>/scripts/unreal/pipe001_import.py"
py "<repo>/scripts/unreal/pipe001_verify.py"
```

The import script creates a new test level and refuses to run if it already exists; it imports without scaling or rotating. Run the verify script after the import notification finishes. It matches each mesh in the export record to exactly one actor (label compared ignoring case, spaces and punctuation). It compares world bounds against Blender's with Y negated and with Y kept, so the report shows which mapping Unreal used. It also checks the 1 m cube, the slab width and the powder toilet's facing. It writes work/unreal-pipe001-verify.json and saves nothing. Copy a passing report beside the export, as exports/pipe001-powder-room/unreal-import-check.json was. Bounds agreement proves placement and scale, not shading, materials, collision or reimport.

## Tool and download scans

```sh
python3 -I scripts/scan_quarantine.py ~/Tools/quarantine/<name>@<version> --output work/scan-<name>.json
```

This is step 5 of docs/TOOLING_SECURITY.md. It is offline and standard-library only, and it never executes the scanned files. It hashes every file and flags:

- scripts and executables;
- binaries;
- links leaving the folder;
- hidden or direction-changing Unicode;
- phrases aimed at an AI;
- URLs;
- long encoded blobs;
- code-execution or credential-touching calls.

A clean report means nothing obvious was found, not that the tool is safe; the reviewer still reads every flagged file. On 2026-11-01 a planted test folder triggered all six flag types. Keep scan reports in ignored `work/` and summarise them under `evidence/tooling/`.

## Visual and source review

After model edits, inspect affected plans/elevations and render before/after views. Check collisions, fixtures, door openings, stair headroom, glass and shadows. Regenerate clipped review scenes explicitly. Refresh the staged Blender file/video when affected. Store compact evidence and commands; leave frame sequences/cache output in work/.

After Unreal edits, record exact versions and import/export settings; validate units, axes, geometry, missing materials, opening-preserving collision and an actual edit/reimport cycle. Record hardware/settings and measured performance for interactive claims. Repository CI does not install or run Unreal.

For video, use FFmpeg to decode the entire result and inspect a frame/contact sheet from every shot. Record dimensions, duration, codec, frame rate and audio. The historical v2 report is in evidence/v2/video-validation-v2.json; its successful decode applies to the file hash registered at bootstrap, not arbitrary future videos.

Use `passed`, `failed`, `not run` or `blocked` for every reported check, with an explanation. A screenshot alone is not a dimensional check; a successful script alone is not a visual approval.

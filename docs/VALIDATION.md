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

This compares the model with dimension strings and element presence from the drawings, using the checks in `evidence/v3/room-expectations.json`. Each check names the cited sheet and PDF page and the model faces measured, using object bounds along X, Y or Z (`min`, `max` or `center`). Tolerance is ±1 cm unless a check sets its own `tolerance_m`.

- **Element positions (EP-01):** each placed element is compared with its table row within ±5 cm. Wall items are compared only along their wall, since a symbol's offset from the wall is diagrammatic. Items moved to fit (over glazing, past a wall end, inside the parapets) are listed as `unchecked_axes`.
- **Statuses:** `ok`, `wrong`, `missing` and `error`. Findings are results, not script failures. The launcher exits non-zero only if the audit could not run or an object named in the spec is missing.
- **Safety:** it opens the model in background Blender with auto-run scripts disabled and never saves it.
- **Limits:** a passing row means the model matches that dimension string; it says nothing about rooms or elements the spec does not cover. The spec's `not_checked` list states the gaps. On 2026-11-01 the v2 master gave 95 ok, 8 wrong and 14 missing in part a, and 123 ok, 24 wrong and 19 missing over all 166 checks after S05b (docs/ACCURACY_FINDINGS.md).

## Engineer-sheet element positions

```sh
swift scripts/extract_pdf_vectors.swift "assets/plans/Modelo VIII PDF - Santa Isabel.pdf" 13 work/vectors/page-13.json
python3 scripts/tabulate_sheet_elements.py
```

Run the first command for PDF pages 2, 3, 9, 12, 13 and 14 (A-1, A-2, P-1, M-1, E-1, E-2). It dumps each page's vector paths, with the page rotation applied, using macOS CoreGraphics; nothing is downloaded. The second command writes `evidence/v3/element-positions.json`.

- **Registration:** before tabulating, the script matches each E, P and M floor plan's wall lines against A-1 at the stored offset. It stops if fewer than 100 lines match or the median drifts by 0.1 pt or more. The A-2 and M-1 roof plans are anchored on their outer roof lines.
- **Detection:**
  - light outlets, receptacles, junction boxes, smoke detectors, low-voltage outlets, A/C outlines, roof drains and splash blocks come from the vectors;
  - switch-box centres come from a template match that was checked by eye;
  - the plumbing items, the meter and the load centre were read from gridded crops.
- **Limits:**
  - the sheets are diagrammatic, so positions carry ±5 cm and a `per <sheet>` label, and no heights except E-1 note E;
  - room names on the open ground floor are approximate near the label boundaries;
  - the room audit checks these elements' presence, not their positions, until S06 places them;
  - the file records its generation time, so a deliberate re-run changes its hash: refresh the manifest afterwards.

## v3 build

```sh
python3 scripts/run_build_v3.py --previews assets/previews
python3 scripts/run_build_v3.py --force --previews assets/previews
```

The first command builds `assets/models/Modelo-VIII-reviewed-v3.blend` from the v2 master; the second rebuilds it after a change to `scripts/build_v3.py`.

- **Safety:** the launcher opens the source in background Blender with automatic scripts disabled, never saves it, refuses an output equal to the source, and fails if the source's SHA-256 changes during the run.
- **What `scripts/build_v3.py` does:**
  - applies each correction as a named step (F-01…F-06, F-14…F-22), tagging every changed object with `fix_ref`;
  - rebuilds the two clipped review scenes, using the method of the archived v2 render script;
  - places the engineer-sheet elements from `evidence/v3/element-positions.json` (`scripts/place_elements.py`), finding each wall, ceiling, floor or roof surface from the geometry;
  - purges data no scene uses before saving;
  - with `--previews`, renders `house-<floor>-floor-v3.png` with Cycles at 32 samples;
  - writes `evidence/v3/build-v3-record.json`, with every change's bounds before and after and both file hashes.
- **Not reproducible byte for byte:** saved .blend files differ between runs. After a deliberate rebuild, re-run both audits and refresh the manifest.

## Export readiness and format test

```sh
python3 scripts/run_build_v3.py --stage export --force
python3 scripts/run_format_test.py
```

- **Export stage:** writes v3.1 and `evidence/v3/export-prep-record.json`. The record shows the name mismatches left (expected 0), the meshes without UVs left (expected 0), any flipped faces and non-manifold walls, the walls under 10 cm and the curves left for export conversion.
- **Format test:** exports collections 06 and 09 of the master (09 has the parented fixture parts) as FBX and as USD into `work/format-test/`. It re-imports each into an empty session and compares the following with the source, writing `evidence/v3/format-test-record.json`:
  - names and materials;
  - UV bounds and parents;
  - custom properties, on the objects that carry them;
  - bounds.

  It also writes `source-objects.json` (each mesh's names, materials, parent and bounds) beside the exports. `--edit` first applies S07b's Blender edits in memory: two walls moved 10 cm, one wall's mesh raised 5 cm. It writes to `work/format-test/edited/` by default, with the record inside it, and lists the edits in `edits.json`. The launcher refuses an edited export into `work/format-test` or a plain one into `work/format-test/edited`.
- **Unreal format test (S07b):** first make the plain and the edited exports (HANDOFF.md lists the commands). Then, in the Unreal editor's Output Log (Cmd), run `py "<repo>/scripts/unreal/s07b_format_test.py" --reset`.

  For each pass (FBX default, FBX with "Preserve Editor Changed Properties", USD), the script:
  - imports into a new level under `/Game/Tests/S07b`;
  - matches every source mesh to one actor;
  - compares bounds with Blender Y negated; `bounds_within_tolerance` is true when every matched mesh is within 0.5 cm. It also compares asset names, slot names, parents, UVs and collision;
  - makes six Unreal-side edits (`UNREAL_EDITS`: material override, 50 cm move up, mesh-slot material), each on an object whose Blender change is known, swaps in the edited export and reimports;
  - reports, for each edited object, its bounds change and whether the Blender change arrived and the Unreal edit survived (null when the edit could not be made). It also gives the level actor counts, the unchanged asset paths and the drift of the unedited objects. The six edited objects are left out of that drift; they are judged by their change from the first import instead.

  The script stops first if a level outside `/Game/Tests/S07b` has unsaved changes, because each pass opens a new level.

  The full report goes to `work/format-test/unreal-format-test.json`. `evidence/v3/unreal-format-test.json` is its summary, without the per-actor rows, plus input hashes. Interchange may show "Unable to Check Out From Revision Control" dialogs, and each needs an OK. The USD pass needs the USD Importer plugin.
- **Trial builds:** a build with `--output` under work/ writes its record beside it in work/ unless `--record` is given. Each stage can only write its own model (`v3` or `v3.1`) or a file under work/.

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

For the v3.1 export and any later import, use `import_fbx_scene.py` and `apply_mesh_rules.py` (the steps are in BLENDER_TO_UNREAL.md, "Reimport procedure"). `pipe001_verify.py --record <record> --output work/<name>.json [--allow <label prefixes>]` checks any export record, with these extra checks:
- when the record's spec sets `stable_mesh_names`, each actor's static mesh asset must carry its mesh's name;
- every level actor with a static mesh must belong to the record, apart from `--allow` prefixes such as staging.

`apply_mesh_rules.py --content <folder> --check` reports each mesh's collision complexity, door-leaf collision and Nanite state without changing anything, and lists meshes that break a rule. S03's reports are in `exports/pipe001-powder-room-v3.1/`. With `"stable_mesh_names": true`, `run_fbx_export.py` adds three checks:
- every exported mesh's data is named after its object;
- the FBX geometry names equal the mesh object names, with no duplicates;
- the names stay unique once Unreal replaces other characters with `_`.

The first PIPE-001 import script creates a new test level and refuses to run if it already exists; it imports without scaling or rotating. Run the verify script after the import notification finishes. It matches each mesh in the export record to exactly one actor (label compared ignoring case, spaces and punctuation). It compares world bounds against Blender's with Y negated and with Y kept, so the report shows which mapping Unreal used. It also checks the 1 m cube, the slab width and the powder toilet's facing. It writes work/unreal-pipe001-verify.json and saves nothing. Copy a passing report beside the export, as exports/pipe001-powder-room/unreal-import-check.json was. Bounds agreement proves placement and scale, not shading, materials, collision or reimport.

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

For video, use FFmpeg to decode the entire result and inspect a frame/contact sheet from every shot. Where FFmpeg is not installed (this Mac, S11), `scripts/encode_clip.swift` writes the MP4 with macOS AVFoundation and decodes every frame back with AVAssetReader; it fails unless the frame count, size and duration match, and draws the contact sheet from the decoded frames (it reads no audio: the S11 clip has none). For the S19 film, `scripts/assemble_film.swift` does the same with sound: it decodes every video frame and the whole AAC track back and fails unless the frame count, size, both lengths, the channels and sample rate match, the sound is heard, the first frame is black and the end card shows its text (S19 step 3). Record dimensions, duration, codec, frame rate and audio. The historical v2 report is in evidence/v2/video-validation-v2.json; its successful decode applies to the file hash registered at bootstrap, not arbitrary future videos.

Use `passed`, `failed`, `not run` or `blocked` for every reported check, with an explanation. A screenshot alone is not a dimensional check; a successful script alone is not a visual approval.

# Session: S20 step 1, the final QA and handover survey

## Identity

- Date/time/timezone: 2026-12-10 from about 10:15 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), started as a side session by the S19 session. Shell, Git,
  Python 3. Blender and Unreal were not opened, and no asset was changed.
- Human request and authorized scope: after PR #29 (S19) was merged at the owner's request, the next action in
  HANDOFF.md was S20, final QA, delivery and handover. The S19 session asked for step 1 only: a read-only survey of
  what S20 must deliver, where each deliverable is now, what QA the plan asks for and every item a handover must state
  as open, ending in a proposed step list for the owner's approval. Nothing past step 1 before the owner answers.
- Branch and starting commit: `agent/claude-s20-handover-2026-12-10` from `main` at `df6dbb5` (PR #29's merge), in
  the worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Files/claims owned: none. No binary was edited, so no claim was taken (WORK_IN_PROGRESS.md is empty).

## Changes

- Wrote this survey. Updated STATUS.md, HANDOFF.md, CHANGELOG.md, the build plan's S20 row (in progress) and
  project.json's `status_updated` and `next_milestone` (it still described S19 as in progress).
- No script, model, Unreal content, look, staging or iCloud file changed.

## Unreal steps

None. Unreal stays closed and unclaimed in this step.

## Where the project stood

- `main` = `df6dbb5`: S00–S19 are done and merged. The final film was approved on 2026-12-10 (D068); the milestone
  backup `ModelVIII-20261210T140513Z.zip` is in main's `unreal/archives.json`.
- S20 depends on S17 (done, D060) and S19 (done, D068): both met.

## What S20 must deliver

From `docs/build-plan/phase-4-cinematic.md` (S20, size M, owner gate: acceptance) and D010:

| Plan item | What it means here |
| --- | --- |
| Goal | A verified, documented, archived release that any future agent or person can open, understand and update |
| Task 1, every check | The Blender master and room audits on v3.1; the full-house Unreal check (`verify_house.py`); `check_project.py`; the video validation. Results in `evidence/<release>/release-checks.json` |
| Task 2, the accuracy statement | STATUS.md says what is `verified against source`, what is `provisional`, which RFIs are open and what is `staging`; no construction certification |
| Task 3, the package | The video, the stills, the walkthrough build only if asked (D010: no packaged app), a one-page summary for the owner; the Unreal project archived with a **restore test**: reopened from the archive on a clean path and the verify script run |
| Task 4, the final docs | README.md "What is established", project.json `stage`, the plan tracker closed; a Git tag if the owner wants |
| Task 5 | A "next improvements" list in BACKLOG.md |
| Exit | The owner's acceptance, recorded in DECISIONS.md |

D010's three deliverables: a cinematic video (1080p, about 90 s, music only), an in-editor first-person walkthrough
(no packaged app) and a set of stills (D061/D062: four exterior views and seven rooms).

## Where each deliverable is now

All rows checked today by reading or hashing the files; nothing was moved or renamed.

| Deliverable | Where it is | Checked today | State |
| --- | --- | --- | --- |
| The film (TOUR-002) | iCloud Drive `Modelo VIII Unreal archives/renders/2026-12-10-s19/Modelo-VIII-film-s19.mp4`, 219,827,214 bytes | SHA-256 `0f740b2b…c779c`, the same as `evidence/v3/video-validation.json` | Approved by the owner (D068). Small proxy in Git: `evidence/v3/s19-step6/s19-step6-final-proxy.mp4` (23.6 MB); contact sheet beside it |
| The 11 stills | iCloud Drive `…/2026-12-10-s19/stills/` (four exterior, seven rooms, PNG 1920 × 1080) | All 11 byte for byte the same as the rendered frames in the S19 worktree's `work/s18-renders/20261210T041257Z-stills/` | Approved with the film (D068). Their SHA-256 hashes are **not written in Git** (step 6 recorded only that they matched); the `work/` copies are the only other copy |
| The walkthrough (TOUR-001) | In the Unreal project: Play in `L_House` (`BP_Walker` under `GM_Walkthrough`); the owner's recorded walk in iCloud `…/renders/2026-12-07-s17/s17-walk-20261207-1602.mov` | Recording's SHA-256 `20f54ff6…7b5eb2`, as the S17 step 6 record says | Done (D060). Unreal opens on the Third Person starter level (`Config/DefaultEngine.ini` `EditorStartupMap`), so a person must open `L_House` before pressing Play; no document says so in one place |
| The Unreal project | Milestone backup `ModelVIII-20261210T140513Z.zip` in iCloud `Modelo VIII Unreal archives/` (759,380,894 bytes, 1,915 files, SHA-256 `5208bf53…8dbf9a`) | On this Mac; its record is in main's `unreal/archives.json` | Verified when made (S19 step 7). **Never restored to a clean path and reopened**: S02 tested a restore of the first 77 MB archive (identical file tree) but did not open it in Unreal |
| The Blender master | `assets/models/Modelo-VIII-reviewed-v3.1.blend` | SHA-256 `08169390…`, the same as the audits' input | Master audit 25/25 passed and room audit 287 ok, 1 wrong (ST-02, RFI-003) of 288, both on 2026-12-05 against this exact file |
| Earlier deliverables | S11's 1080p clip and stills in iCloud `…/renders/2026-11-10-s11/`; S15's 24 and S16's 28 stills as sheets in `evidence/unreal/` | Listed | Approved earlier (D031, D048, D057); the release's stills are S19's 11, the set D061 and D062 chose |

Found in the delivery folder and not in any record: `…/2026-12-10-s19/Modelo-VIII-Film-Draft-Render.mp4`
(220,403,999 bytes, put there on 2026-12-10 at about 10:14). Its SHA-256 `fce2afac…1359f` is byte for byte the draft
film of S19 step 4 (`work/s19-film/draft.mp4`), not the final film. Probably the owner copied it there; it is left
untouched until the owner says what it is for.

Stale pointers to the old presentation: project.json's `current_video` still names the 60 s, 720p v2 concept video
(`assets/video/Modelo-VIII-walkthrough-v2.mp4`) and `presentation_model` the v2 tour `.blend`, which predates every
v3 correction; README.md and STATUS.md "Current assets" do the same.

## The QA the plan asks for, and where it stands

| Check | Tool | Last result | Proposed for S20 |
| --- | --- | --- | --- |
| Repository check | `python3 scripts/check_project.py` | Passed today on `main` (repository files, asset hashes, Python syntax, document links) | Run again for the release record |
| Offline tests | 17 `scripts/test_*.py` (CI runs all 17) | Passed in CI on `main` after PR #29's merge (run 48564302832, read with `gh run list`) | Run all 17 on this Mac for the record |
| Blender master audit | `python3 scripts/run_blender_audit.py` (background Blender, auto-run scripts off, never saves) | Passed 25/25 on 2026-12-05, same file hash | Run again on v3.1 for the record (no Blender window; nothing saved) |
| Room audit | `python3 scripts/run_room_audit.py --model assets/models/Modelo-VIII-reviewed-v3.1.blend` | 287 ok, 1 wrong (ST-02, waits on RFI-003) of 288 on 2026-12-05 | Run again; ST-02 stays `wrong` with its RFI |
| Full-house Unreal check | `verify_house.py --allow "Staging" "Lighting" "Render" "Site" "Plants" "Film"` inside Unreal | 19/19 last in S16 step 5 (1,036 mesh actors); in S19 step 2 it ran without `Site` and `Plants` in its allow list and failed only on those 200 actors (18/19) | Run with the full allow list, in the restored copy (one run covers task 1 and the restore test) |
| Video validation | `evidence/v3/video-validation.json` (made by `assemble_film.swift`) | 13 checks passed; "judged by watching" `not run` in the record, though the owner watched and approved (D068); its `status` still reads "awaiting the owner's approval (S19 step 7)" | Re-hash the film, stills and walk recording; record the owner's watch from D068; correct the status line |
| Restore test | `python3 scripts/archive_unreal.py --restore <zip>` restores only into its own checkout's `unreal/ModelVIII` and refuses if `Content/` exists | Never done for a full archive | A clean Git worktree from `main` at a separate path (its `unreal/ModelVIII` has no `Content/`), the S19 milestone restored into it, opened by the owner in Unreal, `L_House` opened, the check run; the copy then moved to the Trash |
| Release record | `evidence/<release>/release-checks.json` | Does not exist | Written from the rows above, each `passed`, `failed`, `not run` or `blocked` |

## Records found out of date (to correct in S20)

| Where | What it says | What is true |
| --- | --- | --- |
| STATUS.md, top paragraphs | "19 of them are `approved`, 6 still `proposed`" (the looks) | `unreal/lookdev/materials.json` today: 27 `approved`, 20 `proposed`, 14 `staging`. 18 of the 20 `proposed` are the site's and plants' instances (13 `MI_Site_*`, 5 `MI_Plant_*`), whose looks the owner approved in pictures (D046–D049) but whose labels were never changed (**correction, step 4:** D048 and D049 keep them `proposed` on purpose, as "from public maps, not surveyed"; see D069); the other two are `MI_Ground_Illustrative` (S10's placeholder, unused since S15's own ground) and `MI_Metal_ApplianceDark` (the appliances, meter, condensers and solar heater) |
| Build plan tracker | S12's row "in progress … step 3, the looks, next"; the header "Next are S02 and S07b" | S12 is done (D039, 2026-11-16); every session up to S19 is done |
| project.json | `stage` `v3.1_lookdev_foundation`; `current_video` and `presentation_model` the v2 files | Phase 4 is done but for S20; the approved film is S19's |
| README.md "What is established and what is next" | "the powder room has been imported … no Unreal project is committed" | The whole house is in Unreal with the film, walkthrough and stills approved |
| STATUS.md "Current assets", "Limits", "Next milestone" | The v2 video as current; S11 as the next milestone | As above |
| `evidence/v3/video-validation.json` | `status`: "awaiting the owner's approval (S19 step 7)" | Approved, D068 |
| UNREAL_PROJECT.md | No "how to open the house and walk it" steps | Needed for a handover: launch, open `L_House`, Play; the editor needs about 9–11 GB of the 16 GB |

## What a handover must state as still open

Nothing below is fixed by default in S20; each stays open, written into the release's accuracy statement and the
"next improvements" list, unless the owner picks it.

### Backlog items still open

| ID | What it is | Does it show in the delivered film or stills? |
| --- | --- | --- |
| LOOK-008 | Faint light spots where window and door frame pieces meet (sky through hairline gaps) | Yes, faintly, in the rooms and on the front window; fixing it means closing the joins in Blender, reimporting and re-rendering the shots that show them (hours) |
| LOOK-003 | A faint band at rows 216 and 864 of 1,080 in editor pictures | No: not in the 2,580 draft frames (S19 step 4), so it belongs to the editor's capture, not the film; still unexplained |
| PERF-001 | Speed with every inside light on: 13.6–24.5 fps in Play (S16) | No (the film is rendered offline); it affects the walkthrough only if someone walks with every light on |
| DRAW-001…004 | Drawing conflicts: door sizes, stair risers, the front glazing and roof junction, area totals | Model keeps each RFI's stated default, `provisional` |
| DRAW-005 | Engineers' sheets: E-3 mounting notes, S-3 beams and S-4 notes still unread | Visible elements are placed (±5 cm, `per E-x`); hidden services out of scope (D011) |
| ACC-001 | All findings fixed but ST-02, the carport opening's height (RFI-003) | Room audit's one `wrong` row |
| SITE-001 | The lot from the owner's pin and public maps; not surveyed; neighbours illustrative | The end card says so |
| FIN-001 | No finish or fixture products chosen; finishes `proposed` after the A-6 types (D012, D016) | The end card says "proposed finishes" |
| DETAIL-001 | Roof falls (F-56) unbuilt; square counter edges; generic fixture products | Roof falls are not visible in the film |
| PIPE-002 | The rebuild from a clean checkout on another machine, and a reimport from a different path, are unproven | The restore test (step 3) covers part of it: reopening the Unreal project elsewhere |
| IMPORT-002 | Import normal warnings inspected visually only in some areas | No fault seen in the approved pictures |
| PIPE-001 exceptions | Door 7 walk solved by TOUR-001; the rest is IMPORT-002 and PIPE-002 | — |

### Owner's open choices carried from S19

- The living room still stays as rendered (its window edges show a faint dotted line when enlarged); the film's frame
  104 can replace it if the owner asks (D068).
- The unrecorded draft film copy in the delivery folder (above).

### Requests for information still open

Of the 20 architect RFIs, 19 are open; RFI-006 is answered (the glass garage door, D022). The owner questions OQ-1…OQ-4 are
answered (D017). Each keeps its stated default, labelled `provisional`.

| ID | The question, in short | Construction risk (RFI.md) |
| --- | --- | --- |
| RFI-001 | Door 1 and door 4 sizes against their rough openings | Framer, door supplier |
| RFI-002 | Stair risers do not add up to the floor height (1 1/8" over) | Stair contractor |
| RFI-003 | Front glazing heads, right-side volume, carport opening height, front band | Structure, facade |
| RFI-004 | The area table's square metres are wrong (×0.3048) | Sales, permits |
| RFI-005 | Side elevations drawn only as corner-lot options | Architect, permits |
| RFI-007 | No light-fixture schedule (types, output, colour) | Electrician |
| RFI-008 | Front facade tile "selected by developer" | Tile supplier |
| RFI-009 | Finish products not named | Contractor |
| RFI-010 | Roof solar heater and A/C condensers: sizes and places | Roofer, HVAC, structure |
| RFI-011 | Door count and door 5's place | Door supplier |
| RFI-012 | Six A/C units, four A/C circuits | Electrician, HVAC |
| RFI-013 | Kitchen–stair wall 5" or 6" | Framer, cabinets |
| RFI-014 | Garage door size, header and track headroom | Structure, door supplier |
| RFI-015 | Five electrical symbols on windows or past wall ends | Electrician |
| RFI-016 | Stair guards' type, height and finish | Architect, metalworker |
| RFI-017 | Master bath: written dimensions 4" short of the drawing; wall tile extent | Mason, tile setter |
| RFI-018 | Closet doors: glass or mirror | Door supplier |
| RFI-019 | Window D's operation and window C's width | Window supplier |
| RFI-020 | The carport's open 9'-0" side with a garage door across the front | Architect, owner |

## Proposed S20 step list (for the owner's approval)

Defaults are in bold; each is the owner's choice.

| Step | What happens | Who does it | Unreal or Blender? |
| --- | --- | --- | --- |
| 1 | **This survey** (done) | Claude | No |
| 2 | **The offline checks**: `check_project.py`, the 17 offline tests, the Blender master and room audits on v3.1 (in the background, nothing saved), the film, stills and walk recording re-hashed (the stills' hashes written into Git for the first time); results in **`evidence/release-2026-12/release-checks.json`**, the Unreal rows left for step 3 | Claude | Blender in the background only, no window |
| 3 | **The restore test and the Unreal check**: a clean copy of `main` in a separate folder, the S19 milestone backup restored into it; the owner opens that copy in Unreal (the first opening may take a while), opens `L_House`, runs **one line, `verify_house.py` with the full allow list**, and **walks a few steps in Play**; then quits. The copy goes to the Trash. The owner's own project is not opened or changed, so no new backup is needed | The owner runs Unreal; Claude prepares and checks | Unreal, on the copy only |
| 4 | **The accuracy statement and the records**: a short "release" section at the top of STATUS.md (verified against source, provisional, open RFIs, staging); README.md's "What is established" rewritten; project.json's `stage` and pointers set to the S19 film; the plan tracker's stale S12 row and header corrected; `video-validation.json`'s status corrected; **the 18 site and plant looks relabelled `approved` where D046–D049 record the approval** (data only, nothing changes in Unreal); "how to open the house and walk it" added to UNREAL_PROJECT.md; a **"next improvements" list** in BACKLOG.md | Claude | No |
| 5 | **The delivery package**: one folder in iCloud, **`Modelo VIII Unreal archives/delivery/2026-12-release/`**, with copies of the film, the 11 stills, the walk recording, a **one-page summary** (also in Git as `docs/DELIVERY.md`, and as a PDF made with the Mac's own tools) and a checksum list. The originals stay where they are. **The draft film copy is left out** of the package | Claude, the owner reviews the summary | No |
| 6 | **The owner's acceptance** (the plan's gate): recorded as D069; S20 and the plan done; **a Git tag `release-2026-12` on `main` after the merge**, if the owner wants one. The PR stays a draft until the owner asks to merge | The owner | No |

The other defaults:

- **No packaged walkthrough app** (D010).
- **Unreal keeps opening on its starter level**; the summary and UNREAL_PROJECT.md say how to open the house. (The
  alternative: make `L_House` the editor's start map, a one-line config change, at the cost of a slower start.)
- **The open items stay open** and are listed, not fixed, in S20 (LOOK-008, LOOK-003, PERF-001, RFI-020 and the
  rest). If the owner wants LOOK-008 fixed before handing over, it becomes its own job after S20's records, with a
  Blender change, a reimport, a re-render of the affected shots and the owner's approval.
- **The rendered frames (12 GB in the S19 worktree's `work/`) are kept until the owner accepts**, then moved to the
  Trash with the owner's OK; the stills' hashes are in Git first (step 2).
- The release name **`release-2026-12`** for the evidence folder, the iCloud folder and the tag.

## Evidence

- Read: CLAUDE.md, AGENTS.md, README.md, docs/STATUS.md, docs/HANDOFF.md, docs/DECISIONS.md (D010, D013, D020,
  D061–D068), docs/BACKLOG.md, CONTRIBUTING.md, docs/build-plan/README.md, docs/build-plan/phase-4-cinematic.md (S20),
  docs/RFI.md, docs/VALIDATION.md, the S19 survey and step 7 records, `scripts/archive_unreal.py` (its `--restore`),
  `scripts/unreal/verify_house.py` (its header), `unreal/archives.json`, `unreal/lookdev/materials.json` (statuses),
  `unreal/ModelVIII/Config/DefaultEngine.ini` (start map), `evidence/v3/video-validation.json`,
  `evidence/v3/master-audit.json`, `evidence/v3/room-audit-v3.1.json`.
- Hashed today with `shasum -a 256`: the film in iCloud (`0f740b2b…c779c`, matches the record), the draft copy
  (`fce2afac…1359f`, matches `work/s19-film/draft.mp4`), the walk recording (`20f54ff6…7b5eb2`, matches the S17
  record), the v3.1 master (`08169390…`, matches both audits). The 11 stills compared byte for byte with `cmp` against
  the rendered frames in the S19 worktree's `work/`: 11 of 11 identical.
- Listed (read-only): the iCloud folder `Modelo VIII Unreal archives/` (13 backup zips on this Mac, the `renders/`
  folders of S11, S17 and S19). `df -h /`: 89 GB free. The S19 worktree's `work/` holds 15 GB (12 GB of frames).
- The shared notes folder for this group of sessions was empty.

## Validation

- `python3 scripts/check_project.py` on `main` before any change: PASS. After the records: run again with
  `python3 scripts/update_manifest.py` first if needed, then `--base origin/main --head HEAD` after committing.
- Not run: Blender, Unreal, any audit, any test suite, the restore. Those are steps 2 and 3.

## Open questions

- The owner's approval of the step list, or a changed default.
- What the draft film copy in the delivery folder is for (keep it, include it, or remove it).
- None added to the backlog or the RFI list; LOOK-008, LOOK-003, PERF-001, RFI-020 and the other open items above
  stay open.

## Next action

The owner approves the S20 step list (or changes a default). Then step 2, the offline checks, on this branch; Unreal
stays closed until step 3, which uses a separate restored copy, not the owner's project. No claim is held.

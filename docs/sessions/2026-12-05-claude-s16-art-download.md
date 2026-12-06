# Session: S16, the wall art's download and checks

## Identity

- Date/time/timezone: 2026-12-05, about 06:20–07:10 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), continuing the S16 session after the owner approved the
  nine paintings and their download ("Approve and download", D052). Python 3 with Pillow and NumPy, always run as
  `python3 -I`; `curl` over HTTPS. Blender and Unreal were not opened.
- Human request and authorized scope: D052. Download the nine approved files from Wikimedia Commons into a new
  quarantine folder and check each one against its Commons record. Look at each image and crop a museum visitor's
  photo to the painting where needed, recording any crop.
- Branch and starting commit: `agent/claude-s16-furnishing-2026-12-03` at `61762b3`, worktree
  `.claude/worktrees/modelo-viii-s08-export-22a6ad`; draft PR #26, Auto-fix on.
- Files/claims owned: none. No binary in the repository was edited, so no claim was taken.

## Changes

### The download

- **Where:** nine JPEG files, 10,865,874 bytes, in `~/Tools/quarantine/2026-12-04-s16-wall-art/`. The folder keeps the
  name the owner approved. The files are outside the repository and stay out of Git (D013).
- **How:**
  - From `upload.wikimedia.org` only, over HTTPS.
  - The user agent is generic and no personal data was sent.
  - The files are renamed `art01-…` to `art09-…`, numbered as in the proposal.
- **Checks:** [art-downloads.json](../../evidence/v3/s16-art/art-downloads.json) records each file's URL, size,
  SHA-1 and SHA-256.
  - **Commons:** every size and SHA-1 matches the Commons record.
  - **Pillow:** every file opens and verifies under `python3 -I` as a JPEG (RGB, with the pixel sizes Commons lists).
  - **Hidden data:** no bytes follow any image's end marker.
  - **The project's scanner:** `scripts/scan_quarantine.py` is clean. It finds no executables, scripts, links,
    hidden text or encoded blobs; the nine "binaries" it lists are the images.
- **Registers:**
  - Wikimedia Commons is now a source in the tooling register (`docs/TOOLING_SECURITY.md`), approved per file.
  - The nine images have rows in `docs/ASSET_SOURCES.md`, with their creators, licences and terms.

### What the images show

[s16-art-framed.png](../../evidence/v3/s16-art/s16-art-framed.png) shows all nine in their proposed frames, at one
scale.

| # | Painting | Check | Action |
| --- | --- | --- | --- |
| 1 | *Hacienda Esmeralda at Santa Isabel* | **A round painted plate** (Oller's oil on ceramic), photographed by a visitor in its round museum mount. The glaze shines (lower middle), and the plate's raised rim casts a dark ring across the sky. | Framing goes to the owner (below) |
| 2 | *Dama a caballo* | Clean museum image | Centre-cropped to the frame's opening (under 1 px) |
| 3 | *La escuela del Maestro Cordero* | Sharp at full size; the canvas texture shows. The blog source is not a problem. | As 2 |
| 4 | *L'Étudiant* | A visitor's photo, slightly turned: slivers of the gilt and black frame show at the lower corners. | Cropped 40 px left and right, 12 px top and 30 px bottom, then to the frame's opening. The signature stays. |
| 5 | *Hacienda Aurora* | Clean | As 2 |
| 6 | *Monte de los Cabros* | **A round painted plate**, as 1. A strong dark ring crosses the sky, and the signature sits near the rim. | As 1 |
| 7 | *Las hijas del gobernador* | Clean; 41.6 megapixels | Reduced for the texture in step 4 |
| 8 | *Hacienda La Fortuna* | Clean | As 2 |
| 9 | *La ceiba de Ponce* | Clean | As 2 |

The crops are done in memory for the preview. Step 4 writes the textures from the same numbers.

### The two plates

The proposal listed both as "oil on ceramic". The photos show they are round plates, not rectangular panels.

- **What a rectangle would cost:** the biggest rectangle inside the circle loses over a third of each picture. Both
  pictures would still keep the shine and the ring.
- **The other way to frame them:** keep the frame's size and put the plate behind a **round window** in the white
  mat, as the museum mounts it.
  - [s16-art-plates.png](../../evidence/v3/s16-art/s16-art-plates.png) shows both plates this way, larger.
  - The fitted circle sits just inside the plate's rim, so the mat covers the rim's edge.
  - Step 4 would fit an ellipse rather than a circle, because the photos are slightly oblique. That keeps
    *Monte de los Cabros*'s signature whole.
- **The shine and the ring belong to the photos.** Removing them would mean repainting parts of the pictures, so
  they are kept.

The owner chooses: keep both plates in round windows, or replace them with two rectangular paintings (proposed
next, each download asked for first).

## Method

- **The download:** a session script (scratchpad, not committed) read the saved Commons `imageinfo` metadata and the
  committed proposal. It fetched each file with `curl --proto =https`, then compared each size and SHA-1.
- **The inspection:** a second script looked at each image (format, size, mode, orientation, colour profile) and made
  a contact sheet, close-ups at full size and edge strips. That is how the slivers on *L'Étudiant* and the round
  plates were found.
- **The plates:** each plate's circle came from the bounding box of its dark and coloured pixels, then drawn over
  the photo to check the fit.
- **The previews:** the frames and mats were drawn from `art-proposal.json` at 420 px per metre (the plates sheet at
  820), with Arial from macOS.

## Evidence

- `evidence/v3/s16-art/`:
  - [art-downloads.json](../../evidence/v3/s16-art/art-downloads.json): per file, the URL, size, SHA-1 (matched),
    SHA-256, image facts, the check and the crop. It also holds the plates' fitted circles and the scan's summary.
  - [s16-art-framed.png](../../evidence/v3/s16-art/s16-art-framed.png): the nine in their frames, at one scale.
  - [s16-art-plates.png](../../evidence/v3/s16-art/s16-art-plates.png): the two plates in round mat windows.
  - `art-proposal.json`: its status now reads approved (D052), downloaded and checked, with the plates' framing
    pending.

## Validation

- **Downloads:** 9 of 9 sizes and SHA-1s match Commons; the scan is clean; Pillow verifies all nine.
- **Project checks:** `python3 scripts/update_manifest.py`, then `python3 scripts/check_project.py` and
  `python3 scripts/check_project.py --base origin/main --head HEAD`: PASS before pushing.
- **Not run:** Blender, Unreal, the room audit; nothing in them changed.
- **Untested:** how the paintings read in the rooms. Step 5's pictures check that.

## Open questions

- **The owner's choice for paintings 1 and 6:** answered on 2026-12-05, "Keep them round" (D053). Both stay, in round windows in the white mat.
- RFI-018 stays open (closet 19's sliding doors); nothing here depends on it.

## Next action

The owner kept paintings 1 and 6 round (D053). Next is step 3, the appliances in the Blender master (group 09):
the room and master audits, the export, and in Unreal the no-change test (`import_house.py --reimport --only 10`)
from this worktree before group 09's reimport. Before opening Unreal, take the claim in WORK_IN_PROGRESS.md and turn
on approval prompts. Step 4 builds the frames and writes the textures from the quarantine files after checking their
SHA-256s.

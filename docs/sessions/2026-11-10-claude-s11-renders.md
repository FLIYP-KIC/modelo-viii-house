# Claude: S11 step 6, Movie Render Queue stills and clip

## Identity

2026-11-10 to 2026-11-11, America/Puerto_Rico (AST, UTC−4). Claude (Opus 5.5), in the worktree
`.claude/worktrees/modelo-viii-s08-export-22a6ad` on `agent/claude-s11-living-kitchen-2026-11-05`, draft PR #20. It
started at `556ca74`, the end of step 5 ([light session](2026-11-09-claude-s11-light.md)), as a session started from the
S11 session. This is plan S11 task 5: render the lit area at 1080p with Movie Render Queue, from the approved `day`
look (EV100 11, ceiling lights off): a wide still, a close still of a surface and a 10–15 s camera clip.

Done: the owner approved the final stills and clip on 2026-11-11 (D031).

## Changes

**Facts found first (nothing changed):**

| Topic | Finding |
| --- | --- |
| Movie Render Queue | The `MovieRenderPipeline` plugin (Epic, 1.3) ships with UE 5.8.4 but is off (not enabled by default, not in `ModelVIII.uproject`). Its dependencies, Sequencer Scripting among them, are bundled. `-EnablePlugins=MovieRenderPipeline` switches it on for one editor session (PluginManager.cpp, non-shipping builds) |
| Python | The queue subsystem, jobs, settings and the Play-in-Editor executor are scriptable; a job made from Python uses the classic settings (`ConfigMode = Preset`) with only the settings the script adds |
| Video on a Mac | No route inside Unreal: the MP4 encoder is a stub on Mac, ProRes and DNx are Windows-only, the command-line encoder needs FFmpeg (not installed) |
| Realism | No Path Tracer on Mac (D008): the renders are the same software Lumen as the editor, with many passes averaged per frame |
| Cine camera | Its exposure method defaults to Enabled; with the lighting's manual exposure ("Apply Physical Camera Exposure" off) the aperture does not change brightness, and the script sets the method to Do Not Override as well |

**The plan.** The owner approved it on 2026-11-10 ("Approve the plan"): the shots, lenses, clip path, render presets,
the output split (big files in `work/` and iCloud, small evidence in Git) and the Mac limits.

**New files:**

- `unreal/cinematics/s11_renders.json`: three shots (wide still, 20 mm; close still on the wooden bowl, 50 mm f/8,
  focused on it; a 12 s clip at 24 fps, 24 mm, 2.30 m and 85° with smoothstep easing), a full-frame 16:9 filmback,
  the draft and final presets, and the limits.
- `scripts/render_shots.py`: directions, field of view, focus and depth of field, the eased move, frame names, PNG
  header reading and the data checks.
- `scripts/unreal/render_s11.py`: places the cameras and level sequences in a new sub-level `L_House_Cinematics` and
  `/Game/House/Cinematics/S11`, reads every value back, saves only when all pass; `--check`, `--remove`,
  `--render draft|final [--shots ...]` with a separate queue, then checks every frame.
- `scripts/encode_clip.swift`: H.264 MP4 from the PNG frames with macOS AVFoundation, full decode back, contact sheet.
- `scripts/test_render_s11.py` (CI): the data, lens and motion maths, every camera place (each clip frame) at least
  0.2 m from all 644 exported object boxes and the staged pieces, the frame checks.

**Other files:** `.github/workflows/project-checks.yml` (runs the new test), `docs/TOOLING_SECURITY.md` (Movie Render Queue for session use, and macOS AVFoundation/CoreGraphics through `swift` scripts, both Tier A), `docs/VALIDATION.md` (the full-decode check without FFmpeg), `docs/LIGHTING.md` (how to render, what step 6 taught, listing-photo practice), DECISIONS (D031), BACKLOG (LOOK-001, STAGE-001, LOOK-002), STATUS, HANDOFF, CHANGELOG, `unreal/archives.json`, `assets/manifest.json`. The claim in WORK_IN_PROGRESS.md (taken 2026-11-10 11:45) was released before the commit.

**In Unreal** (UE 5.8.4, started 2026-11-10 11:53 with `-EnablePlugins=MovieRenderPipeline`; the owner pasted each
`py` line; results from the editor log and `work/` reports):

| When (AST) | Line | Result |
| --- | --- | --- |
| 11-10 14:23 | open `L_House` | 0 map errors |
| 14:34 | `lookdev_fps.py --setup` | Play window 1920 × 1080 |
| 18:31–19:57 | `lookdev_fps.py --spots house`, four runs | three not usable: Play never started (timed out); Play in the small editor viewport (1014 × 341) twice, once with Unreal in the background, where the editor throttles itself to 3 fps and the frame clock records 125 ms frames |
| 19:58 | the same, a Play window, Unreal in front | **29.4, 33.1, 28.5, 36.6 fps** at 1920 × 953 (S10: 31.4, 33.6, 30.8, 36.3) |
| 21:10 | `render_s11.py` (place) | **failed safely, nothing saved**: "camera cut uses the camera" failed on all three shots (below) |
| 21:54 | the same, after the fix | refused: `L_House` and the new sub-level had unsaved changes from the failed run |
| 22:02 | open `L_House` again (discards them), then place | **passed 68/68**; saved `L_House_Cinematics`, `L_House` and the three sequences |
| 22:07 | `--render draft` | passed: 290 frames in 57 s, every frame checked |
| 11-11 12:36 | `--render final` | passed: wide 32 s, close 28.5 s, clip 288 frames in 842 s (2.9 s a frame); 15.1 min |
| 13:03 | `verify_house.py --allow "Staging" "Lighting" "Render"` | **19/19** |

**The camera-cut bug.** `MovieSceneObjectBindingID` has a C++ `==` but no Python operator, so Unreal's struct wrapper
(PyWrapperStruct `RichCmp`) returns NotImplemented and Python falls back to identity: two wrappers of equal IDs always
compared unequal. The check was wrong, not the cameras. `render_s11.py` now compares structs through `same()`, by
`export_text()` (the engine passes the struct as its own defaults, so every property is written), and also refuses an
empty binding ID. The same fault was waiting in the render settings' read-back (`DirectoryPath`, `IntPoint`). A
reviewer pass found no CRITICAL or HIGH issue; its MEDIUM point (the empty ID) is the second condition.

**Owner decisions on 2026-11-11** (D031): the draft's stills were kept as framed. The clip's middle seconds mostly show
the white wall stub by the kitchen; a new 14 s path (start by the armchair facing the dining room, end facing the
island; 0.41 m clearance, 0.24 m/s, 11.3°/s) was offered, and the owner chose to keep the current clip for now and
improve the house before spending time on walkthrough videos. The final render was then approved.

**The owner's questions on 2026-11-11, answered in the session** (with five reference pictures of the quality wanted:
furnished open-plan interiors with feature lighting, wood floors, veined stone and garden or pool views):

- **When the realism comes alive:** mostly from content: furnishing (S16), the outside view (S15), lights on and
  feature lighting (S14), warmer finishes (FIN-001, any time), camera craft (level verticals). Four of the five
  references look like offline (path-traced) renders; Unreal's Path Tracer is not available on a Mac (D008).
- **When listing photos are taken** (web research, practitioner sources): interiors in bright, soft daylight with every
  light on and blended exposures; golden hour for the front; twilight (about 15–30 minutes after sunset, every light
  on) for the hero shot. At the site on 15 Feb the sun sets about 6:24 pm. Recorded in [LIGHTING.md](../LIGHTING.md).
- **The empty room next to the kitchen** is the family room (3.96 × 3.36 m). Three layouts were drawn to scale (A bar
  corner; B a lounge facing the TV/data outlet that E-1 puts on the right wall, plus a bar cabinet; C a bar cabinet and
  a bistro table); the owner has not chosen yet (BACKLOG STAGE-001).
- **Toilets** are modelled in all three bathrooms (powder room; upper shared bath; primary bath with a bidet), imported
  and checked (the house check's three toilet directions); bathrooms are dressed in S12. **Beds** are furniture: S16,
  after S12, unless the owner brings a light bedroom staging forward.

**After the renders:** the stills and the MP4 are copied to iCloud Drive, `Modelo VIII Unreal archives/renders/
2026-11-10-s11/` (SHA-256 matched); the 290 PNG frames stay in `work/` on the owner's Mac. Unreal was quit; backup
`ModelVIII-20261111T170451Z.zip` (383 MB, 1,484 files) verified, and the prune moved `ModelVIII-20261109T151825Z.zip` to
the Trash. The claim (Cinematics content, the sub-level, `L_House`) is released.

## Evidence

All in [`evidence/unreal/2026-11-10-s11-renders/`](../../evidence/unreal/2026-11-10-s11-renders/):

- `wide-final-1280.jpg`, `close-final-1280.jpg`: the approved stills (1280 × 720 copies of the 1920 × 1080 PNGs);
  `wide-draft-1280.jpg` for comparison (one pass: blotchier ceiling, softer edges).
- `clip-final-proxy-640x360.mp4` (1.3 MB) and `clip-final-every-second.jpg`; `clip-draft-every-second.jpg`.
- Reports in run order: `1-fps-house-day-look.json`, `2-place.json` (68 checks), `3-render-draft.json`,
  `4-render-final.json` (settings read back, per-shot frame checks), `5-clip-encode-1080p.json` and
  `6-clip-encode-proxy.json` (288 frames decoded back each), `7-house-verify-summary.json`.
- `editor-log-summary.txt`: the command lines, results and render milestones from the editor log.
- `clip-path-now-and-proposed.png`: the clip's path from above, as rendered and as proposed (14 s).
- `family-room-options.png`: the family room with the three layouts A, B and C, to scale (STAGE-001).

## Validation

- `ruff check scripts`, every `scripts/test_*.py` (`test_render_s11.py`: 24 tests) and `python3 scripts/check_project.py`
  pass (see the commit).
- In Unreal: placement 68/68 read back; both renders' frame checks (names, PNG header, 1920 × 1080, 8-bit) passed for
  all 290 frames; the 1080p MP4 and the proxy each decoded back to 288 frames; house check 19/19.
- Code review before the owner ran the fixed script (no CRITICAL/HIGH) and before the commit (see the commit).
- Not tested: `--remove` and `--check` in Unreal (the render runs `--check`'s comparison first, and it passed twice);
  rendering a subset with `--shots`.

## Open questions

- Which family-room layout (STAGE-001), and whether to try golden-hour and twilight looks (LOOK-002).
- Whether to bring bedroom furniture forward from S16.
- The clip's middle seconds (the white wall stub); the proposed 14 s path is in this record, for when walkthrough
  videos resume.
- `lookdev_fps.py` reports `passed` even when Play ran in the small editor viewport or Unreal was in the background
  (125 ms frames); it should flag both.
- The wide still's camera tilts down 3°, so verticals lean slightly; level it (pitch 0) for listing-style stills.

## Next action

The owner's choice of family-room layout, then its staging brief, downloads (owner-approved) and placement; S11 step 7
(the checklist and the look decision, LOOK-001) follows once the owner is happy with the area.

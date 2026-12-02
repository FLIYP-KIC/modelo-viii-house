# Session: S15 look fixes, the dashed wires (LOOK-004) and the dark plants (LOOK-005)

## Identity

- Date/time/timezone: 2026-12-02 AST (UTC−4).
- Agent/tool: Claude Code desktop app (Claude Opus 5.5).
- Branch: `agent/claude-s15-site-2026-11-27`, draft PR #25, worktree `.claude/worktrees/s12-interior-looks-19759c`.
- Asked by the owner after the S15 approval (D048): "Yes, fix them first" (before S16).

## Changes

- None to scripts, data or Unreal yet: the two causes, found by reading and measuring.

## The causes

- **LOOK-005, the plants.** They are dark because the cut-out leaves' black background is drawn solid. Step 3 read
  "JPEG without alpha" as "modelled leaves, nothing to cut out"; that was wrong. The leaves are photographs on cards
  ([the five colour images](../../evidence/v3/s15-look-fixes/leaf-textures.jpg)), Poly Haven publishes a separate
  transparency map for each plant, and its 1K glTF, with JPEG textures, carries none. Sampling each plant's `BLEND`
  triangles (random points weighted by area, a texel black when every channel is under 8): about 45 % of the jacaranda's
  leaf surface is background, 15 % of the island tree's and Searsia's, 11 % of the grass's, 3 % of the periwinkle's.
  Drawing them opaque (`opaque_materials`) hid a translucent look and made this one. `test_site.py` checks only that the
  colour image is a JPEG, so it passed on the wrong reason.
- **LOOK-004, the wires.** A primary is 1.8 cm thick. In the 1920-pixel street view it is 1.8 pixels wide 12 m away,
  0.9 at 22 m and 0.6 at 32 m; the 2.8 cm telephone line, 1.4 at 22 m, is the one that reads solid. Under a pixel a line
  is drawn in pieces. The size explains it without Nanite; not tested in Unreal.

## Evidence

- [leaf-textures.jpg](../../evidence/v3/s15-look-fixes/leaf-textures.jpg): the downloaded leaf colour images.

## Proposed fixes

1. Five transparency maps from Poly Haven (1K PNG, CC0, 1.35 MB in all), **each needing the owner's OK before download**:
   jacaranda `leaves_alpha` 506 KB, island tree `leaves_alpha` 57 KB, Searsia `Alpha` 54 KB, periwinkle `opacity` 86 KB,
   grass `Alpha` 649 KB. Then a foliage material (cut out by the map, light passing through the leaves) on the five
   plants, with speed and memory read before and after.
2. The wires keep their real thickness up close and are widened with distance just enough to stay about a pixel wide.

## Validation

- `python3 scripts/check_project.py`: PASS.

## Open questions

- May the five transparency maps be downloaded?

## Next action

The owner's answer; then the claim on the Unreal content, the two fixes, tests, review and the owner's Unreal lines.

# The S18 film: plan and shot list

Status: written plan, S18 step 2 (D061). Nothing has been rendered for it yet. The storyboard frames (step 3) come from
the real Unreal cameras after the owner reads this plan.

The data behind this page is `unreal/cinematics/s18_shots.json`. `scripts/cinematic_shots.py` checks every camera place
of every frame offline, and `scripts/test_cinematic_s18.py` runs the check in CI. If this page and the data file ever
disagree, the data file is right and this page needs updating.

## In one paragraph

A 91-second film of Modelo VIII at 1920 × 1080 and 30 frames a second (2,730 frames). It opens from the air at golden
hour, arrives at the front door, goes inside by day through the main rooms and up to the bedrooms, then steps out into
twilight to see the house lit and ends across the street at dusk. Fifteen shots, each a single slow camera move of 4 to
7 seconds, joined by straight cuts, with a one-second dissolve where the time of day changes. An opening title over the
aerial, an end card with the honesty labels, and an original synthesized score.

## Format

| Item | Choice | Source |
| --- | --- | --- |
| Length | 91 s: 88 s of shots, less 2 s where the two dissolves overlap, and a 5 s end card | D010 (about 90 s), D061 |
| Frame rate | 30 frames a second | the owner's choice, D061 |
| Size | 1920 × 1080 (storyboard frames at 960 × 540) | D010 |
| Camera | full-frame 36 × 20.25 mm, lenses 20, 24, 28 and 50 mm, f/8, no depth blur | as S11 |
| Moves | each shot eases in and out (smoothstep); top speed 1.5 times the average | as S11 |
| Encoding | MP4 by `scripts/encode_clip.swift` (no FFmpeg) | as S11 and S17 |

## The arc

| Part | Time | Look | Shots |
| --- | --- | --- | --- |
| Arrival | 0–19 s | golden hour, 5:30 pm, house lights on | 1–3 |
| Inside | 18–68 s | day, 3:30 pm, fixtures off | 4–12 |
| Dusk | 67–86 s | twilight, 6:45 pm, house and street lights lit | 13–15 |
| End card | 86–91 s | black | — |

The upper floor is filmed only by day: the bedside lamps are not lit in any look (D050), so a bedroom at golden hour or
twilight would look wrong. The front faces north, so at golden hour it is in open shade and the warm light falls on the
street and the neighbours.

## The shots

Times are in the finished film. "Move" is how far the camera travels and turns over the shot.

| # | Time (s) | Shot | Look | Lens | Move | What it shows | The light |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0–7 | the new street from the air | golden hour | 24 mm | 16 m down and in | the place, the street and the hills; the title over it | low sun from the west-south-west, long shadows |
| 2 | 7–13 | the front from across the street | golden hour | 28 mm | 2.0 m in | the house in its street | the front in open shade under a warm sky |
| 3 | 13–19 | the walk to the porch | golden hour | 20 mm | 1.8 m along the walk | arrival, toward Door 1 | warm sky; the porch light just on |
| 4 | 18–25 | living room from the front hall | day (dissolve) | 20 mm | 1.5 m, turning 18° | the open plan to the dining room and rear glass | daylight through the rear glass, sun patches |
| 5 | 25–31 | dining room and the rear glass | day | 24 mm | 1.1 m sideways past the table | light and the lawn | the bright rear glass behind the table |
| 6 | 31–37 | kitchen, wide from the family room | day | 20 mm | 0.8 m slow arc, 14° | the island, worktops and appliances | soft daylight on the marble and oak |
| 7 | 37–41 | the island's marble and the wooden bowl | day | 50 mm | 0.2 m | a close finish detail, as the approved S11 still | daylight across the worktop |
| 8 | 41–46 | family room | day | 24 mm | 0.6 m, turning 10° | the sofa, the bar shelf and painting 3 | side and rear window light |
| 9 | 46–51 | the stair from the hall | day | 20 mm | a tilt up of 34°, no travel | the way upstairs | daylight from the hall |
| 10 | 51–58 | master bedroom | day | 20 mm | 0.6 m, turning 8° | the king bed, the sun patch and paintings 5 and 6 | the side window and the sun on the rug |
| 11 | 58–63 | master bath, wide | day | 20 mm | a pan of 20°, no travel | the double vanity and towels; the mirror kept out of frame | soft daylight, ceiling light off |
| 12 | 63–68 | bedroom 1 | day | 24 mm | 0.4 m in | a secondary bedroom: the queen bed under the rear windows, painting 7 | daylight from the rear windows |
| 13 | 67–73 | the rear yard, over the wall | twilight (dissolve) | 28 mm | 1.5 m in, from 4.5 m up | the lit dining room and terrace at dusk | the dining lights through the glass, the rear wall light |
| 14 | 73–79 | the walk to the porch | twilight | 20 mm | 1.4 m along the walk | the glowing doorway | the porch light and the lit hall |
| 15 | 79–86 | the front from across the street | twilight | 28 mm | 2.5 m back | the closing view among dark neighbours | the house's lights, the street lights |

Shot ids in the data file: s01-aerial, s02-front, s03-walk, s04-living, s05-dining, s06-kitchen, s07-detail,
s08-family, s09-stair, s10-master, s11-master-bath, s12-bedroom1, s13-rear, s14-porch, s15-front-dusk.

Shots 2 and 15, and 3 and 14, are the same places at two times of day on purpose: the film begins and ends in the same
views, once in warm light and once lit at dusk.

## Joins between shots

| Join | Where | How |
| --- | --- | --- |
| Fade in | the start of shot 1 | from black over the first second |
| Cut | between shots of the same look | a straight cut |
| Dissolve | into shot 4 (golden hour to day) and into shot 13 (day to twilight) | the two shots overlap by one second |
| Fade out | the end card | to black over its last second |

## Title and end card

**Opening title**, over the aerial from 1.5 s for 4 s:

> Modelo VIII
> Santa Isabel, Puerto Rico

The place line is the owner's choice; it can name the neighbourhood instead (D029).

**End card**, 5 s after shot 15, fading in and out:

> Modelo VIII
> Virtual staging: furniture and art are illustrative
> Finishes proposed, not final product selections
> Site from public maps, not surveyed; neighbouring houses illustrative
> An architectural visualization, not construction documents
> Paintings: Francisco Oller and José Campeche (public domain)
> Music: an original synthesized score

These are the honesty labels of D012, D017, D045 and D057 and the paintings' credit of D051 and D052.

## Music

The v2 video's original synthesized score (`assets/audio/original-ambient-score.wav`, 60 s) is lengthened to the film by
`scripts/make_score.py`: the same chords, tempo (72 beats a minute), pad and piano, the same echoes and the same ending
(A to D), in 27 bars, fading in over 2.3 s and out over the last 3 s. Standard Python only, no download. It writes
`work/s18-music/score-s18.wav` (91.0 s, about −25 dBFS, as quiet as v2) and a record beside it. It stays in the ignored
`work/` folder until the owner approves it.

```bash
python3 scripts/make_score.py
```

## Stills (taken in S19)

From each shot's camera at its middle frame, at 1920 × 1080 with the S11 still settings.

| Exterior (4) | Rooms (7) |
| --- | --- |
| shot 2, the front at golden hour | shot 4, living room |
| shot 3, the walk at golden hour | shot 5, dining room |
| shot 13, the rear yard at twilight | shot 6, kitchen |
| shot 15, the front at dusk | shot 8, family room |
| | shot 10, master bedroom |
| | shot 12, bedroom 1 |
| | shot 11, master bath |

## Rules on camera

- No mirror faces the camera (the bath's mirror is kept out of frame).
- Bedrooms by day only (D050).
- The neighbours' copies and the existing houses stay in the distance; they are illustrative blocks (D045).
- The scale cube is hidden for every shot.
- `golden-hour-lights-off` is a leak check only and never used for pictures.
- Restrained lenses: nothing wider than 20 mm (84° across).

## What the offline check proves

`python3 scripts/cinematic_shots.py` reads the shots and, for every frame of every shot (2,640 frames), checks:

| Zone | Shots | Clear of everything by | Camera height | Top speed | Top turn |
| --- | --- | --- | --- | --- | --- |
| inside, ground floor | 4–9 | 0.2 m | 1.0–1.75 m above the floor | 0.35 m/s | 12°/s |
| inside, upper floor | 10–12 | 0.2 m | 1.0–1.75 m above the floor | 0.35 m/s | 12°/s |
| outside | 2, 3, 14, 15 | 0.5 m | 1.2–2.2 m above the ground | 0.6 m/s | 10°/s |
| raised | 13 | 1.0 m | 2.5–10 m above the ground | 0.6 m/s | 8°/s |
| aerial | 1 | 10 m | 15–120 m above the ground | 4 m/s | 6°/s |

"Everything" is every exported object of the house (from the export records' boxes) and every staged piece inside; and
outside, the house, the 29 neighbours' copies and the 53 existing houses, with the ground height from the site model.
Inside cameras must also stay within the floor's outline on plan (a box round all of that floor's objects; the walls themselves are caught by the clearance). It also checks the film's rules: the fade in, dissolves only
where the look changes, the upper floor only with the fixtures off, whole frames at 30 fps, the stills and cards naming
real shots, the title ending a second before its shot and the end card after the last shot.

Result on 7 December 2026: all 15 shots pass. The tightest are shot 10 (0.22 m from the master bedroom partition),
shot 11 (0.23 m from the bath door) and shot 6 (0.27 m from the bar shelf). The check does not see poles, wires or
plants; the storyboard frames will.

The plan drawings show every camera's path and view: `evidence/v3/s18-step2/s18-shots-GF.png`, `s18-shots-UF.png` and
`s18-shots-site.png`, with the full numbers in `s18-shots-check.json`.

```bash
python3 scripts/cinematic_shots.py --plans evidence/v3/s18-step2 --json evidence/v3/s18-step2/s18-shots-check.json
python3 scripts/test_cinematic_s18.py -v
```

## Open items

| Item | What | When |
| --- | --- | --- |
| LOOK-006 | a yellow-green fringe on the bath vanities' bar handles; shot 11 keeps them small in frame | fixed before S19 (D061) |
| LOOK-003 | a faint band at picture rows 216 and 864 in editor pictures; unknown in Movie Render Queue frames | measured in one storyboard frame (step 3); if it shows, fixed before S19 |
| PERF-001 | lights-on shots run slower; an offline render just waits longer. At S11's 2.9 s a frame the film is about 2.2 hours, more for the lit looks | render time per look measured in step 3 |
| The title's place line | "Santa Isabel, Puerto Rico" or the neighbourhood's name | the owner, before S19 |

## How to change a shot

1. Edit the shot in `unreal/cinematics/s18_shots.json`: its `start` and `end` (Unreal centimetres, Y negated from the
   house's metres; rotation is pitch, yaw, roll), `seconds` (whole frames at 30 fps), lens or look.
2. Run `python3 scripts/cinematic_shots.py --plans evidence/v3/s18-step2` and read any problem it prints.
3. Run `python3 scripts/test_cinematic_s18.py -v`.
4. Update the table on this page.

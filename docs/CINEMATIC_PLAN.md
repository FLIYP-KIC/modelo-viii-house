# The S18 film: plan and shot list

Status: written plan, S18 step 2 (D061), revised by the owner's choices on 2026-12-07 (D062): every shot at golden
hour, and a smooth flow learned from how high-end listing films are made. Nothing has been rendered for it yet. The
storyboard frames (step 3) come from the real Unreal cameras after the owner reads this plan.

**Since then:** the film was rendered and approved in S19 (D068), and remade without its white spots in S20, which the
owner accepted (D070).

The data behind this page is `unreal/cinematics/s18_shots.json`. `scripts/cinematic_shots.py` checks every camera place
of every frame offline, and `scripts/test_cinematic_s18.py` runs the check in CI. If this page and the data file ever
disagree, the data file is right and this page needs updating.

## In one paragraph

A 91-second film of Modelo VIII at 1920 × 1080 and 30 frames a second (2,730 frames), all in the late warm light of
golden hour with the house lights on. It drops in from the air over the street, arrives at the front door, goes inside
through the main rooms and up to the bedrooms, steps out to the rear yard, and rises away into the air on the sunlit
side of the house. Fourteen shots of 5 to 8 seconds, each one slow, steady camera move, joined by straight cuts made
while the camera is moving, always drifting the same way across the screen. An opening title over the first aerial, an
end card with the honesty labels, and an original synthesized score.

## What the professionals do, and how this film follows it

The owner asked for quick research into the most professional luxury-home films, the kind made for houses in the
Hollywood Hills. Claude cannot play videos, so it read what luxury-home film makers and editors write about their
method (sources below). The advice agrees closely, and each point is a rule in this plan:

| What they do | How this film does it |
| --- | --- |
| One light and one colour across the whole film: mixing warm and cool shots jars at every cut | every shot at golden hour, one look (D062) |
| Golden hour shows inside and outside at once; the house lights on, warm, not blown out | the approved golden-hour look: low sun, EV 10 inside, every light on, the bedside lamps lit for the film |
| Pacing, not speed: fewer, stronger shots, held long enough to read the room | 14 shots (one fewer), 5 to 8 s each |
| Smooth, stabilised movement; no static shots; gentle moves (aggressive moves shrink rooms) | every shot moves, at walking pace or slower inside (at most 0.35 m/s) |
| Keep the direction of motion consistent; let camera motion set the cut | every shot moves at one steady speed, so the camera is already moving at each cut; every sideways move and pan goes the same way (to the right) |
| A clear path through the house, not a slideshow: wide first, then details | street, front, walk, hall, living, dining, kitchen, a close detail, family room, stair, bedrooms, rear yard |
| Clean cuts, not spins, glitches or flashy transitions | straight cuts only; a fade in at the start and the end card fading in and out |
| Open on the place, end on a sunset view of the community | an aerial in, and an aerial out rising away from the sunlit house |
| Instrumental music at a modest level, chosen before cutting | the original score at about −25 dBFS; cuts can follow its bars in S19 |
| No mirrors facing the camera | the bath mirror kept out of frame |

Sources, read 2026-12-07 (mostly film makers' own guides; general practice, not tested standards):
[Fotober, luxury real estate video](https://fotober.com/luxury-real-estate-video),
[Fotober, Los Angeles playbook](https://fotober.com/luxury-real-estate-video-los-angeles),
[PremiumBeat](https://www.premiumbeat.com/blog/how-to-shoot-cinematic-real-estate-videos/),
[Zacuto](https://www.zacuto.com/how-to-shoot-a-real-estate-film),
[CloudPano, editing](https://www.cloudpano.com/blog/real-estate-video-creator-editing-tips),
[CloudPano, practices](https://www.cloudpano.com/blog/ai-real-estate-video-best-practices),
[Matterport](https://matterport.com/en-gb/learn/real-estate-photography),
[HomeJab](https://homejab.com/how-to-shoot-real-estate-video-pro-camera-gimbal-tips/),
[Nodalview](https://nodalview.com/blog/5-ways-to-make-effective-real-estate-videos),
[Nowbam, one-shot listing films](https://nowbam.com/the-one-shot-listing-video-that-makes-you-want-to-rewatch-again-and-again/),
[The Hollywood Reporter, LA listing trailers](https://www.hollywoodreporter.com/news/general-news/drone-cameras-big-budgets-how-la-real-estate-trailers-are-selling-mega-mansions-989237/).
Not taken up: fast whip pans between rooms (the luxury guide above prefers clean cuts to spins) and a single unbroken
take (one camera path threading every doorway and the stair would run far past 90 s).

## Format

| Item | Choice | Source |
| --- | --- | --- |
| Length | 91 s: 86 s of shots and a 5 s end card | D010 (about 90 s), D061 |
| Frame rate | 30 frames a second | the owner's choice, D061 |
| Size | 1920 × 1080 (storyboard frames at 960 × 540) | D010 |
| Light | golden hour (5:30 pm), every shot; the sun at a bearing of 252°, 12° up | the owner's choice, D062 |
| Camera | full-frame 36 × 20.25 mm, lenses 20, 24, 28 and 50 mm, f/8, no depth blur | as S11 |
| Moves | one steady speed from first frame to last (linear keys); only the last shot settles to rest | D062 (S11 eased every shot in and out) |
| Encoding | one MP4, H.264 High (BT.709) at 20 Mbps with the score as AAC stereo, 48 kHz, 192 kbps, by `scripts/assemble_film.swift` (no FFmpeg); a 640 × 360 proxy at 2 Mbps from the same tool | D065; the data's `delivery` block |

## The route

| Part | Time | Shots |
| --- | --- | --- |
| Arrival, outside | 0–20 s | 1–3: from the air, the front, the walk to Door 1 |
| The ground floor | 20–54 s | 4–9: living, dining, kitchen, the marble detail, family room, the stair |
| Upstairs | 54–71 s | 10–12: master bedroom, master bath, bedroom 1 |
| Out and away | 71–86 s | 13–14: the rear yard, then up into the air |
| End card | 86–91 s | black |

The front faces north, so at golden hour it is in open shade under a warm sky, and the low sun from the west-south-west
falls on the carport side, the rear and the neighbours. The closing aerial looks back at the house from the sun's side,
where it is lit warm.

## The shots

Times are in the finished film. "Move" is how far the camera travels or turns over the shot; "right" means the camera
travels or turns to its right, so the picture slides left.

| # | Time (s) | Shot | Lens | Move | What it shows | The light |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0–8 | the new street from the air | 24 mm | 14 m in and 8 m down | the place, the street and the hills; the title over it | low sun from the west-south-west, long shadows |
| 2 | 8–14 | the front from across the street | 28 mm | 2.0 m in | the house in its street | the front in open shade under a warm sky |
| 3 | 14–20 | the walk to the porch | 20 mm | 1.1 m along the walk, turning right 7° (D063) | arrival, toward Door 1 | warm sky; the porch light on, the hall lit |
| 4 | 20–27 | living room from the front hall | 20 mm | 2.1 m in past the lounge chair, turning right 22°, at 1.7 m (D063) | the open plan to the dining room and rear glass | the low sun raking through the rear glass; lights on |
| 5 | 27–33 | dining room and the rear glass | 24 mm | 1.1 m sideways, right | the table against the warm glass and the lawn | the late sky behind the table; lights on |
| 6 | 33–39 | kitchen, wide from the family room | 20 mm | 0.8 m arc, right | the island, worktops and appliances | warm window light on the marble and oak |
| 7 | 39–44 | the island's marble and the wooden bowl | 50 mm | 0.2 m in | a close finish detail, as the approved S11 still | warm light across the worktop |
| 8 | 44–49 | family room | 24 mm | 0.6 m in, turning right 10° | the sofa, the bar shelf and painting 3 | warm window light; lights on |
| 9 | 49–54 | the stair from the hall | 20 mm | a tilt up of 22° rising 0.1 m, to the landing window (D063) | the way upstairs | the hall lights and the landing |
| 10 | 54–61 | master bedroom | 20 mm | 0.6 m in, turning right 8° | the king bed and paintings 5 and 6 | late sun at the window; ceiling light and bedside lamps on |
| 11 | 61–66 | master bath, wide | 20 mm | a pan right of 20° | the double vanity and towels; the mirror kept out of frame | warm window light; the bath light on |
| 12 | 66–71 | bedroom 1 | 24 mm | 0.4 m in | the queen bed under the rear windows, painting 7 | warm rear windows; ceiling light and bedside lamps on |
| 13 | 71–78 | the rear yard, over the wall | 28 mm | 1.5 m in, from 8.3 m up, over the wall (D063) | the rear yard and terrace in the late sun, the dining room lit | the low sun from the west across the rear |
| 14 | 78–86 | the house from the air, from the sun's side | 24 mm | 9 m back and 11 m up, settling to rest | the sunlit house, the street and the hills | the sun behind the camera, full on the west and rear sides |

Shot ids in the data file: s01-aerial, s02-front, s03-walk, s04-living, s05-dining, s06-kitchen, s07-detail,
s08-family, s09-stair, s10-master, s11-master-bath, s12-bedroom1, s13-rear, s14-aerial-out.

How the cuts flow: shots 1 to 4 all push forward, so the film moves in from the sky to the front door and through it;
inside, the sideways moves and pans all carry right; the stair's tilt up leads upstairs; the rear yard pushes in toward
the lit glass, and the last shot is the only one that draws back, the film's goodbye.

## Joins between shots

| Join | Where | How |
| --- | --- | --- |
| Fade in | the start of shot 1 | from black over the first second |
| Cut | between every two shots | a straight cut, with both shots moving at the cut |
| Fade out | the end card | the card fades in after shot 14 settles, and out to black |

There are no dissolves: they marked a change in the time of day, and the film now has one.

## Title and end card

**Opening title**, over the aerial from 1.5 s for 4 s:

> Modelo VIII
> Santa Isabel, Puerto Rico

The place line is the owner's choice; it can name the neighbourhood instead (D029).

**End card**, 5 s after shot 14, fading in and out:

> Modelo VIII
> Virtual staging: furniture and art are illustrative
> Finishes proposed, not final product selections
> Site from public maps, not surveyed; neighbouring houses illustrative
> An architectural visualization, not construction documents
> Paintings: Francisco Oller and José Campeche (public domain)
> Map data © OpenStreetMap contributors (openstreetmap.org/copyright)
> Music: an original synthesized score

These are the honesty labels of D012, D017, D045 and D057, the paintings' credit of D051 and D052, and, since
S20, OpenStreetMap's credit for the existing houses' outlines (ODbL; D047).

## Music

The v2 video's original synthesized score (`assets/audio/original-ambient-score.wav`, 60 s) is lengthened to the film by
`scripts/make_score.py`: the same chords, tempo (72 beats a minute), pad and piano, the same echoes and the same ending
(A to D), in 27 bars, fading in over 2.3 s and out over the last 3 s. Standard Python only, no download. It writes
`work/s18-music/score-s18.wav` (91.0 s, about −25 dBFS, as quiet as v2) and a record beside it. It stays in the ignored
`work/` folder until the owner approves it.

```bash
python3 scripts/make_score.py
```

## Rendering and assembly (S19 step 3)

`render_s18.py --render <route>` renders in Unreal; the routes are tested offline in `scripts/cinematic_shots.py`
(`RENDER_ROUTES`):

| Route | What | Size | Settings | Frames |
| --- | --- | --- | --- | --- |
| `storyboard` | each shot's first and last frame (the middle too if eased) | 960 × 540 | storyboard | 29 |
| `draft` | every frame of every shot, one job per shot | 1920 × 1080 | draft: one TSR pass a frame, the final's light and detail | 2,580 |
| `final` | every frame of every shot, one job per shot | 1920 × 1080 | final: 16 passes across the shutter (as S11) | 2,580 |
| `stills` | the middle frame of each listed shot | 1920 × 1080 | final still: 64 passes in place | 11 |

The draft judges framing, exposure, timing and the band (LOOK-003), not fine edges: one TSR pass may ghost where the
final will not. Before rendering, the script refuses to start if the frames might not fit on the disk (their raw size
and 5 GB to spare; about 20 GB for 2,580 full-size frames, which take about 5 GB as PNGs).

Then two steps on the Mac, no Unreal:

```bash
python3 scripts/film_cut.py --frames work/s18-renders/<UTC>-draft --out work/s19-film/draft-cut.json
swift scripts/assemble_film.swift --cut work/s19-film/draft-cut.json --out work/s19-film/draft.mp4 --sheet work/s19-film/draft-sheet.jpg --report work/s19-film/draft-report.json
swift scripts/assemble_film.swift --cut work/s19-film/draft-cut.json --out work/s19-film/draft-proxy.mp4 --size 640x360 --bitrate 2000000 --report work/s19-film/draft-proxy-report.json
```

`film_cut.py` checks every shot's frames (all of them, no gaps, the size) and the score (stereo, 48 kHz, 16-bit, as
long as the film), then writes the cut list: for each of the 2,730 frames, its picture, its brightness over black, and
how much of the title and the end card shows. The fades are straight lines: shot 1 from black over its first second;
the title fading in and out over 0.75 s; the end card fading in over 1 s on shot 14's last picture (the camera is at
rest, so the held picture is what the camera sees) while the picture fades to black, then fading out to black over the
last second; the first and last frames are black. `assemble_film.swift` draws each frame, writes the MP4 with the score
and reads the whole file back: every frame decodes, the size, both lengths, the sound's format and level, the first and
last frames black and the end card's text showing; it reports the colour of 33 probe frames (each shot's first and
last, the fades), which the tests check. On any failure the file is removed; an existing film, sheet or report is
never replaced. The type is Avenir Next, which comes with macOS, with a soft shadow: the title 8.5 % of the picture's
height, its place line 4 %; the end card's name 6 % and its lines 3 %. A practice film from the storyboard pictures,
enlarged, and the real score passed every check in about a minute
([title and end card](../evidence/v3/s19-step3/s19-step3-type.jpg)).

**The white spots (S20, LOOK-008).** The final route's frames show soft white spots at the window and door frames' corners;
the draft's do not. `scripts/repair_film_glow.py` finds them by their shape and path and puts the draft's pixels there
([before and after](../evidence/release-2026-12/film-s20/corners-before-after.jpg)); then the two steps above run on its folder:

```bash
python3 scripts/repair_film_glow.py --final work/s18-renders/<UTC>-final --draft work/s18-renders/<UTC>-draft --stills work/s18-renders/<UTC>-stills --keep s07-detail s09-stair s11-master-bath --out work/s20-film/frames
```

`--keep` copies shots that have no spots: the tool can mistake a reflection for one, so look at what it changed. Before any
later final render, test bloom off on one frame first.

## Stills (taken in S19)

From each shot's camera at its middle frame, at 1920 × 1080 with the S11 still settings, all at golden hour.

| Exterior (4) | Rooms (7) |
| --- | --- |
| shot 1, the street from the air | shot 4, living room |
| shot 2, the front | shot 5, dining room |
| shot 3, the walk | shot 6, kitchen |
| shot 13, the rear yard | shot 8, family room |
| | shot 10, master bedroom |
| | shot 12, bedroom 1 |
| | shot 11, master bath |

## Rules on camera

- No mirror faces the camera (the bath's mirror is kept out of frame).
- The bedside lamps are lit for the film (D050 left them unlit for speed in Play; an offline render can wait).
- The neighbours' copies and the existing houses stay in the distance; they are illustrative blocks (D045).
- The scale cube is hidden for every shot.
- `golden-hour-lights-off` is a leak check only and never used for pictures.
- Restrained lenses: nothing wider than 20 mm (84° across).

## What the offline check proves

`python3 scripts/cinematic_shots.py` reads the shots and, for every frame of every shot (2,580 frames), checks:

| Zone | Shots | Clear of everything by | Camera height | Top speed | Top turn |
| --- | --- | --- | --- | --- | --- |
| inside, ground floor | 4–9 | 0.2 m | 1.0–1.75 m above the floor | 0.35 m/s | 12°/s |
| inside, upper floor | 10–12 | 0.2 m | 1.0–1.75 m above the floor | 0.35 m/s | 12°/s |
| outside | 2, 3 | 0.5 m | 1.2–2.2 m above the ground | 0.6 m/s | 10°/s |
| raised | 13 | 1.0 m | 2.5–10 m above the ground | 0.6 m/s | 8°/s |
| aerial | 1, 14 | 10 m | 15–120 m above the ground | 4 m/s | 6°/s |

"Everything" is every exported object of the house (from the export records' boxes) and every staged piece inside; and
outside, the house, the 29 neighbours' copies and the 53 existing houses, with the ground height from the site model.
Inside cameras must also stay within the floor's outline on plan (a box round all of that floor's objects; the walls
themselves are caught by the clearance).

It also checks the film's rules: the fade in; dissolves only where the look changes (none now); upper-floor shots with
the lights on only with the bedside lamps lit; whole frames at 30 fps; the stills and cards naming real shots; the title
ending a second before its shot and the end card after the last shot. And the flow (D062): every shot at one steady
speed except the last, which alone eases out; every sideways move and pan to the right; no pulling back except the
last shot; every shot visibly moving (at least 0.15 m or 8°).

Result on 7 December 2026: all 14 shots pass. The tightest are shot 10 (0.22 m from the master bedroom partition),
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
| Bedside lamps | lit for the film (D062); not yet done in Unreal. The light alone barely shows at EV 10; the shade must glow (a material) | LOOK-007: after the storyboard (approved, D064), as its own step with before-and-after pictures; before S19 |
| Golden hour inside | the look was approved on stills; how each room reads in the low sun is first seen in the storyboard frames | step 3 |
| LOOK-006 | a yellow-green fringe on the bath vanities' bar handles; shot 11 keeps them small in frame | fixed before S19 (D061) |
| LOOK-003 | a faint band at picture rows 216 and 864 in editor pictures | not in Movie Render Queue frames: none in the storyboard (S18 step 3) or in the 2,580 full-size draft frames (S19 step 4) |
| PERF-001 | lights-on shots render slower; an offline render just waits longer | measured in S19 step 4: the draft took 17 minutes, about 0.29 s a picture pass; in step 5 the final of all 14 shots took 2 h 54 min (the living room 17 minutes, the other 13 in one run 2 h 37 min), 4.05 s a frame on average |
| The title's place line | "Santa Isabel, Puerto Rico" or the neighbourhood's name | the owner, before S19 |

## How to change a shot

1. Edit the shot in `unreal/cinematics/s18_shots.json`: its `start` and `end` (Unreal centimetres, Y negated from the
   house's metres; rotation is pitch, yaw, roll), `seconds` (whole frames at 30 fps), lens or easing.
2. Run `python3 scripts/cinematic_shots.py --plans evidence/v3/s18-step2` and read any problem it prints.
3. Run `python3 scripts/test_cinematic_s18.py -v`.
4. Update the table on this page.

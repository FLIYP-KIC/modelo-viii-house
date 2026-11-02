# Phase 4: walkthrough, cinematics and delivery (S17–S20)

Read the [plan overview](README.md) first. The deliverables are set by S00: video length, resolution and frame rate; whether there is a walkthrough; how many stills.

---

## S17: Interactive walkthrough (TOUR-001)

**Goal:** a first-person walkthrough where a person can reach every room at a realistic eye height and pace.

**Depends on:** S14 (lighting) and S16 (staging).

**Context brief:**

- The project has the First Person pack (S02).
- Collision was proven for one door in S03 and generated for architecture in S08.
- Stairs use 15 equal risers (DRAW-002 conflict noted).
- Staging now adds furniture collision.

**Tasks:**

1. Place the player start at the entry. Set the eye height to about 160–165 cm, a realistic walking speed, and a capsule that fits the actual door openings (A-6).
2. Walk every room with Play (WASD and mouse). Record:
   - blocked doorways;
   - stair traversal;
   - snagging on furniture;
   - places the camera clips through walls.
3. Fix collision in Unreal on collision primitives only, never by moving architecture. If architecture is the cause, raise a Blender fix through the runbook.
4. If S00 wants a shareable build, package a macOS build and record its size and fps. Otherwise the walkthrough runs in the editor.
5. Record a short walkthrough capture for evidence.

**Outputs:** walkthrough level settings, the collision fixes list, the capture, the packaged build if requested (stored per STORE-001), docs/BACKLOG.md TOUR-001 updated.

**Verification:** every room on the room list (DRAWING_REGISTER.md / S05) is reachable, and the room/result table is in the session record.

**Exit criteria:** TOUR-001 is done.

**Agent setup:** default model; Unreal MCP plus editor Play sessions run by the owner or a screen-control agent.

---

## S18: Shot list and storyboard

**Goal:** an approved plan for the cinematic before any expensive rendering.

**Depends on:** S14, S15 and S16. **Owner gate:** storyboard approval.

**Context brief:** the existing v2 video is a 60 s, 720p concept assembled from shots (assets/video). REALISM_BRIEF.md asks for human eye height, restrained wide lenses, slow deliberate moves, controlled exposure and modest depth of field.

**Tasks:**

1. Write docs/CINEMATIC_PLAN.md:
   - total length;
   - shot list (number, room, purpose, lens in mm, camera move, duration, time of day, key light);
   - transitions and music/voice plan;
   - title cards with the honesty labels ("virtual staging", "proposed finishes", "illustrative site orientation" as applicable).
2. Capture a grey-shaded or quick-lit frame per shot as the storyboard, at low resolution.
3. Present it to the owner and record the approval and changes.

**Outputs:** docs/CINEMATIC_PLAN.md, storyboard frames.

**Verification:** every shot maps to a finished, checklist-passed area.

**Exit criteria:** the owner approves the storyboard.

**Agent setup:** strongest model for the shot design.

---

## S19: Sequencer and Movie Render Queue production (TOUR-002)

**Goal:** the final cinematic video rendered at the approved spec, decoded and checked frame by frame.

**Depends on:** S18. **Owner gate:** cut review.

**Context brief:**

- Movie Render Queue (or the Movie Render Graph in 5.8) renders Sequencer level sequences.
- On the M4 with 16 GB, expect slow offline renders. Epic's Path Tracer is not documented for Mac, so final quality comes from Lumen with high temporal sample counts.
- Blender Cycles with Metal is a fallback for specific stills (D008). Using it would need the materials matched in Blender, so record that as a decision if it is chosen.
- docs/VALIDATION.md requires decoding the finished video and inspecting every shot.

**Tasks:**

1. Build one master level sequence with a shot track per storyboard shot. Use Cine Camera actors with physical lens and filmback settings, slow eased moves and focus distances set by hand.
2. Test render: every shot at 1080p with lower samples. Fix flicker, ghosting and exposure issues.
3. Final render at the S00 spec:
   - image sequence (EXR or PNG) to ignored `work/` or external storage per STORE-001, never into Git;
   - record the render settings and the time per frame;
   - encode with FFmpeg (vetted per TOOLING_SECURITY.md) to the deliverable codec;
   - add the music/voice and title cards.
4. Validate:
   - decode the whole file;
   - record duration, resolution, codec, frame rate and audio;
   - make a contact sheet with one frame per shot;
   - review every shot against the checklist.
5. Get the owner's cut review and record the changes. Iterate, ideally within one revision round.

**Outputs:** the final video (stored per STORE-001; small proxies may go in Git if the size allows), a render settings record, `evidence/<revision>/video-validation.json`, the contact sheet.

**Verification:** the decode passes, every shot is reviewed, and the owner approves the cut.

**Exit criteria:** TOUR-002 is done.

**Agent setup:** default model for production; strongest model for the review pass.

---

## S20: Final QA, delivery and handover

**Goal:** a verified, documented, archived release that any future agent or person can open, understand and update.

**Depends on:** S17 and S19. **Owner gate:** acceptance.

**Tasks:**

1. Run every check:
   - Blender master and room audits on the current master;
   - the full-house Unreal verify script;
   - check_project;
   - the video validation.
   Collect the results in `evidence/<release>/release-checks.json`.
2. Update the accuracy statement in STATUS.md:
   - what is `verified against source`;
   - what is `provisional`;
   - which RFIs are open;
   - what is `staging`.
   No construction certification is implied.
3. Package the deliverables:
   - the video;
   - stills;
   - the walkthrough build if requested;
   - a one-page summary for the owner.
   Archive the Unreal project per STORE-001, with a restore test: reopen it from the archive on a clean path and run the verify script.
4. Update README.md "What is established", project.json `stage`, and close the plan tracker. Tag the release in Git if the owner wants.
5. Write a "next improvements" list in BACKLOG.md.

**Outputs:** release evidence, the deliverables package, the restore-test record, final docs.

**Verification:** the restore test passes and all checks are recorded with results.

**Exit criteria:** owner acceptance, recorded in DECISIONS.md.

**Agent setup:** strongest model for the final review.

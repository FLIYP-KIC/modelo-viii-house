# Phase 3: realism (S10–S16)

Read the [plan overview](README.md) and docs/REALISM_BRIEF.md first. Unreal owns presentation from here on (D004). Imported architecture is never reshaped in Unreal. Geometry problems go back to Blender through docs/UPDATE_RUNBOOK.md.

Rules for every session in this phase:

- Every external texture, HDRI, IES profile, model or plant passes docs/TOOLING_SECURITY.md (asset section). It gets a row in docs/ASSET_SOURCES.md with source, creator, license and date **before** it is used.
- Prefer CC0 sources (Poly Haven, ambientCG) and manufacturer downloads with clear terms. Fab or Megascans assets need a per-asset license check: free access ended for most new assets after 2024, and the S00 budget decision applies.
- Label finishes `proposed` until the owner approves them, and furniture `staging` always.
- Record hardware, viewport resolution and frame rate when a change affects performance. On the M4 with 16 GB, start with 2K textures and raise only close-up surfaces.
- Review each result in full-resolution stills, using the checklist at the end of this file.

---

## S10: Look-dev foundation

**Goal:** the shared rendering setup and material system every room will use, so later sessions only choose values.

**Depends on:** S08 (house in Unreal) and S01 (vetted sources and tools).

**Context brief:**

- **Materials in:** v3 materials arrive as simple Unreal materials named after Blender. S07 wrote a planned mapping to master-material families in `exports/material-map.json`.
- **UVs:** architecture UVs are 1 unit = 1 m.
- **Rendering:** project settings are in docs/UNREAL_PROJECT.md (Lumen software RT, Virtual Shadow Maps, manual exposure). On Apple Silicon, software Lumen is supported, hardware RT and MegaLights are experimental (M2+), and Epic's Path Tracer is documented for Windows/DX12 only (D008).

**Tasks:**

1. Build the master materials in `/Game/House/Materials/Masters`:
   - `M_Arch_Opaque` with base colour, roughness, normal, AO, texture scale in metres, optional world-aligned mode and macro variation;
   - `M_Arch_Glass` (thin translucent, or a refraction-free architectural glass suitable for Lumen);
   - `M_Metal`, `M_Wood`, `M_Ceramic`.
   Each must expose physically sensible parameter ranges.
2. Create one material instance per row of the material map, and assign them to the imported meshes. Keep the original imported materials so a reimport can be compared.
3. Source the first texture sets: plaster, concrete, limestone floor, oak, porcelain, chrome and facade tile.
   - Pass each through security and license checks, then register it in ASSET_SOURCES.md.
   - Store files per the STORE-001 decision.
4. Set up a review level `L_LookDev` with:
   - a material sample wall;
   - a 1 m cube;
   - a grey card and a chrome ball;
   - a neutral HDRI sky.
   Check scale and response here before applying materials to the house.
5. Record measured frame rates in the editor at 1080p, in the house and in the look-dev level.

**Outputs:** master materials, instances, first textures, `L_LookDev`, docs/LOOKDEV.md (conventions, parameter ranges, naming), ASSET_SOURCES.md rows.

**Verification:**

- every architectural mesh has a material instance;
- a 60 cm floor tile measures 60 cm in the viewport against the cube;
- no texture is used that is missing from ASSET_SOURCES.md;
- the house verify script still passes (materials do not move geometry).

**Exit criteria:** an agent can dress any room using only docs/LOOKDEV.md and the existing instances.

**Agent setup:** strongest model for the material design; Unreal MCP.

---

## S11: Living/kitchen reference room (LOOK-001)

**Goal:** one area finished to the final quality bar, approved by the owner, as the template for the rest of the house.

**Depends on:** S10. **Owner gate:** look approval.

**Context brief:**

- **Area:** ground-floor living, dining and kitchen. Kitchen layout per A-5 (PDF page 6); finishes per the tile-selection sheet, or S00 finish decisions.
- **Current state:** cabinetry, appliances and worktops are generic and schematic.
- **Brief:** REALISM_BRIEF.md lists what realism needs: trim profiles, glass thickness, reveals, countertop edges, cabinet gaps, grout and edge rounding.

**Tasks:**

1. Find what the area lacks in detail, and inspect the Normals view with the real materials (IMPORT-002; `scripts/unreal/s11_views.py`). Geometry details such as cabinet doors and gaps, worktop thickness, skirting and trim are modelled **in Blender** (a new revision) and reimported, following the runbook, together with any drawing errors found there (S11: F-27…F-29).
2. Apply the final materials, tuning the instances only. Add decals or vertex variation where surfaces read as too clean.
3. Stage the area lightly (D025): a few `staging` pieces (sofa, tables, chairs, rug, plants, worktop items) in a staging sub-level, after the owner approves the list and each download.
4. Light the area: sun/sky plus the E-sheet fixtures in this area, using physically based intensities. Set the exposure by hand, with the staging in place.
5. Produce for owner review:
   - a daytime wide still;
   - a close surface still (worktop or floor);
   - a 10–15 s moving-camera test.
   Use 1080p, rendered with Movie Render Queue.
6. Run the review checklist and record the results. Present to the owner and record the decision and requested changes.

**Outputs:** stills and the clip (stored per STORE-001), checklist results, the owner decision in DECISIONS.md, LOOKDEV.md updated with the approved treatment.

**Verification:** the checklist passes, the house verify script passes, and every asset used is registered.

**Exit criteria:** the owner approves, or there is an approved revision plan. LOOK-001 is marked done.

**Agent setup:** strongest model; Unreal MCP plus Blender for any detail geometry.

---

## S12: Interior rollout

**Goal:** apply the approved treatment to every other interior: bathrooms, bedrooms, closets, stairs and guardrails, laundry and halls.

**Depends on:** S11. Can split by floor (S12a ground, S12b upper) if run in parallel with separate sub-levels.

**Context brief:** LOOKDEV.md holds the approved treatment.

- **Toilet facings are fixed** (AGENTS.md, D003): GF +Y / UF −Y / primary +X in Blender, which appear as −Y / +Y / +X in Unreal.
- **Bathrooms:** fixture layouts per A-5 and the P-sheets. The primary bath has two basins and a bidet.
- **Stairs:** 15 equal risers, with the DRAW-002 conflict noted.

**Tasks:**

1. Room by room, apply materials and detail.
   - Replace generic fixtures with accurate-dimension models: manufacturer models where S00 selected products, otherwise generic but correctly dimensioned.
   - Detail geometry goes back to Blender.
2. Bathrooms: tile layout with real tile size and grout, mirror reflections, glass shower screens, chrome and porcelain response.
3. Stairs: tread nosing, guard and handrail profiles per A-7. Mark anything schematic.
4. Re-run the verify script after every reimport.
5. Take a still per room for the record.

**Outputs:** dressed interiors, per-room stills, checklist results, ASSET_SOURCES.md rows.

**Verification:** checklist per room; verify script passes; toilet facings re-checked from geometry.

**Exit criteria:** every interior room is dressed, or has an explicit reason it is not.

**Agent setup:** default model; strongest model for the review pass.

---

## S13: Exterior envelope

**Goal:** a realistic exterior: facade, roof and parapets, windows and doors, carport.

**Depends on:** S11 (approved treatment). Can run alongside S12 in separate sub-levels.

**Context brief:**

- **Elevations and schedules:** A-3/A-4 (PDF pages 4/5); window and door schedule A-6 (page 7).
- **Window modules:** D 13, E 2, F 3; A/B/C/G one assembly each, with A holding two panes.
- **Roof:** roof drainage plan and roof plan on the S/P sheets.
- **Facade tile:** a provisional finish.
- **Open conflict:** DRAW-003 (front glazing heads and roof/slab junction).

**Tasks:**

1. Window and door realism, modelled in Blender:
   - frame profiles and mullions;
   - glass thickness;
   - reveals and sills;
   - door hardware.
2. Facade materials at real scale, with weathering kept subtle and plausible. Roof waterproofing, parapet caps and drainage points per sheet.
3. Carport: slab, columns or beams if visible per S-sheets, and lighting points per E-sheets.
4. Exterior stills from four sides plus a front three-quarter view. Record which conflicts remain visible.

**Outputs:** exterior stills, checklist results, any RFIs updated.

**Verification:** window counts are verified in the Unreal verify script, the checklist passes, and every asset is registered.

**Exit criteria:** the exterior is complete, with no unlabelled provisional elements.

**Agent setup:** default model; Blender for profiles.

---

## S14: Lighting design

**Goal:** physically plausible daylight and artificial light for the whole house, including night or dusk if S00 asked for them.

**Depends on:** S12 and S13. **Owner gate:** lighting review.

**Context brief:**

- **Fixtures:** collection `12 Lighting fixtures - E-sheets` (from S06) holds fixture housings with empty `ies_profile`, `lumens` and `cct` properties.
- **Site orientation:** real only if S00 confirmed a site (SITE-001). Otherwise the orientation is illustrative and must be labelled so.
- **Location:** Puerto Rico, about 18° N, for sun angles.

**Tasks:**

1. Daylight: Sun and Sky actor with latitude, longitude, date and time. Use the real north only if SITE-001 provides it. Pick two or three key times (morning, midday, golden hour) for the cinematics.
2. Artificial light: one Unreal light per E-sheet fixture.
   - Type, intensity in lumens and colour temperature come from the fixture schedule or S00 product choices.
   - IES profiles come only from vetted manufacturer downloads.
3. Exposure: per-area post-process volumes with manual exposure. Set white balance and tone mapping once, project-wide.
4. Light-leak pass:
   - check corners, wall/ceiling junctions and window reveals;
   - fix them in Blender (thickness, overlaps), not with hidden blockers, unless documented.
5. Measure performance (fps at 1080p in the editor) and memory. Adopt Lumen quality settings, or Lumen Lite if 5.8 provides it on Mac and the test shows it helps, only with recorded before/after evidence.

**Outputs:** lighting setup, docs/LIGHTING.md (fixture table with source per light), stills per key time, performance record.

**Verification:**

- every light has a source row (E-sheet reference or `staging`);
- the light-leak checklist passes;
- the owner has reviewed the stills.

**Exit criteria:** lighting is approved, and its orientation is labelled real or illustrative.

**Agent setup:** strongest model; Unreal MCP.

---

## S15: Site and landscape

**Goal:** a believable setting: terrain, driveway, planting, surrounding context and sky.

**Depends on:** S13.

**Context brief:** no surveyed lot exists unless S00 obtained one (SITE-001). The drawing set includes a planting reference; check DRAWING_REGISTER.md. Use vegetation appropriate to Puerto Rico. The site is presentation, not an accuracy claim, unless survey data exists.

**Tasks:**

1. Terrain:
   - a flat or gently graded landscape around the slab, with the ground level set at the 0 datum;
   - driveway and walkway to the carport and entry.
2. Planting per the planting sheet if present, otherwise a restrained proposal labelled `proposed`. Use foliage tools, keeping density and memory in check.
3. Context: boundary walls or fences if drawn, neighbouring massing kept very simple, and the HDRI or sky backdrop.
4. Stills: exterior wide shots in the S14 key light.

**Outputs:** site level content, ASSET_SOURCES.md rows, stills.

**Verification:** the house verify script passes (the site does not move the house). Every plant and texture is registered. Performance is recorded.

**Exit criteria:** the site supports every planned exterior shot.

**Agent setup:** default model.

---

## S16: Furnishing and virtual staging

**Goal:** furnish the house realistically at the correct scale, honestly labelled as staging.

**Depends on:** S12. **Owner gate:** staging approval.

**Context brief:** the existing tour .blend has provisional virtual staging that is not in the master. Furniture is staging, not architecture: it lives only in Unreal, under `/Game/House/Staging`, in its own sub-level. S11 already placed a few pieces in the living, dining and kitchen (D025); keep or replace them.

**Tasks:**

1. Write a staging brief per room (style, key pieces), consistent with the approved look, and get the owner's approval.
2. Source furniture, decor and rugs through the asset vetting process. Check every model's real-world dimensions against a 1 m reference.
3. Place everything with clearances that respect door swings and circulation. No intersections, no floating objects.
4. Take stills per room and run the checklist.

**Outputs:** the staging sub-level, ASSET_SOURCES.md rows, stills.

**Verification:** the checklist passes (scale, contact shadows, intersections). Every asset is registered. Total memory and fps are recorded.

**Exit criteria:** the owner approves the staging, which is labelled `staging` in the docs.

**Agent setup:** default model.

---

## Visual review checklist (use in every realism session)

- Scale: tiles, boards, bricks and fixtures read at real size next to the 1 m cube.
- Materials: no obvious repetition, no plastic-looking paint or porcelain, no mirror-sharp floors unless intended. Roughness varies.
- Light: no light leaks, contact shadows present, plausible exposure, windows not blown out unless intended.
- Geometry: no floating or intersecting objects, no z-fighting, no missing faces, no reflections of missing geometry.
- Accuracy: the dressed room still passes the verify script, and fixture directions are unchanged.
- Honesty: provisional finishes and staging are labelled in the session record.
- Motion (for clips): no flicker, ghosting, exposure pumping or camera collisions.

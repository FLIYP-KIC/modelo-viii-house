# Realism and presentation brief

Goal requested by the owner: a house that appears physically present, with convincing texture, light, shadows and a sales-style walkthrough. Current v2 is a dimensional/fixture-review draft with generic products and provisional staging. Moving it to another renderer alone does not finish the scene.

## First reference area

Complete the living/kitchen area and a small bathroom import test before styling the entire house. Produce a daytime wide view, a close surface view and a short moving-camera test. Label unselected finishes as proposed; obtain an owner decision before calling a palette final.

## Work that affects realism

- Geometry: correct trim/frame profiles, glass thickness, door reveals, countertop edges, cabinet gaps, grout and subtle edge rounding. Preserve drawing dimensions and flag conflicts.
- Materials: colour, roughness and normal/bump maps at physical scale; restrained variation and plausible reflectance. Start with mostly 2K textures on the baseline Mac and increase selected close-up surfaces if needed. Material size should fit actual tiles/boards. [Epic's material principles](https://dev.epicgames.com/documentation/unreal-engine/physically-based-materials-in-unreal-engine).
- Lighting: sun/sky, real fixture locations/brightness/colour and balanced exposure. Check corners, window reveals, mirrors, glass and shadow contact. Record whether location/time/orientation is real or illustrative.
- Context: plausible terrain, driveway edges, vegetation and surrounding reflections/shadows. No surveyed lot or final site design is available yet.
- Camera: human eye height, restrained wide-angle lenses, slow intentional moves, controlled exposure/white balance and modest depth of field. Avoid using heavy effects to hide missing details.
- Performance: record hardware, viewport resolution, measured frame rate and asset/texture budget. Increase one quality setting at a time. A final offline video may render more slowly than an interactive experience.

## Review before broad rollout

Inspect full-resolution stills for repeated textures, wrong scale, overly glossy paint, floating objects, intersecting furniture, light leaks and reflections of missing geometry. Review movement for flicker, ghosting, abrupt exposure and camera collisions. Compare dimensions against source separately from judging appearance.

Blender Cycles with Metal is also a final-image option on Apple Silicon; choose based on the desired interactive/video deliverable and tested results. [Blender GPU rendering](https://docs.blender.org/manual/en/4.2/render/cycles/gpu_rendering.html). No rendering choice guarantees realism without the detail/material/lighting work.

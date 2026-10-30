# Current status

Updated: 2026-10-30. Revision: v2. Phase: reviewed Blender visualization; Unreal transfer not yet demonstrated.

## Current assets

- Geometry master: [Modelo-VIII-reviewed-v2.blend](../assets/models/Modelo-VIII-reviewed-v2.blend), scene `Modelo VIII - Architectural Model`.
- Presentation checkpoint: [Modelo-VIII-marketing-tour-v2.blend](../assets/models/Modelo-VIII-marketing-tour-v2.blend), scene `Marketing Walkthrough`.
- Current video: [walkthrough v2](../assets/video/Modelo-VIII-walkthrough-v2.mp4), 60 seconds, 1280×720, H.264 at 24 fps, AAC stereo. Original frames were 6 fps, interpolated during encoding.
- The two Blender files are separate copies. Future changes require an explicit presentation refresh.

## Evidence and confidence

- Owner confirmed that the supplied Santa Isabel-named PDF is the intended Montecentro/Carolina design.
- Prior v2 review compared A-1 (PDF 2), A-5 (PDF 6), A-6 (PDF 7), and floor/roof references on A-3/A-4. Fixture directions, primary basin count, window D/E/F module counts, slab width and floor/roof geometry were checked. See [revision review](../archive/review-notes/revision-2-audit.md) and [evidence](../evidence/v2/).
- Prior video validation decoded the entire file and reviewed 16 shots. This is recorded historical evidence, not a claim that repository CI renders or visually inspects video.
- Bootstrap copies retain original bytes; asset registry records SHA-256 and sizes. Read-only Blender 5.2.3 audits of both current files passed 25 checks each: evaluated slab dimensions/levels, actual WC geometry direction, primary basins, D/E/F counts and external image/library availability. Reports are under evidence/v2/bootstrap-*.json. This is geometry regression and dependency review, not comprehensive drawing certification.

## Limits

Generic fixtures, simplified construction, provisional finishes and virtual furniture remain. Hidden structure/services, roof drainage falls, precise weatherproofing and site survey are incomplete. Door sizes, stair annotations, front glazing head heights and printed area totals require reconciliation. No construction certification is implied.

No .uproject, exported FBX, verified Unreal version or successful import/reimport evidence exists in this repository. Unreal installation on the owner's computer is not assumed. The Blender MCP connection does not itself establish Unreal control.

## Next milestone

Confirm Unreal/tool prerequisites, export one small room, verify scale/collision/reimport, then complete a living/kitchen material and lighting reference. Resolve drawing conflicts before claiming a fully coordinated model. [Handoff](HANDOFF.md) · [backlog](BACKLOG.md).

## Repository publication

Published to the private FLIYP-KIC/modelo-viii-house repository on 2026-10-30; initial local and remote main hashes matched. GitHub Actions is configured and was triggered. Read the run for the current commit to establish its latest result. GitHub reports branch protection requires Pro for this private repository, so CI and PR rules currently rely on the working agreement rather than an enforced merge gate. [Verified settings and commands](REPOSITORY_SETTINGS.md).

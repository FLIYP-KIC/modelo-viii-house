# Decision record

Add dated decisions with context, evidence and consequences. Supersede explicitly rather than deleting earlier reasoning. A proposed decision is not owner approval.

## D001 — use the supplied design (owner confirmed, prior conversation)

The PDF filename says Santa Isabel, while title blocks identify Montecentro, Carolina, September 2024. The owner explicitly said to use this design. Preserve both identities. Actual lot location and orientation remain unconfirmed.

## D002 — preserve the plan-derived unit basis (established in v1/v2)

A-1 vectors were interpreted at 18 PDF points per foot. Geometry uses metres with Imperial display, unit scale 1. Use the documented slab width and datums as regression checks. Printed area totals conflict and were not used to scale geometry. See MODEL_REFERENCE.md.

## D003 — room-specific fixture direction (v2 correction)

The shared generic toilet orientation was wrong in two rooms. V2 uses explicit facing vectors, source references and corrected geometry for each WC. New fixtures must be compared individually with plan/elevation evidence.

## D004 — Blender master and Unreal presentation (recommended workflow, 2026-10-30)

Keep architecture in Blender and presentation materials, lighting, landscaping, interaction and cinematic sequences in Unreal. Use a tested export/reimport path before optional bridge tools. This is the planned workflow, not evidence of a completed integration or an owner-approved final finish scheme.

## D005 — shared repository memory (owner requested, 2026-10-30)

The owner requested a new private GitHub repository with rules and documents usable by other AI agents. AGENTS.md is canonical policy; provider entry files direct agents there. Status, handoff, session records, changelog, decisions and evidence travel with every PR. Credentials, provider-private chat history and machine configurations do not.

## D006 — preserve original evidence, supply safe entry points (bootstrap, 2026-10-30)

Keep original script snippets and v1 outputs as an explicitly historical archive. Do not claim a reproducible pipeline that was never established. Provide new repository-relative, non-mutating auditing commands; a supported rebuild/export pipeline is a separate future task.

## D007 — binary storage and update review (bootstrap, 2026-10-30)

Current assets are small enough individually for ordinary Git; register hashes and prohibit text merges. No Git LFS storage service is configured at bootstrap. Before adding large Unreal assets, select and document an appropriate LFS/storage arrangement with its access and cost implications. Keep generated caches and image sequences out of Git. Default subsequent shared changes to branches/PRs; CI is not a guarantee of enforced branch protection.

Publication verification on 2026-10-30 confirmed private visibility. The branch-protection API returned HTTP 403 requiring Pro for this private repository. Retain privacy and the documented/CI-checked working agreement; do not make the repository public or buy an upgrade as an implicit workaround. See REPOSITORY_SETTINGS.md.

## D009 — full-house build plan and tool security gate (owner requested, 2026-11-01)

The owner asked for a complete, session-by-session plan to bring the whole house from the Blender master into Unreal Engine as a realistic, cinematic, 1:1 representation of the architect's and engineers' drawings. The plan must be readable by any AI agent. The owner also required a security check before anything downloaded is used on the computer.

Adopted:

- **docs/build-plan/** is the shared roadmap: 21 sessions, S00–S20, in five phases, with dependencies, owner gates, exit criteria, invariants and a change protocol. The session contents are proposals until S00 records the owner's scope decisions. AGENTS.md remains the canonical policy.
- **docs/TOOLING_SECURITY.md** is mandatory before installing or using any skill, plugin, MCP server, add-on, CLI tool or downloaded asset. It defines trust tiers, a read-before-download review, quarantine download, scans, least privilege, a register of verdicts and re-review on every update.

Consequences:

- Accuracy and realism are tracked separately, with tolerances.
- The engineers' sheets (S, E, P) enter scope through S04/S05.
- Nothing new is installed until S01 completes its reviews with owner approval.

## D008 — Mac rendering baseline (recommendation checked 2026-10-30)

Start with Lumen software ray tracing on the M4/16 GB environment and test a modest scene first. Epic lists software Lumen support on Apple Silicon; hardware RT support is experimental in current Mac documentation. Epic's documented Path Tracer requirements list Windows/DirectX 12. Re-check the installed UE release before choosing rendering features. Blender Cycles/Metal is another final-render option; Unreal is not required for photorealism. Sources are linked in BLENDER_TO_UNREAL.md.

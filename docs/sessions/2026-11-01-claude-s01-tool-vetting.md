# Session: plan S01, tool vetting and installation

## Identity

- Date/time/timezone: 2026-11-01, evening, America/Puerto_Rico.
- Agent/tool: Claude Code desktop app (Claude Opus 5.5), Claude Code CLI 2.1.238, UE 5.8.4, Blender MCP server 2.2.6 / add-on v1.8.
- Human request and authorized scope: the owner said "Commit and start S01". D014 approved vetting and, if the reviews passed, installing:
  - Epic's Unreal plugin and the engine MCP server;
  - a re-review of the Blender MCP;
  - an MCP scanner, with its data handling checked first.
  After the reviews the owner approved each install step individually: Blender MCP hardening, Unreal MCP set-up with an editor restart, the Claude plugin plus MCP entry, and the local scanner instead of Snyk.
- Branch and starting commit: `agent/claude-s01-tool-vetting-2026-11-01` from the S00 commit (PR #3, stacked on #2 and #1).
- Files/claims owned: `ModelVIII/ModelVIII.uproject`, which is local and untracked. Its plugin list was edited with the editor closed. No .blend opened for writing.

## Changes

- **Repository:**
  - `scripts/scan_quarantine.py` (new, offline scanner);
  - `evidence/tooling/2026-11-01-s01-tool-review.json` (new);
  - TOOLING_SECURITY.md (register verdicts; scanner step);
  - D015 in DECISIONS.md;
  - BLENDER_TO_UNREAL.md (MCP operating and safety rules);
  - VALIDATION.md (scan section);
  - build-plan tracker, S01 and S02 text;
  - BACKLOG (TOOL-001 done), STATUS, HANDOFF, CHANGELOG;
  - manifest.
- **Machine, outside Git:**
  - `ModelVIII.uproject` gained `ModelContextProtocol` and `EditorToolset`. A backup is in `~/Tools/config-backups/`.
  - Per-user `ModelVIII/Saved/Config/MacEditor/EditorPerProjectUserSettings.ini` now sets `bAutoStartServer=True` and `ServerPortNumber=8100`.
  - Epic's plugin was installed at local scope. A local-scope `unreal-mcp` HTTP entry points to 127.0.0.1:8100.
  - The `blender` MCP entry in `~/.claude.json` (user scope) and in the Claude Desktop config is pinned to `mcp-for-blender@2.2.6`, with `BLENDER_MCP_DISABLE_TELEMETRY=1` and `DISABLE_TELEMETRY=1`. Both configs were backed up first to `~/Tools/config-backups/` (mode 600).
  - Quarantine copies are under `~/Tools/quarantine/`.
- Unreal Editor was quit and relaunched twice: once to enable the plugins, once to move the port. Nothing was unsaved ("All Saved" earlier).

## Evidence

- **Epic plugin:**
  - Reviewed `0e27bde2b55c` (v3.1.2) in quarantine: 12 files hashed, every skill and reference file read, no hidden instructions.
  - The only script, `hooks/unreal-context.sh`, walks up looking for `.uproject` markers and prints JSON. It makes no network calls and writes nothing.
  - The offline scan was clean apart from two documentation URLs.
  - The official marketplace pins `a6aa73ada02a` (v3.1.1). Its diff from the reviewed commit is docs-only plus a version bump, and the installed cache matches `a6aa73a` byte for byte, apart from `.git` and `.in_use`.
- **Engine MCP:**
  - It uses the engine HTTP server, whose default `BindAddress` is `localhost`, so the listener is `127.0.0.1:8100`. `ValidateOriginHeader` rejects non-localhost browser Origins.
  - `AllToolsets` would also enable `MCPClientToolset` (connections to other MCP servers) plus game toolsets. It was refused in favour of `EditorToolset`.
  - The first start failed with `HttpListener unable to bind to 127.0.0.1:8000` because Docker Desktop holds port 8000, so the server moved to 8100.
  - The log notes the EULA terms for data sent to an LLM, and that the server registers `FEngineAnalytics` as its analytics provider.
  - Tool descriptions for all 19 exposed toolsets were saved and scanned: clean.
  - Smoke test over HTTP:
    - `initialize` succeeded;
    - `tools/list` returned the 3 meta-tools;
    - `list_toolsets` and `get_current_level` (`/Game/ThirdPerson/Lvl_ThirdPerson`) succeeded;
    - `load_level` loaded `/Game/House/Maps/L_PIPE001_PowderRoom`;
    - `find_actors` returned 45 objects, which is the 38 actors in `exports/pipe001-powder-room/unreal-import-check.json` plus 7 engine-internal actors.
  - `claude mcp get unreal-mcp` reports Connected.
- **Blender MCP:**
  - 41 server files and the 7,000+-line add-on were scanned.
  - Found: an unpinned `uvx mcp-for-blender` launch, and anonymous usage telemetry (tool name, success, duration, session) sent to a Supabase endpoint unless an env var disables it, even with consent off.
  - The add-on checks GitHub `main` for updates on Blender startup. That is a network read; installing needs a click.
  - The cloud integrations call the network only when enabled.
  - `exec` of agent-supplied code is the add-on's purpose.
  - After hardening, `claude mcp get blender` reports Connected with the pinned version and env vars.
- **Snyk agent-scan** (Apache-2.0): its README says it needs a Snyk account and token and sends MCP configs, tool descriptions and skill content to the Agent Scan API. Not adopted.
- **Scanner self-test:** a planted folder (zero-width character, injection phrase, curl-pipe script, Mach-O header, link to `/etc/hosts`, 300-character blob) raised all six flags.

## Validation

- Local scans, smoke tests and config checks: as above.
- `/verify` before commit: see the commit. `python3 scripts/check_project.py` and the continuity check: see the PR.
- Claude Code's own MCP connection: the `unreal-mcp` tools appeared in this chat after installation. `call_tool` → `SceneTools.get_current_level` returned `/Game/House/Maps/L_PIPE001_PowderRoom`: passed.
- Not yet observed: the Blender MCP running with the pinned version and telemetry env vars. It takes effect when the Blender MCP server next restarts, which is a new session. `claude mcp get blender` already reports the new configuration as Connected.

## Open questions

- Editor usage analytics: whether to turn off "Send usage data" in Unreal's Editor Preferences → Privacy. That is an account and privacy setting, so it is the owner's choice.
- Other machines need the same per-user steps; see the register's Notes column.
- PR #1–#3 are open. S02 needs PR #1 merged.

## Next action

S02, the Unreal project baseline (move to `unreal/ModelVIII`, First Person pack, settings, D013 archive routine), once PR #1 is merged. S04, the drawing register, can start now. New Claude Code sessions in this folder load the plugin and the `unreal-mcp` connection automatically. The working copy is saved and no claim is held; Unreal is running on the PIPE-001 level, unmodified.

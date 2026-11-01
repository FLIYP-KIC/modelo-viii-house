# Tool, skill and download security

Status: adopted with the build plan on 2026-11-01 (D009). Applies to every agent and to the owner's machine. It covers:

- AI skills and plugins;
- MCP servers;
- Blender add-ons and Unreal plugins;
- command-line tools;
- downloaded assets (textures, HDRIs, IES profiles, 3D models, fonts, audio).

Nothing is installed or used on the project machine until it has a register row with verdict **approved** and the owner has agreed to the install.

## Why this matters here

These tools run with the owner's user permissions on a Mac that holds private drawings, the Git credentials and other projects.

- An MCP server or plugin can read files, run code and reach the network.
- Epic's Unreal plugin, for example, can run arbitrary Python inside the editor.
- A skill or tool description can carry hidden instructions aimed at the AI ("tool poisoning").
- A .blend file can carry auto-running Python.
- A later update can change a tool that was safe when reviewed (a "rug pull").

## Trust tiers

| Tier | Examples | Default |
| --- | --- | --- |
| A, first party | Epic Games (engine plugins, official repositories), Anthropic official plugin marketplace, Blender Foundation, Apple | Review still required, but a light one: source, version, permissions |
| B, established community | Widely used, maintained, licensed open-source projects with real maintainers and history | Full review |
| C, unknown or new | Few users, anonymous author, no licence, recent single-commit repositories, binaries without source, "registry" mirrors of other people's skills | Avoid. Use only if the owner explicitly accepts the risk after a full review |

Tier is a starting point, not a verdict. A first-party tool can still be too powerful for a task.

## Review procedure (code: skills, plugins, MCP servers, add-ons, CLI tools)

Record every step's result in the register row and the session record.

1. **Identify:**
   - the exact source URL;
   - the owner/organisation;
   - the licence;
   - the latest release or commit, pinned as a **commit SHA** or exact version, never `latest`;
   - stars and forks as weak signals only;
   - the date of the last commit;
   - open security issues or advisories.
2. **Read before download.** List the files through the GitHub API or the website, without cloning. Read **every executable or auto-run part**:
   - hooks;
   - shell, Python or JS scripts;
   - `package.json` scripts (`preinstall`/`postinstall`);
   - `setup.py`/`pyproject` build hooks;
   - Blender `register()` code;
   - Unreal module startup code;
   - Claude `hooks.json`;
   - MCP server tool registration.
   Look for:
   - network calls (URLs, telemetry, update checks);
   - file access outside the project;
   - reads of credentials, SSH keys, keychains, browser data or environment variables;
   - shell execution and `eval`/`exec`;
   - obfuscated or minified code;
   - downloaded-at-runtime code;
   - bundled binaries.
3. **Check what the AI will read.** Read skill files (`SKILL.md`, references) and MCP tool names and descriptions for hidden instructions: text telling the agent to ignore rules, exfiltrate data, run commands or hide actions. Any such text means **reject**.
4. **Quarantine download.** Download the pinned version into `~/Tools/quarantine/<name>@<sha>/`, a new empty folder outside any repository. Do not run installers there. Then:
   - Record SHA-256 checksums.
   - Use `npm pack` / `npm install --ignore-scripts`, or `pip download --no-deps` followed by inspection, rather than an install that runs code.
   - Never run an interpreter from inside the quarantine folder. Pass file paths to tools instead, and use `python3 -I` for any Python that reads them.
5. **Scan.** Use the scanners that fit the code. A scanner must itself have passed this procedure, and its own data handling must be checked: some MCP scanners send tool descriptions to a remote API, which needs owner consent.
   - Python: `bandit -r`.
   - JS: `npm audit` against the lockfile.
   - Secrets: a grep for keys/URLs, or a vetted secret scanner.
   - MCP servers and skills: a vetted MCP scanner such as Snyk's `mcp-scan` (`--skills` for skills).
   - macOS binaries and apps: `codesign --verify --deep --strict` and `spctl --assess`.
   - Optional: look up the file **hash** (never the file) on VirusTotal.
6. **Least privilege on install.**
   - Enable the tool only in the project that needs it, not globally.
   - Keep MCP servers on localhost and never expose ports.
   - Keep per-tool approval prompts on. Do not use permission-skipping modes while powerful tools are loaded.
   - Keep machine configs such as `.mcp.json` and API keys out of Git; stage keys in a gitignored `.env.local`.
   - Turn off optional telemetry and external generators unless the owner wants them.
7. **Smoke test** the smallest real task. Confirm the tool does what the review expected, and nothing else, by checking the logs and network prompts.
8. **Register:** add or update the row below with the verdict, the pinned version, the permissions granted and the uninstall steps.
9. **Re-review on every update.** Diff the new version against the reviewed SHA and repeat steps 2–5 for the changed files. A tool whose descriptions or hooks change without explanation is suspended until reviewed.

## Review procedure (assets: textures, HDRIs, IES, models, audio, fonts)

1. **Source and licence:**
   - Record the creator, URL, licence and its exact terms (commercial use, redistribution, private-repository storage, AI-service sharing) in docs/ASSET_SOURCES.md **before** use.
   - Prefer CC0 sources (Poly Haven, ambientCG) and manufacturer downloads with stated terms.
   - Fab/Megascans: check each asset's licence tier. Most new Megascans assets are no longer free (since 2025), so the S00 budget decision applies.
2. **File types:**
   - Accept image formats (PNG, JPG, EXR, TIFF), IES text files, FBX, glTF/GLB, USD and OBJ.
   - Treat `.blend` files as code-carrying: open them only with auto-run scripts disabled, and inspect their text blocks and drivers first.
   - Reject executables, installers, `.app`/`.pkg`/`.dmg` from unknown sources, archives with scripts, and anything with double extensions.
3. **Quarantine and check:**
   - Download into a new folder under `~/Tools/quarantine/`.
   - Record checksums.
   - Unzip there only.
   - Confirm the contents match the description (sizes, formats).
   - Check model scale against a 1 m reference before use.
4. **Storage:** keep restricted-licence assets out of Git, per ASSET_SOURCES.md and the STORE-001 decision.

## Register

Verdicts:

- `approved`: may be installed or used as scoped.
- `pre-reviewed`: the read-only review was done and nothing was downloaded; install-time steps 4–8 are still required.
- `in use, re-review due`: installed before this policy.
- `candidate`: not reviewed.
- `not adopted`
- `rejected`

| Tool / source | Tier | Pinned version | Licence | What it can do | Verdict (date, reviewer) | Notes and uninstall |
| --- | --- | --- | --- | --- | --- | --- |
| Epic `unreal-engine-skills-for-claude-code` plugin ([GitHub](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin)) | A | v3.1.2, commit `0e27bde2b55c` (2026-10-23) | MIT | Skills plus a SessionStart hook. Connects Claude to the editor's MCP server; `execute_tool_script` runs arbitrary Python in the editor | pre-reviewed (2026-11-01, Claude Code): repository files read through the API. Content: 3 skill folders, `plugin.json`, `hooks.json`, `hooks/unreal-context.sh`. The hook only walks up from the working directory looking for `.uproject` markers and prints a JSON note: no network, no writes. Listed in Anthropic's official marketplace | Owner approved for vetting and install in S01 (D014). Install: `/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official`. Uninstall: `/plugin uninstall …`. Server binds localhost:8000; any local process can connect |
| UE 5.8 engine plugins `ModelContextProtocol` (experimental) and `AllToolsets` | A | Ships with UE 5.8.4 | Epic EULA | In-editor MCP server and the toolsets it exposes | pre-reviewed (2026-11-01): present at `Engine/Plugins/Experimental/ModelContextProtocol`, `EnabledByDefault: false` | Owner approved for S01 (D014). Enable per project only. Disable in the project's plugin list to remove |
| Blender MCP: `mcp-for-blender` server + Blender add-on ([GitHub](https://github.com/ahujasid/blender-mcp)) | B | Server 2.2.6 (via uv); add-on v1.8, protocol 15 | MIT | Runs arbitrary Python in the live Blender session; optional asset-library and 3D-generation integrations | in use, re-review due (installed before this policy). Observed 2026-10-30: asset libraries and generators off, telemetry off | Re-review approved for S01 (D014). Keep generators off unless the owner approves (they may cost credits and send data out) |
| [ChiR24/Unreal_mcp](https://github.com/ChiR24/Unreal_mcp) | B/C | — | — | Community Unreal MCP bridge claiming UE 5.0–5.8 | not adopted: Epic's first-party server covers the need | Revisit only if Epic's server lacks something essential |
| Snyk/Invariant `mcp-scan` | B | — | — | Scans MCP configs and skills for tool poisoning and rug pulls | candidate, owner approved for vetting (D014) | Review in S01, including whether it uploads tool descriptions to a remote service; no private content leaves the machine without separate consent |
| Poly Haven (polyhaven.com) | B (assets) | per asset | CC0 | Textures, HDRIs, models | candidate source | Asset procedure applies per download |
| ambientCG (ambientcg.com) | B (assets) | per asset | CC0 | PBR textures | candidate source | Asset procedure applies per download |
| Fab / Megascans (fab.com) | A (assets) | per asset | Fab licence tiers vary | Scanned materials and models | candidate source: free items only (D014) | Per-asset licence check; paid items are excluded by the free/CC0 budget |
| Blender built-in USD exporter / UE USD importer | A | Blender 5.2.3 / UE 5.8.4 | Bundled | Alternative to FBX for the full-house export | candidate (S07 comparison) | Built in; nothing to download |

## Incident response

If a tool behaves unexpectedly, it may have made unexplained network calls, file changes, prompts to run commands, or changes to its descriptions. In that case:

1. Stop it and disable it.
2. Save logs.
3. Check `git status` and recent file changes.
4. Rotate any credential it could have read.
5. Record the incident in the session record and set the register verdict to `rejected` or `suspended`.

Then tell the owner.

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
   - Every folder: `python3 -I scripts/scan_quarantine.py <folder> --output work/<name>.json`, an offline check for scripts, binaries, hidden Unicode, AI-directed instruction phrases, URLs, encoded blobs and risky calls.
   - MCP servers: also save each tool description (`tools/list`, or `describe_toolset` for Unreal) into the quarantine folder and scan it.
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
| Epic `unreal-engine-skills-for-claude-code` plugin ([GitHub](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin)) | A | Installed v3.1.1 = commit `a6aa73ada02a` (the marketplace pin); reviewed `0e27bde2b55c` (v3.1.2), with a docs-only diff | MIT | Skills plus a SessionStart hook; drives the editor's MCP server, whose `execute_tool_script` runs Python in the editor | **approved** (2026-11-01, Claude Code, S01): every file read; the hook makes no network calls and no writes; local scan clean; installed files identical to the commit. Evidence: evidence/tooling/2026-11-01-s01-tool-review.json | Installed with `claude plugin install unreal-engine-skills-for-claude-code@claude-plugins-official --scope local`. Uninstall: `claude plugin uninstall unreal-engine-skills-for-claude-code@claude-plugins-official --scope local`. Re-review when the marketplace pin changes |
| UE 5.8 engine plugins `ModelContextProtocol` (experimental) and `EditorToolset` (not `AllToolsets`) | A | Ship with UE 5.8.4 | Epic EULA | In-editor MCP server; actor, asset, material, mesh, texture, scene, Blueprint, log and editor tools, plus `execute_tool_script` | **approved, least privilege** (2026-11-01, S01). Server binds 127.0.0.1 only and rejects non-localhost browser Origins. Tool descriptions for 19 toolsets were scanned and are clean. Smoke test passed. `AllToolsets` was refused: it adds an outbound MCP client and game toolsets | Enabled in `ModelVIII.uproject`; auto-start and **port 8100** in per-user `Saved/Config/MacEditor/EditorPerProjectUserSettings.ini` (port 8000 belongs to Docker Desktop). Claude connects through `claude mcp add --transport http unreal-mcp http://127.0.0.1:8100/mcp --scope local`. Usage data goes to Epic per the editor's privacy settings. Remove by deleting the two plugin entries and `claude mcp remove unreal-mcp -s local` |
| Blender MCP: `mcp-for-blender` server + Blender add-on ([GitHub](https://github.com/ahujasid/blender-mcp)) | B | Server **pinned `mcp-for-blender@2.2.6`**; add-on v1.8 (sha256 `6c2917c1…3801f`) | MIT | Runs arbitrary Python in the live Blender session; optional cloud asset and 3D-generation integrations | **approved with conditions** (2026-11-01, S01). Found: an unpinned launch, and anonymous usage telemetry sent even without consent. Fixed: pinned, and telemetry disabled by env vars in the Claude Code and Claude Desktop configs (backups in `~/Tools/config-backups`). The add-on's startup update check only reads from GitHub | Keep the integrations off. Do not click the add-on's "Update" button without a re-review. Socket on localhost:9876 |
| [ChiR24/Unreal_mcp](https://github.com/ChiR24/Unreal_mcp) | B/C | — | — | Community Unreal MCP bridge claiming UE 5.0–5.8 | not adopted: Epic's first-party server covers the need | Revisit only if Epic's server lacks something essential |
| Snyk `agent-scan` (formerly Invariant `mcp-scan`) | B | — | Apache-2.0 | Scans MCP configs and skills for tool poisoning | **not adopted** (2026-11-01, S01): needs a Snyk account and uploads tool descriptions and skill text to Snyk; the owner chose the local scanner | Replaced by `scripts/scan_quarantine.py` (offline, standard library) |
| Poly Haven (polyhaven.com) | B (assets) | per asset | CC0 | Textures, HDRIs, models | **approved per asset** (2026-11-03, S10, owner approved the four downloads): Painted Plaster Wall, Concrete Wall 008, Oak Veneer 01 (2K JPG/PNG maps) and the Kloofendal 48d Partly Cloudy Pure Sky HDRI (2K .hdr). Image files only; MD5s matched Poly Haven's API; local scan in `evidence/lookdev/`. **2026-11-09, S11 staging (D028):** the owner approved nine 2K glTF models (the .gltf JSON, its .bin buffer and JPEG/PNG textures; each .gltf references only its own files) and two 2K fabric texture sets; all MD5s matched; local scan clean (`evidence/lookdev/2026-11-09-s11-staging-downloads.json`). **2026-11-11, S11 family room (STAGE-001):** the owner approved five 2K glTF models (Modern Wooden Cabinet, Modern Coffee Table 01, Drawer Cabinet, Wine Bottles 01, Ceramic Vase 04; 34 files, 29 MB) into their own quarantine folder; all MD5s and sizes matched the API; references are the models' own files; the wine bottles use the glTF material extension KHR_materials_transmission (data only); local scan clean (`evidence/lookdev/2026-11-11-s11-family-room-downloads.json`). **2026-12-01, S15 step 3 part 3 (D047), the plants:** the owner approved five 1K glTF models one at a time, each asked for with its name, source and size (Jacaranda Tree 215 MB, Island Tree 02 46 MB, Searsia Lucida 20 MB, Periwinkle Plant 3 MB, Grass Medium 01 3 MB; 37 files, 287 MB) into `~/Tools/quarantine/2026-12-01-s15-polyhaven-plants/`; fetched from dl.polyhaven.org only, each file capped at its listed size; all MD5s and sizes matched the API; references are the models' own files; extensions KHR_materials_specular, KHR_materials_ior, KHR_texture_transform (data only); local scan clean (`evidence/lookdev/2026-12-01-s15-plants-downloads.json`). **2026-12-02, LOOK-005:** the owner approved the same plants' five 1K transparency maps (PNG, 1.35 MB in all, shown with their names and sizes: "Yes, download them") into `~/Tools/quarantine/2026-12-02-s15-polyhaven-plant-alphas/`; dl.polyhaven.org only; all MD5s and sizes matched; local scan clean (`evidence/lookdev/2026-12-02-s15-plant-alpha-downloads.json`) | Asset procedure applies to every further download; rows in ASSET_SOURCES.md |
| ambientCG (ambientcg.com) | B (assets) | per asset | CC0 | PBR textures | **approved per asset** (2026-11-09, S11 step 3, owner approved the download): Marble 021, 2K JPG zip. 2026-11-17, S13 step 3 (D041), owner approved: Concrete 034, 2K JPG zip, the same checks (size against the API, SHA-256s, two maps extracted, scan clean; `evidence/lookdev/2026-11-17-s13-texture-downloads.json`); the four candidates' 512 px previews were fetched first for the owner's choice. ambientCG publishes no checksums, so the zip's size was matched against its API and SHA-256s recorded on arrival (trust on first use: the hashes prove the files are unchanged since download, not that they are what ambientCG served; acceptable for scanned CC0 JPEGs kept in quarantine); only the two JPEG maps were extracted, the zip's .blend (can carry Python) and other files stay unopened; local scan in `evidence/lookdev/2026-11-09-s11-texture-downloads.json` | Asset procedure applies per download; rows in ASSET_SOURCES.md. A zip's .blend is never opened |
| Wikimedia Commons (commons.wikimedia.org; files from upload.wikimedia.org) | B (assets) | per file | per file: public domain or CC0 only (D051) | Images of public-domain paintings (JPEG) | **approved per asset** (2026-12-05, S16, D052; the owner approved the nine files, shown with their names, source and sizes, 10.9 MB: "Approve and download"): nine JPEGs of paintings by Oller and Campeche into `~/Tools/quarantine/2026-12-04-s16-wall-art/`; read-only API queries (`prop=imageinfo`) for licence, size and SHA-1 with a generic user agent and no personal data; files fetched over HTTPS only from upload.wikimedia.org; all sizes and SHA-1s matched the API; each opened with Pillow under `python3 -I`, no bytes after any image's end; local scan clean (`evidence/v3/s16-art/art-downloads.json`) | Asset procedure applies per file; licence read from each file's Commons record (CC BY-SA and other attribution licences excluded by D051); rows in ASSET_SOURCES.md |
| Fab / Megascans (fab.com) | A (assets) | per asset | Fab licence tiers vary | Scanned materials and models | candidate source: free items only (D014) | Per-asset licence check; paid items are excluded by the free/CC0 budget |
| USGS 3DEP elevation image service (elevation.nationalmap.gov) | A (data) | Read-only HTTPS queries; no install | US Government, public domain | Answers elevation rasters for a map window | **approved** (2026-11-27, S15, the owner asked to use public elevation and lidar data): `scripts/fetch_site_terrain.py` sends the 500 m window around the owner's pin; 2026-11-30 (D046, the owner chose real land, one download of at most 5 MB): `scripts/fetch_site_far.py` sends the 21.5 km square around it, stops reading past 5 MB and asks for a compressed answer | The heights are committed without the window's coordinates; nothing to uninstall |
| OpenStreetMap Overpass API (overpass-api.de) | B (data) | Read-only HTTPS queries; no install | ODbL (attribution) | Answers map features (streets, buildings) around a point | **approved for the survey** (2026-11-27, S15 step 1, with the owner's go-ahead to look the pin up on public maps): one query, 350 m around the pin | Used in scratch scripts; pictures carry "© OpenStreetMap contributors". Since S15 step 3 (D047, the owner's approval, 2026-12-01) the building footprints of that one answer are committed as `assets/site/existing-houses.json`, in house metres only (no ids, tags or coordinates, credited); no new query was made |
| UE 5.8 engine plugin `MovieRenderPipeline` (Movie Render Queue) | A | Ships with UE 5.8.4 (plugin 1.3) | Epic EULA | Renders level sequences to image files in a Play-in-Editor window. Its executors can also open a socket, send HTTP requests and run a command-line encoder (FFmpeg); this project uses none of these | **approved for session use** (2026-11-10, Claude Code, S11 step 6; the owner approved the render plan). Bundled with the engine, nothing downloaded. Its dependencies (SequencerScripting, OpenColorIO, EditorScriptingUtilities, ConsoleVariables, ActorLayerUtilities, NamingTokens, ChaosClothAsset) are bundled Epic plugins. `scripts/unreal/render_s11.py` calls only the queue, the PIE executor and the render settings. Usage data goes to Epic per the editor's privacy settings | Not in `ModelVIII.uproject`: switched on for one editor session by starting Unreal with `-EnablePlugins=MovieRenderPipeline` (a non-shipping build switch, PluginManager.cpp), so nothing in the project changes. To stop using it, start Unreal without the switch. Adding it to the .uproject (S19) needs a decision |
| macOS AVFoundation, CoreGraphics and CoreImage through `swift` scripts (`scripts/encode_clip.swift`; `scripts/crop_clip.swift` from S17, the same frameworks, local files only) | A | macOS 26.5 frameworks; Swift 6.2.1 from the installed Xcode toolchain | Apple (part of macOS) | Read the PNG frames and write and read local video files; no network | **approved** (2026-11-10, Claude Code, S11 step 6): built into macOS, nothing installed; used instead of FFmpeg, which is not installed and would need its own review. The script never replaces an existing file | Nothing to uninstall. The full-decode check stands in for FFmpeg's in docs/VALIDATION.md |
| Blender built-in USD exporter / UE USD importer | A | Blender 5.2.3 / UE 5.8.4 | Bundled | Alternative to FBX for the full-house export | **tested, not adopted** (2026-11-02, S07b, D018). The UE USD Importer plugin (Epic, first party, bundled) was enabled in `ModelVIII.uproject` for the test only, with the owner's approval, and removed again afterwards. Interchange's USD translator, the separate InterchangeOpenUSD plugin, is experimental in 5.8.4 and was not enabled | Built in; nothing to download. To repeat the test, add `{"Name": "USDImporter", "Enabled": true}` to the .uproject plugins, restart the editor, then remove it |

## Incident response

If a tool behaves unexpectedly, it may have made unexplained network calls, file changes, prompts to run commands, or changes to its descriptions. In that case:

1. Stop it and disable it.
2. Save logs.
3. Check `git status` and recent file changes.
4. Rotate any credential it could have read.
5. Record the incident in the session record and set the register verdict to `rejected` or `suspended`.

Then tell the owner.

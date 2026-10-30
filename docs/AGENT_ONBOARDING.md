# Use this project with another agent

## Access

The repository is private. Sign in with a GitHub account that has access; authorize the chosen agent's GitHub connection for this repository if required. Never paste a personal access token into a chat, committed file or URL. Another agent's connection is independent of the connection used to create this repository.

For a local agent:

```sh
gh repo clone FLIYP-KIC/modelo-viii-house
cd modelo-viii-house
python3 scripts/check_project.py
```

Open this folder in the agent. Start with AGENTS.md, README.md, STATUS, HANDOFF, DECISIONS and BACKLOG. Give a concrete task. Ask the agent to identify the current asset and outstanding conflicts before editing. A chat-only agent may need the documents and selected files supplied directly; access to GitHub text does not necessarily include local Blender execution or large binary downloads.

## Shared memory vs provider memory

AGENTS.md is the shared policy. Durable facts and work state live in docs/, project.json, evidence/ and Git history. Private provider memories and past chats are supplementary; they cannot substitute for this record. New user decisions must be written to the repository so the next agent can see them.

| Entry file | Intended client |
| --- | --- |
| AGENTS.md | Agents supporting AGENTS.md, including Codex |
| CLAUDE.md | Claude Code |
| GEMINI.md | Gemini CLI |
| .github/copilot-instructions.md | GitHub Copilot |
| .cursor/rules/project.mdc | Cursor project rule |
| .windsurf/rules/project.md | Windsurf project rule |

These are short pointers with essential reminders. They are not independent copies of the policy. Loading varies by product/version/settings; if the client does not follow a pointer, explicitly attach/read AGENTS.md and the current handoff. Do not assume perfect compliance merely because a file exists. No provider hooks, credential configuration or automatic messaging are installed.

## Tool checks

Python 3.11+ runs repository checks without extra packages. Blender baseline is 5.2.3 LTS. Set BLENDER_BIN when it is not discoverable. A cloud agent without Blender must mark model execution/visual checks as unrun. Blender MCP tools are optional; use only when connected to the correct instance/file. A successful Blender connection does not create an Unreal connection. Unreal setup is a separate milestone with version-specific Mac requirements.

## Finishing

Follow CONTRIBUTING.md. Every PR includes updated status/handoff/changelog plus a new session record. Supply evidence and commands, record failures honestly, and retain source drawing references. Git commits establish what was actually published; conversational claims do not.

Provider documentation checked during bootstrap: [Claude project memory](https://code.claude.com/docs/en/memory), [Gemini context files](https://geminicli.com/docs/cli/gemini-md/), [Copilot instructions](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/add-custom-instructions/add-repository-instructions), [Cursor rules](https://docs.cursor.com/context/rules-for-ai), [Windsurf rules](https://docs.windsurf.com/windsurf/cascade/memories).

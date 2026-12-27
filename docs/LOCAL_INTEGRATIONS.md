# Local integration map

ADF is the orchestration layer. These upstream projects remain separate; their
source trees and licenses are not copied into ADF. Pin and install each tool in
the environment where the coding agent runs. A path on one Windows machine is
not a portable installation.

| Project | Verified local source | ADF use | Activation |
| --- | --- | --- | --- |
| Agent Skills | `agentskills-main` | Skill format and progressive disclosure | ADF's own `skills/` via `Install-Skills.ps1` |
| Archify | `Archify-main` | Source-backed architecture HTML | Run its `bin/archify.mjs` only for requested diagrams |
| Mermaid | `mermaid-develop` | Diagram syntax and rendering library | Markdown Mermaid diagrams; rendering is host-specific |
| Serena | `serena-2.1.0` | Optional semantic symbol lookup | Configure a read-only MCP connection per agent/repo |
| Spec Kit | `spec-kit-1.5.1` | Requirements, clarification and planning | Install its `specify` CLI; initialize a target repo only after inspection |

The local paths used for inspection were under `D:\vinhvn\gitspace\`. Nothing
in ADF executes or installs these tools implicitly. Spec Kit 1.5.1 and Serena
2.1.0 require Python 3.11 or newer. The checked Mermaid tree requires Node
22.12 or newer and pnpm 12.26; it is not `mermaid-cli`. Archify has its own
Node CLI. Check its release requirements before use.

## Personal workflow

Install ADF in an approved Python environment with `python -m pip install -e .`.
In a target repo, run `adf start --root . --id TASK-001 --request "..."`.
This creates `.adf/index.json` and `.adf/tasks/TASK-001.json`. The task starts
as restricted and in intake. To open an agent, use `--run` and an explicit
route. For example, a repo and task you have classified public can use
`--classification public --run --route cloud`. The CLI auto-detects Codex then
Claude. A local route requires Codex with `--local-provider ollama` or
`--local-provider lmstudio`; ADF does not install or configure the provider.
The agent runs interactively in the target repo. The public classification is
your assertion; ADF does not scan the repo to prove it contains no secrets.
Use `adf memory-search --root . --query "MVP"` to retrieve only matching task
IDs, status and next actions; open a task file only when it is relevant.
Use `adf error-add --root . --id ERR-001 --symptom "..." --evidence "..."`
to record an observed agent error under `.adf/errors/`. This does not turn an
observation into a verified rule or auto-install a skill.
The agent uses the task record, approved spec and only relevant skills. It
records planned paths before editing and asks the developer about material
architecture, data, auth, dependency or scope decisions.

`.adf/` is ignored by the ADF starter itself. For a target repo, decide whether
to keep memory local or version it after removing sensitive content. Never
send its contents to an unapproved model or service. ADF does not currently
measure tokens; its context budget is UTF-8 bytes of selected source files.

## Requested third-party skills

The exact sources supplied by the developer are snapshotted under
`third_party/skills/`; see `third_party/README.md` for commit IDs, licenses,
roles and limits. Install only the relevant ones, for example:

```powershell
.\Install-Skills.ps1 -TargetRepo C:\path\to\repo -Agent both -ExternalSkills @('prompt-master','ponytail') -WhatIf
```

Review the dry run, then omit `-WhatIf`. The source tree is portable; the
installation itself is per target repo. `self-improvement` is the requested
replacement for napkin. The Context Engineering collection replaces
`mem-search`; install only a skill whose procedure matches the current task.
ADF's own `memory-search` reads repo-local task checkpoints without MCP.

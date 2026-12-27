# Agentic Development Framework (ADF) – Starter 0.2
**Controlled vibe coding** for Claude Code + Codex, Windows-first, language-neutral. Date: 2026-12-27.

## What's runnable?
- Standard-library Python CLI: curated local context pack; git scope audit; execute trusted configured checks; report tied to source snapshot. Local checks never authorize release.
- Automated utility tests; synthetic scenario benchmark; portable skill source; setup script; contracts, profiles, diagrams, handoff/ADR/evidence templates.
- CI recipes are examples; integrating organization-approved scanners and real project tests remains a required onboarding task. No autonomous commit/push/merge/deployment. No credentials or proprietary code included.

## Windows quick start (PowerShell)
For the personal CLI, install this package in an approved Python 3.10+
environment with `python -m pip install -e .`, then run
`adf start --root C:\path\to\repo --id TASK-001 --request "Build an MVP"`.
It creates a repo-local `.adf/` task checkpoint. Add `--run --route cloud
--classification public` only for a repo you have classified public; for a
local Codex provider use `--run --route local --local-provider ollama` (or
`lmstudio`). See
`docs/LOCAL_INTEGRATIONS.md` for the five local tool adapters and current
third-party skill snapshots. External skills are opt-in during installation.

Requires Git, Python 3.10+, PowerShell; Node 18+ for Archify, uv for Spec Kit/Serena. Verify packages and pin approved releases before installing. Extract into a disposable folder.
```powershell
py -3 -m unittest discover -s tests -v
py -3 benchmarks/run_examples.py
py -3 -m adf.cli --help
.\Install-Skills.ps1 -TargetRepo C:\path\to\sandbox-repo -Agent both -WhatIf
# After inspecting the copies, rerun without -WhatIf.
```
The installer copies ADF skills by default; use `-ExternalSkills` to select reviewed third-party skill snapshots. It never overwrites existing skills or modifies settings. In a repo with existing AGENTS.md/CLAUDE.md, merge relevant rules manually (do not replace).

For a new target repository, copy `adf/`, `templates/`, `profiles/` and appropriate docs. Prefer an owner-maintained central tool invocation rather than accepting policy/scripts from an untrusted PR. Create a change manifest outside the tracked repo or in its ignored .adf directory; fill the base SHA (`git rev-parse HEAD`), scope, risk, classification, and explicit paths. The base must refer to the intended baseline.
```powershell
py -3 -m adf.cli context --root . --manifest .adf\CR-001.json --route local --max-bytes 24000
py -3 -m adf.cli verify --root . --manifest .adf\CR-001.json --policy C:\trusted\policy.json
```
The context command prints selected complete UTF-8 files with hashes. It does not upload or tokenize, is deliberately conservative, and does not detect arbitrary sensitive contents. Review the entire output before any external transfer. Route labels enforce only declared classifications; all cloud transfers require organization approval. Avoid running commands selected by untrusted patches. Gate runner executes arbitrary **trusted configuration** executables; no security isolation. Use OS sandbox/VM and managed CI for actual enforcement, and never mount production credentials. Keep code/test logs and metadata in approved storage.

## Workflow
1. Classify change & data; pick risk. Establish clean baseline and isolate workspace.
2. Spec Kit specify/clarify (or scoped bug-fix workflow); approve requirements.
3. Inspect actual code via native search/symbol tools, Archify for visualization; record impacted consumers and material decisions in ADR. Approve approach/scope.
4. Plan/tasks/analyze; implement via Claude or Codex. Load only needed skills.
5. Run tests and impact-driven regression, static checks; independent read-only reviewer. Fix, rerun.
6. Developer approves patch and submits it. CI checks exact commit; human-controlled merge/release. Document rollback.
7. Propose knowledge edits; owner reviews. Do not auto-promote guessed rules.

## Safe-by-default profile
`profiles/policy.demo.json` intentionally blocks all missing standard/high checks rather than pretending they pass. For production add approved per-stack commands (verify actual versions, options, scanner rules), configure additional mandatory gates for small changes as policy demands, and enforce via protected CI. Exit-code semantics must enforce actual thresholds. Do not run a PR-modifiable runner/policy as the sole trusted check. Local results are unauthenticated evidence, not human signoff. Diffs outside declared scope or protected paths block the prototype; use manual review separately for intended protected changes. Git ignored files, local/remote side effects, ACLs, provenance, data classification assertions, dynamic language dependencies and agent behavior need additional controls.

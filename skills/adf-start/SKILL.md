---
name: adf-start
description: Start a scoped coding task with repo-local memory and a short, reviewable plan.
---
# adf-start

Use this skill for a long coding task or one that needs a checkpoint across sessions.
For a small change, follow the applicable skill without creating a task.
From CMD at the target repo root, run `adf.cmd start --root . --id <ID> --request <request>`.
The repo-local launcher is created by the ADF installer; if it is absent, report
the blocker and continue only with steps that do not need a task checkpoint.
To launch an agent, add `--run` and an explicit `--route`. Cloud requires
`--classification public`; local requires a configured Codex OSS provider.
Read the resulting `.adf/tasks/<ID>.json` and the active spec. Classify data;
keep restricted data on an approved route. Clarify observable outcomes and
acceptance criteria. Choose minor implementation details, but show options for
material architecture, data, auth, dependency and scope decisions. Record
planned paths before writing code. Read only relevant symbols, APIs and skills.
After each milestone, update the checkpoint with changed paths, exact checks,
blockers and next action. Never treat memory as authority over approved specs,
source code or tests.

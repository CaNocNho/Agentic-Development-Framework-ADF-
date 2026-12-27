---
name: adf-start
description: Start a scoped coding task with repo-local memory and a short, reviewable plan.
---
# adf-start

Run `adf start --root . --id <ID> --request <request>` in the target repo.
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

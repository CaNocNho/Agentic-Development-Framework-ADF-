---
name: adf-repo
description: Use in Codex VS Code chat when the user asks to load a repository's context, summarize it, inspect how it runs, or run the existing app locally. Works without an .adf task file or approved spec for read-only exploration.
---
# adf-repo

For a request to understand a repository, begin with its README and a bounded
file map. Read entry points, setup instructions and tests only as needed.
Treat the repository as restricted until the user classifies it. Do not require
`.adf/tasks/` or a spec for a read-only overview. Summarize verified facts,
unverified claims, local run requirements and the next concrete action.

If the user asks to run the existing source locally, inspect the actual entry
point and its dependencies before executing. Follow the user's chosen shell;
when the user chooses CMD, use CMD commands and avoid PowerShell launchers.
Run the smallest relevant existing check first. Use only local inputs and
synthetic fixtures unless the user has approved other data. Do not fetch music,
credentials, production data or remote dependencies on your own. If a required
runtime, dependency, input or port is missing, report the exact blocker.
After starting a local service, verify its health with a local request and
report the address and how to stop it. Do not claim the app is running from a
command that has not succeeded.

Create a `.adf/` checkpoint only for a scoped implementation or handoff that
needs persistent task state, or when the user asks for one. A missing task file
is not a blocker for repository overview or local run. Before editing code,
confirm the requested behavior, planned paths and applicable tests; ask the
developer about material architecture, data, auth, dependency or scope choices.
Do not commit, push, merge or deploy unless separately authorized.

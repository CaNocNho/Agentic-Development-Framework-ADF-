# Reviewed skill snapshots

These are source snapshots, copied without changing their `SKILL.md` behavior.
They are optional: `Install-Skills.ps1` installs only ADF skills unless named
with `-ExternalSkills`. Licenses are retained in `licenses/` and in each copied
skill directory. Review the source
again before updating a snapshot. Bundled hook files are inert unless a
separate runtime configuration registers them; this installer does not do so.
No plugins or MCP servers are installed.

| Installed name | Source commit | Role and limitation |
| --- | --- | --- |
| prompt-master | `b9f82f6173b93bc6a2663c131262aa49150ca045` | Explicit prompt writing only; large skill, load on demand |
| founder-* (11 skills) | `fd9385b0cfe1b96bebce3898fbd506d73eff5a9d` | Business and startup advice, not general skill selection |
| i-have-adhd | `658a9d0ff51e087300d864d8fa3569426337f997` | Optional response format; plugin hooks not installed |
| ponytail | `c01848810e995f356b91dfcf5d1d24fa8c5dda67` | Small complete code changes; task scope still governs |
| unslop | `86c7e48a902b3ebab404a79489efdf16ae068773` | UI polish; bundled scripts are present but not auto-run; CC BY 4.0 attribution retained |
| self-improvement | `e7a90d99bf728bd500468830aeab3940259c9399` | Captures errors and corrections; ADF still requires developer approval before knowledge promotion; hooks not registered |
| Context Engineering (24 skills) | `0129d834c3f03effb7567ab54560ab67c5aa4048` | Optional memory, compression, retrieval and evaluation techniques; install individually |

Source URLs, in table order:

- https://github.com/nidhinjs/prompt-master
- https://github.com/Jakeschincariol/founder-skill
- https://github.com/ayghri/i-have-adhd
- https://github.com/DietrichGebert/ponytail
- https://github.com/heydamir/unslop
- https://github.com/pskoett/pskoett-ai-skills/tree/main/skills/self-improvement
- https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering

The previous `napkin` and `mem-search` snapshots were replaced at the
developer's request. Self-improvement normally writes `.learnings/` files;
the repo-local ADF error record remains the canonical capture for this
framework. Do not let a third-party skill auto-promote observations into
AGENTS.md, policy or another persistent rule. The Context Engineering
collection is for agent-system design and debugging, not a cross-session
memory database by itself.

`awesome-design-md` is a collection of brand-derived `DESIGN.md` references,
not a skill. Its source is https://github.com/voltagent/awesome-design-md.
Select a visual direction deliberately for each product; do not copy a brand's
identity into a new product by default. Its reference collection is linked,
not bundled.

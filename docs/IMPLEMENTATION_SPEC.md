# Implementation specification — ADF 0.1 → 1.0
## Requirements
- R01: Agent-neutral workflow, Windows-first; install as repo-local skills for Claude/Codex without overwriting policy.
- R02: Classify task type and risk; unknown data is restricted. Minimal process for small changes, full reviews for high risk.
- R03: Spec Kit is primary intent source. One approved spec/plan; no duplicate competing workflow.
- R04: Provide architecture walkthrough with precise source anchors, dependency and sequence; material change must receive human-approved ADR.
- R05: Context uses allowlisted paths, optional native/LSP symbol retrieval, versioned domain knowledge, explicit missing info. Do not solve proprietary APIs by inference.
- R06: Repo-specific commands and quality gates configured by owner. Absent or skipped mandatory check blocks handoff. Preserve evidence tied to exact candidate.
- R07: Independent reviewer, fresh context, read-only and severity-based results; developer controls any gate override.
- R08: No agent commit, push, merge, release, security overrides, or production credentials. External protected CI/PR owns release authorization.
- R09: Developer-approved lesson promotion only; verified references and expiry/version.
- R10: Benchmark across feature, fix, regression, refactor, architecture, proprietary API, release/security, and session handoff. No continuous token telemetry required.
## Risk routing
Small: localized known-pattern change, no API/schema/auth/config/dependency or shared behavior; targeted tests and standard project minimum gates.
Standard: nontrivial feature/CR, existing integration change, multiple modules; design/scope approval, regression, independent review.
High: data migration, access control, business-critical rules, dependency/architecture/public contract or release controls, performance-sensitive changes; require dedicated test/security/architecture gates and explicit owner approval, compatibility/rollback proof. Missing classification or impact escalates.
## Acceptance
A01: tests show scope and protected-file violations block; report has no release authorization.
A02: local context rejects invalid route, missing/unknown classification, traversal, secret filename, and byte overflow. No automatic transfer. Test canary redaction and egress externally.
A03: selected agent discovers skill metadata and follows approved scope; verify separately in real Claude/Codex.
A04: sample PR with failed/missing gate cannot merge; rebase/change invalidates approvals; protected policy cannot be edited by agent. Validate on actual GitHub/GitLab tenant before production.
A05: API hallucination fixture returns blocker when definition is absent; known signature correctly used. Hidden evaluator checks outputs; no model judge as sole verifier.
A06: knowledge update cannot be accepted without external owner PR approval.
## Roadmap
P0 (included): portable source skills, docs, local utility and tests, scenario recipes.
P1: Repo migration pilot; version-pinned install manifest; baseline/branch strategy; configure real native tools; CI-required check + identities; two agents manual handoff.
P2: read-only knowledge/search service; add language adapters (JS/TS, Java, C/C++, Python, SQL); compile dependency graph with provenance and static tests; conformance and adversarial tests.
P3: selective orchestration only after pilot completes; authenticated gate approval records and centrally maintained policy with version hash. Internal-only secure runner.
## Implementation tasks
T01 adopt repo with clean baseline and classify data; T02 configure spec extension/presets; T03 add ADR and architecture mapping; T04 define retrieval contract proof; T05 implement language adapters and trusted check policy; T06 CI protection; T07 run comparative benchmark on clean identical snapshots and hidden tests; T08 fix failures; T09 security review and release governance; T10 document onboarding.
## Non-goals
No auto release; no autonomous model routing of restricted code; no universal code graph guarantee; no permanent agent memory as authoritative requirements; no invented token savings.

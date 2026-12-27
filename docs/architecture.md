# Architecture & pipeline
## Logical view
```mermaid
flowchart TB
    H[Developer / owner] --> S[Spec Kit: intent and change]
    S --> G1{Approve intent}
    G1 --> A[Architecture, impact and ADR]
    A --> G2{Approve design and scope}
    G2 --> T[Task plan + curated context]
    K[Versioned business rules, skills, API references] --> T
    T --> C[Claude Code or Codex: code and tests]
    C --> V[Independent reviewer + executable checks]
    V --> G3{Developer approves candidate}
    G3 --> P[Protected PR / CI]
    P --> G4{Human release approval}
    G4 --> R[Release by authorized personnel]
    V -->|Failure| C
    R --> L[Lessons proposed; owner review]
    L --> K
```
## Data path
```mermaid
flowchart LR
    Q[Request + classification] --> X{Approved environment?}
    X -->|Public / approved| CL[Approved cloud agent]
    X -->|Internal allowed| IL[Approved internal agent]
    X -->|Restricted| LO[Approved isolated local/internal environment]
    X -->|Unknown| STOP[Stop / classify]
    CL --> F[Scoped retrieval]
    IL --> F
    LO --> F
    F --> D[Relevant symbols, signed-off rules, exact API signatures]
    D --> W[Code + tests in isolated workspace]
```
Note: The sample CLI conservatively only permits restricted data on the local route. Organizations must explicitly approve any restricted internal deployment; local MCP does not make a cloud LLM local.

## Source of truth
- Approved spec defines observable behavior; architecture docs and ADRs define decisions.
- Actual source, versioned API contracts and executable tests provide evidence of current behavior. Conflicts need developer resolution.
- Archify/Mermaid are explanations, not actual dependency enforcement.
- Dependency rules and integration/contract tests catch selected drift; absence of findings is not proof of total correctness.
## Handoff
```mermaid
sequenceDiagram
    participant H as Developer
    participant C as Builder agent
    participant V as Independent reviewer
    participant CI as Protected CI
    H->>C: Approved spec, scope, plan
    C->>C: Implement and run targeted tests
    C->>V: Base SHA, diff, acceptance criteria, evidence
    V-->>H: Findings, repro and risk
    H->>C: Approve fixes or return to plan
    H->>CI: Submit candidate using human identity
    CI-->>H: Required checks on exact candidate
    H->>H: Approve merge/release using separate identity
```
## Developer understanding view (each CR)
Provide as links drilldown: system context -> components -> runtime sequence -> data transformations -> source paths/symbols -> tests/risks. Include before/after diagram only where changes matter. Unverified edges explicitly marked. Use Archify source JSON + validated HTML artifact from versioned model.

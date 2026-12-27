# CI integration (recipes, not active deployment pipelines)
Keep the actual trusted gate runner/policy in a protected, owner-managed repo or prebuilt approved image. Pin actions to full commit SHA and base images by digest. Never run untrusted PR code with production secrets. Grant read-only source access, no write tokens; isolate PR runners and cache namespaces. Review and approve changes to CI, agent instructions, scanner rules, build pipelines and approval configuration using CODEOWNERS/protected policies. Do not run untrusted PR code with pull_request_target secrets or privileged runner. CI reports must identify exact commit, config version, scanner database freshness and artifacts. Missing mandatory reports block merge.
## GitHub
Enable required status checks on protected branches and require human code-owner approval; enforce no bypass for agents, disallow direct main pushes, dismiss stale approvals. On pull_request build/test in an unprivileged runner, use pinned approved setup/checkout actions, and run the trusted gate commands. On merge, rebuild or verify signed artifacts and require human release approval in a protected environment. No automatic release workflow in this starter.
## GitLab
Use merge request pipeline, protected branches, pipelines must succeed, human approval rules and protected environments (availability varies by GitLab tier). Use a trusted centrally maintained include/template pinned by ref and unprivileged runner for MR. No agent production credentials. Separate protected branch/tag build from approved deployment. Confirm latest commit gates rather than stale pipeline.
## Internal
Trigger trusted runner on review request for exact SHA; retrieve protected policy by version; validate test, scan, artifact reports; record approval separately; restrict privileged identity to trained operators.
## Gate command adapter examples
- Lint / build / unit / integration / E2E: project-specific, timeout, real nonzero exit on failure.
- Architecture: dependency-cruiser validate rules JS/TS; ArchUnit Java; custom parser for AWC config and proprietary SOA. 
- SAST: approved local Semgrep rules with failure thresholds/SonarQube quality gate. 
- Secrets: Gitleaks CLI with redaction, consider both changed history and content. Never upload unredacted findings.
- Dependency / license: Trivy or approved alternatives, version-pinned vulnerability database and actual license allowlist; SBOM generated in trusted CI.
- Performance: versioned benchmark and agreed tolerances; run on controlled hardware. 
- Release: signed/verified artifact provenance; protected approval and tested rollback.
Do not treat installing a scanner as disabling risks. Test each tool on safe seeded failures; confirm it exits nonzero and cannot silently skip required files.

# Quy trình phát triển có agent và kiểm soát — Báo cáo nghiên cứu và đề xuất
Ngày khảo sát: 27/12/2026 | Dành cho Developer sử dụng Claude Code và Codex, trên Windows.
## 1. Tóm tắt
Chọn ADF (Agentic Development Framework): lớp quản trị mở, không phải coding agent mới. Duy trì Spec Kit và Archify; bổ sung kiến thức có bằng chứng, semantic retrieval khi cần, các kỹ thuật implementation/review, quality gates tất định và release do con người quản lý. Không chồng nhiều SDD framework trong một CR. Agent chỉ tạo code và test. Không xây monitoring token liên tục theo yêu cầu; quản lý context bằng quy tắc nhẹ. Không tuyên bố % tiết kiệm token nếu chưa đo.
Điểm ưu tiên: (1) giảm regression và API/business rule hallucination, (2) hiểu kiến trúc theo từng mức drill-down, (3) context tối thiểu, (4) bảo mật source và release, (5) tái sử dụng đa repo.
## 2. Phương pháp
Khảo sát tài liệu chính thức, README, license và hướng dẫn sử dụng của upstream, tài liệu bảo mật NIST/OWASP, báo cáo nghiên cứu. Đánh giá định tính theo: phù hợp với hai Agent, độ chồng chéo, độ nặng context, khả năng vận hành Windows, governance, khả năng kiểm chứng và license. Xếp hạng là tư vấn thiết kế, không phải benchmark hiệu năng/lời cam kết của maintainers. Không clone/run các upstream packages, không audit lỗ hổng hoặc license pháp lý toàn bộ, không xác minh các gói phiên bản cụ thể với máy Windows của bạn. Kiểm tra LICENSE của release pin trước khi cài.
## 3. So sánh công cụ
| Tool / source | Giá trị và giới hạn | Quyết định | License / chi phí cần kiểm tra |
|---|---|---|---|
| [Spec Kit](https://github.com/github/spec-kit) | SDD, clarify, analyze, converge, mở rộng workflow. Không phải hệ thống thực thi security/release. | Core, giữ | MIT (repo) |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | Delta specs added/modified/removed; thuận lợi thay đổi legacy. Có thể overlap Spec Kit. | Pilot riêng trên brownfield, không trộn với Spec Kit trong cùng change | MIT |
| [BMAD](https://github.com/bmad-code-org/BMAD-METHOD) | Vai trò, workflow adaptive, hỗ trợ discovery đến build; thêm orchestration overhead nếu dùng bên cạnh Spec Kit. | Tham khảo, chưa cài | MIT |
| [Superpowers](https://github.com/obra/superpowers) | Debugging có hệ thống, TDD, worktree, review và evidence. Full workflow cũng brainstorming/plan, trùng spec. | Pilot chọn kỹ thuật/skill theo CR; tránh bootstrap chồng chéo; xem telemetry và quyền plugin | MIT, dịch vụ tùy chọn |
| [Archify](https://github.com/RiantRedwood/Archify) | Tạo HTML interactive từng góc nhìn từ source hoặc kế hoạch; validate artifact không chứng minh source architecture đúng. | Core trực quan hóa | MIT |
| [Mermaid](https://github.com/mermaid-js/mermaid) | Versioned diagram as code, flow/sequence; tự ghi diagram phải kiểm tra source. | Core tài liệu | Xem LICENSE release |
| [Structurizr](https://github.com/structurizr/structurizr) | C4 models as code, nhiều views; hữu ích system-of-systems, thêm chi phí duy trì model. | Phase 2, nếu cần architecture chuẩn toàn team | Apache-2.0 repo; server/binary có điều khoản riêng |
| [AGENTS.md](https://github.com/agentsmd/agents.md) | Root/nested repo instructions, ngắn. Không phải security boundary. | Core; Claude import shared file và adapter | MIT repo |
| [Agent Skills](https://github.com/agentskills/agentskills) | Progressive disclosure, portable SKILL.md, scripts; review như code. | Core | Apache-2.0 code, CC-BY-4.0 docs |
| [Anthropic examples](https://github.com/anthropics/skills) | Học mẫu skill, MCP, web testing. | Tham khảo, audit riêng | License theo skill |
| [Serena](https://github.com/oraios/serena) | LSP/JetBrains semantic search/edit, symbol/references, integration MCP cả hai agent; coverage phụ thuộc backend/ngôn ngữ, không hiểu tất cả business rules. | Pilot repo legacy lớn; giới hạn tool quyền đọc ban đầu | GPL-3.0-or-later application; MIT SolidLSP |
| [Aider repo map](https://aider.chat/docs/repomap.html) / [repo](https://github.com/Aider-AI/aider) | Symbol/sig map theo budget; hữu ích tham khảo, nhưng Aider là coding assistant riêng. | Pattern tham khảo, không đổi agent | Kiểm tra bản pin |
| [Repomix](https://github.com/yamadashy/repomix) | Tạo scoped bundle, code compression Tree-sitter experimental. Không đóng gói toàn repo; kiểm tra phân loại và bí mật trước khi export. | Tùy chọn khi handoff | Kiểm tra bản pin |
| [LLMLingua](https://github.com/microsoft/LLMLingua) | Prompt compression có thể mất chi tiết, cần đánh giá. | Chưa dùng; không compress API contract, security hoặc acceptance | Kiểm tra bản pin |
| [dependency-cruiser](https://github.com/sverweij/dependency-cruiser) | Graph và rule check JS/TS, CommonJS/AMD. Dynamic relationship phải có adapter. | JS/TS gate theo repo | Kiểm tra bản pin |
| [ArchUnit](https://github.com/TNG/ArchUnit) | Architecture tests bytecode Java; không language-neutral. | Java gate | Apache-2.0 |
| [Semgrep](https://semgrep.dev/) | SAST local rules; coverage theo rules, CE vs platform; false positives. | Gate sau khi cấu hình | Kiểm tra engine/rules license riêng |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Secret scan history/content; upstream thông báo feature complete, theo dõi security maintenance/Betterleaks. | Secret gate, pin bản approved và redact | Kiểm tra CLI/action license |
| [Trivy](https://github.com/aquasecurity/trivy) | Vulnerability, config, license, SBOM; cần DB update, policy, coverage. | SCA/SBOM gate nếu stack hợp | Kiểm tra bản pin |
| [OpenSSF Scorecard](https://github.com/ossf/scorecard) | Chỉ số thực hành supply chain của repo; không bảo đảm an toàn. | Đánh giá dependency/tool | Kiểm tra bản pin |
| [SLSA](https://slsa.dev/spec/v1.2/build-track-basics) | Provenance và build integrity. | Mục tiêu triển khai CI | Tiêu chuẩn |
| [GitHub Actions / required checks](https://docs.github.com/en/pull-requests/reference/status-checks) | Chạy gate, bắt buộc qua protected branch. | Existing CI | Theo plan/org |
| [GitLab CI](https://docs.gitlab.com/ci/) | MR pipeline, merge checks, approval/protected environments theo tier. | Existing CI | Theo tier/org |
| [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) | Chuẩn thực hành secure SDLC. | Security reference | Tài liệu |
| [OWASP AI secure coding](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Coding_with_AI_Cheat_Sheet.html) | Threat model coding agents, credential and CI exposure, malicious instructions. | Security reference | Tài liệu |
| [OWASP MCP security](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html) | Tool poisoning, confused deputy, least privilege. | Security reference | Tài liệu |
| [Anthropic context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Focused context, compaction, long-horizon agent context. | Thiết kế | Tài liệu |
| [Codex AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) + [Skills](https://learn.chatgpt.com/docs/build-skills) | Shared repo rules, skill discovery on demand. | Native adapter | Theo sản phẩm |
| [Claude Code extensions](https://code.claude.com/docs/en/features-overview) | CLAUDE.md, skills, hooks, MCP, subagents khác vai trò/cost. | Native adapter | Theo sản phẩm |
| [OpenAI skill guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) | Tránh scaffolding quan liêu và instruction bloat. | Context reference | Tài liệu |
## 4. Đề xuất theo lớp
L0 trust/data classification: doanh nghiệp phải cấp danh sách project/model/network/environment được phép; never expose secrets. Source restricted chỉ dùng môi trường đã duyệt; sample chọn local mặc định. MCP local nhưng kết quả vẫn có thể gửi cloud model. Hard controls là ACL, sandbox, egress firewall, least privilege, protected CI. Không tin chỉ prompt/rules.
L1 intent: Spec Kit source of truth, một feature folder, spec/plan/tasks, clarify/analyze/converge tùy phiên bản. Với repo legacy, mô tả delta/invariants có thể vận dụng pattern OpenSpec mà không cài framework nữa.
L2 architecture: Archify + Mermaid; developer view system → component → sequence → business rule → code/symbol → tests. ADR material decisions, architecture rule check theo stack. C4/Structurizr chỉ khi có nhu cầu quản lý nhiều hệ.
L3 knowledge: AGENTS.md short, CLAUDE.md thin adapter; skills khi cần; business rule record có ID, version, evidence path and tests. Read-only MCP/RAG cho repo/nội dung lớn khi được duyệt; ontology chỉ khi cần relationship/domain reasoning và schema thực có; không phải prerequisite.
L4 agents: Claude hoặc Codex builder; agent khác/new clean context independent reviewer. Small tasks single agent + external gate, standard task single agent + reviewer, high risk architect/security/test reviewers theo nhu cầu. Không mặc định mọi CR dùng multi-agent; tốn context và quản lý.
L5 execution: worktree hoặc clone riêng, baseline, red/green/refactor cho business behavior, characterization tests cho refactoring, reproducible tests. No test weakening.
L6 gate: trusted config run exact SHA, scope diff, mandatory gates, review, test evidence. Missing check → blocked, not pass. CI trusted config protected; AI không sửa gate để vượt.
L7 release: human commit, push, MR, approval and deploy. Separate identity; artifact provenance + SBOM, compatibility migration, rollback + validation. No automated agent deployment.
L8 feedback: lesson learned proposal to owner; versioned rules accepted only after review.
## 5. Quy trình và phân cấp
Intake & classify → spec or bug triage → G1 developer approves intent → architecture impact and context plan → G2 approve scope and material ADR → implement + tests → independent review & CI evidence → G3 human accepts candidate → human commit/MR + protected CI → G4 human release approval → feedback.
SMALL: known pattern, isolated code, no contract/auth/dependency/schema changes; one compact plan, targeted tests + mandatory repo minimum. STANDARD: full spec, impact, reviewer+regression. HIGH: architecture/security/data migration/shared contracts; threat model + ADR + rollback, compatibility, extra review and full tests. Risk overrides never delegated to LLM.
## 6. Tối ưu token và bàn giao giữa các agent
Context order: 1. strict short repo contract; 2. active spec/AC and approved ADR; 3. relevant skills; 4. file map/semantic symbols and small excerpts; 5. exact tests/error diff and related API definitions. Native search first, LSP for large repos, local knowledge MCP only if needed. Keep context small by truncating irrelevant log output and separate fresh sessions per stage. Always preserve requirements/security invariants; no lossy compression there. Cache if provider allows and safe. Model routing only within approved data classification; low complexity with lower model if quality remains adequate, architect/high-risk with capable model. No automatic cross-provider forwarding restricted data.
Example initial 24 KB *UTF-8 bytes* budget on curated evidence bundle, adjustable; not tokens or limit applied to actual agent context. Don't pack entire large repo.
Handoff: ID, base SHA, approved requirements, ADRs, changed paths, completed tasks, test commands+exit evidence, open blockers and next action. Agent memory is convenience, not source of truth.
## 7. Cài đặt trên Windows (kiểm tra nguồn trước khi chạy và pin phiên bản đã được duyệt)
- Existing Spec Kit: verify CLI help/version and repo settings before update. Official current quickstart shows `uv tool install specify-cli`; use `specify init --help` for integration choices. Do not re-init an existing repo without checking upgrade guidance; changes in CLI format depend on installed version. [Guide](https://github.github.com/spec-kit/reference/agentic-sdd.html).
- Archify: verify exact upstream you use; candidate RiantRedwood/Archify (Node 18+). Current authoring guide shows `npx skills add tt-a1i/archify -g`; review/pin release, install project-scoped if desired, use doctor. [Guide](https://github.com/RiantRedwood/Archify/blob/main/docs/authoring-cookbook.md).
- Superpowers: Claude plugin marketplace `/plugin install superpowers@claude-plugins-official`; Codex /plugins or app marketplace (subject to availability). Pilot in disposable repo; audit bootstrap hooks and telemetry before company adoption. [README](https://github.com/obra/superpowers).
- Serena: current [installation](https://oraios.github.io/serena/02-usage/010_installation.html) shows `uv tool install -p 3.13 serena-agent`, `serena init`; [client guide](https://oraios.github.io/serena/02-usage/030_clients.html) has harness-specific setup. Confirm local language server support and privacy settings, pin package, read-only tool profile first.
- Dependency-cruiser: `npm install --save-dev dependency-cruiser`, `npx dependency-cruiser --init` in appropriate JS/TS repo. Review generated rules and pin dependencies. For Java ArchUnit add reviewed Maven/Gradle test dependency.
- For other tools: use approved enterprise artifact registry or upstream pinned releases, local CLI, scan and license review. Don't execute remote script from arbitrary skill. See CI recipes for commands/gates.
- ADF starter: unzip, `py -3 -m unittest discover -s tests -v`, `py -3 benchmarks/run_examples.py`, dry-run Install-Skills.ps1. Do not disable execution policies; use approved IT method.
## 8. Chất lượng và triển khai
Quality gate matrix:
- Build/type/lint: project-native, SonarQube as existing enterprise tool; mandatory configured threshold.
- Testing: unit/integration/E2E, impact regression, critical acceptance/security tests; report baseline existing failures distinctly. Do not misrepresent skipped tests.
- Architecture: JS/TS dependency-cruiser, Java ArchUnit; C/C++ compile/link static dependency rule, Python import rule, SQL dependency/contract checks; AWC dynamic manifest/registration requires custom adapters.
- SAST + secret + SCA/license: Semgrep or approved SAST, Gitleaks/alternative, Trivy or existing enterprise scanner; severity and exception owner/expiry; SBOM.
- Performance: measured with comparable controlled baseline; per-repo threshold.
- Review: independent reviewer supplies factual path/repro; human accept.
- Release: protected PR latest SHA, stale approvals reset, no direct pushes, no production credentials in agent. Test rollback/migration; separate deployment by human, exact artifact.
Sample starter CI templates deliberately inactive/unpinned until administrator config. Local helper is not enforcement, nor signed evidence; repository change can modify local scripts, ignored files may be invisible. Use independently managed runner/policy.
## 9. Bằng chứng từ nghiên cứu và cộng đồng
- [METR 2025 randomized study](https://arxiv.org/abs/2507.09089): 16 experienced OSS developers, 246 tasks; early-2025 AI tools increased completion time by 19% in that setting. Historical result, not current Claude/Codex performance. Takeaway: include mature codebases and user review time; not just greenfield demos.
- [OpenAI SWE-bench Verified reassessment](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/): test validity and contamination surfaced; use repo-specific hidden functional tests not public benchmark score alone.
- Superpowers [release notes](https://github.com/obra/superpowers/blob/main/RELEASE-NOTES.md) describe skill/worktree changes and agent-written PR quality problems; tool maintainer evidence, not controlled comparison. Favor evidence-based review and update pins.
- [LLMLingua issue 196](https://github.com/microsoft/LLMLingua/issues/196) illustrates sensitivity to compression parameters; community issue, not universal behavior.
- Serena published evaluation is useful to design experiments, but maintainer evaluation is not independent. Verify in your workloads before adoption.
## 10. Benchmark và triển khai
Package ships 22 automated unit/integration utility tests (all pass in Linux workspace) and 9 synthetic policy scenarios (all expected outcomes matched). These are not Claude/Codex runs. The 14-case comparative benchmark plan covers all key use cases incl. greenfield, bug, regression, architecture, security, enterprise API, resume, hotfix, Windows routing. Run A (existing tools), B (ADF), C (independent reviewer), D (semantic retrieval) on same fresh repo/task/model; use hidden tests, repeated sessions, record task success, regression, rework and human review time. No token telemetry requirement.
Delivery: starter source, portable skills (8), PowerShell copy utility, policy profile, change/ADR/handoff/evidence templates, Mermaid and interactive HTML architecture explorer, CI smoke templates, PLM/AWC profile and implementation spec. No real organization config or credentials. External tools not installed/run; Windows script and live interactive browser not tested here; verify prior to enterprise use.
## 11. Lộ trình
Week 1: baseline one synthetic and one approved repo; setup contracts/spec and Archify; define CI check owners; test risk boundaries.
Week 2: run comparative core tasks, local retrieval (native vs Serena), independent reviewer, test/security gate configs, validate data routing.
Week 3: protected CI pilot and adversarial tests, Windows validation; add company domain skills only based on verified cases; approve safe workflow.
Week 4+: expand to repo profiles and central knowledge, assess cost/maintenance then orchestrate selective roles. Use benchmark result, not stars, to decide tools.

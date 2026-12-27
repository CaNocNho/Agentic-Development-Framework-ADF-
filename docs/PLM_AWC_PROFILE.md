# Optional enterprise profile: PLM / Teamcenter / AWC
Use only for authorized internal repositories. These are review prompts, not invented Siemens API contracts.
- Record exact Teamcenter/AWC release and local customization version.
- Verify service method, namespace, parameter schema and failure/partial-error behavior against local SDK/OOTB examples. If missing, ask developer for authoritative reference.
- Map UI View/ViewModel, JS service, command/anchor/placement, data provider, SOA/ITK, object model, preferences/config and DB/report path when relevant.
- Trace change from user event -> action -> service -> response/error -> state update -> UI refresh. Include unaffected variants and permissions.
- Capture local domain patterns with path/symbol/line and version; use read-only knowledge MCP only after approval. Do not expose PLM business data, token, host URL or customer code to unapproved cloud.
- Test cases: column configuration retrieval/reset, missing field/object type, refresh on vehicle group, error and permission paths, valid variant and negative variant; exact expected behavior must come from spec. Mock control/evidence for SDK unavailable.
- Commonality report example invariant: sum weighted numerator and denominator before division, zero base behavior, variant ALL semantics. Confirm requirements in current repo instead of relying on prior conversation.
- Use JS/AMD-aware dependency-cruiser where compatible; dynamic AWC links require custom manifest parser and runtime/contract tests. Teamcenter SOA schemas/ITK headers and SQL lineage may require local adapters; language server alone cannot infer business relationships.

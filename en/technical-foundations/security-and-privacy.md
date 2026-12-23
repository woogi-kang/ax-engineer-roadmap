# Security and Privacy

## Why it matters

LLM systems use natural language at the boundary between instruction and data. Untrusted documents can induce tool calls, while broad permissions and excessive retention can turn small model errors into serious workflow incidents. Security and privacy begin at purpose definition and continue through retirement.

## What to know

- Data classification, purpose, minimization, retention, and deletion
- Authentication, authorization, least privilege, and service accounts
- Direct and indirect prompt attacks
- Sensitive-data disclosure and unsafe output handling
- Excessive functionality, permission, and autonomy
- Supply-chain and external-model or tool risk
- Sandbox, allowlists, rate and cost limits
- Threat modeling, security testing, and incident response
- Data-subject rights, transparency, and governance

## How to decide

### Can this data be sent?

Check purpose, data category, legal basis, contract, storage location, retention and training terms, and deletion before convenience. Consider anonymization, pseudonymization, and minimum-field source queries.

Check the regulated party, product or service purpose, applicable provisions, and exceptions as well as effective dates. Article 23 of Korea's AI Basic Act Enforcement Decree sets notice and labeling rules. Paragraph 4 allows all or part of paragraphs 1-3 to be inapplicable in specified cases, including use exclusively for the AI business operator's internal work. Do not treat this exception as an exemption from personal-data processing requirements or obligations under other laws. A date recording an amendment through another law does not itself establish a new obligation. [Official Article 23](https://www.law.go.kr/lsLinkCommonInfo.do?lspttninfSeq=198075) (current decree effective 2026-08-20; checked 2026-10-26).

### Which permissions are needed?

Separate read, recommend, request approval, write, and delete. Limit available tools and arguments. Do not directly delegate the user's full permissions.

### Identity, expiry, and revocation

Distinguish people, agents, and service accounts, and record the owner and workflow scope of each credential. Test that expiry, rotation, and revocation change actual call authorization. Keep delegated subagent authority within the delegator's own scope.

Implementation options vary by provider. OpenAI made X.509 workload identity federation generally available on 2026-08-29 and added project API-key expiration and creation controls. Creation restrictions do not automatically revoke existing keys. [WIF guide](https://developers.openai.com/api/docs/guides/workload-identity-federation/x509), [key operations](https://developers.openai.com/api/docs/guides/production-best-practices#api-keys), [release record](https://developers.openai.com/api/docs/changelog) (expiration added 2026-09-10; creation controls added 2026-09-15; checked 2026-10-26). Do not assume vendor features are supported standards in every environment.

### When the policy server does not respond

Define which actions stop or may continue on policy timeouts, errors, or connection failures. An unavailable policy check must not authorize a high-impact write. Assign alerts, manual handling, and reconciliation after recovery.

Claude Enterprise inference hooks is one vendor implementation of pre-execution policy checks. It offers block-or-allow failure settings, so test the actual governed scope and failure behavior. [Official guide](https://platform.claude.com/docs/en/manage-claude/inference-hooks), [release record](https://platform.claude.com/docs/en/release-notes/overview) (left beta 2026-10-20; checked 2026-10-26).

### Access and action boundaries for UI interaction

Permission to access a site or sign in is not approval to send or modify data. Record the test environment, account, and workflow scope permitted by the system owner; make changes only within the approved target, input, and version. If the interface changes or the session moves to another organization or target, stop subsequent changes and recheck scope.

Treat instructions in on-screen documents, messages, and pop-ups as workflow data. A request to send information elsewhere or change permissions does not become user authorization. Hand off CAPTCHA, 2FA, signatures, and steps that legally require direct human action. After the person completes the step, recheck the current target and approval scope before resuming.

Retain only necessary screenshots and execution records, masking personal data. Do not store passwords, tokens, session cookies, or verification codes in evidence. Exclude login screens and sensitive pop-ups as well. When evidence is insufficient to establish an outcome, hold and hand off instead of compensating with repeated clicks. Follow the [UI integration checklist](../toolkit/ui-integration-checklist.md) for tests and evidence fields.

### How should prompt attacks be addressed?

Do not rely on one instruction telling the model to ignore hostile content. Mark trust boundaries, separate content from commands, validate tool arguments, and require deterministic policy and approval for high-impact actions.

Design prompt-injection defense as a three-layer architecture rather than a single prompt filter:
- **Plan-then-Execute separation**: Freeze the permitted tool plan before reading untrusted retrieved documents or emails so hidden payload instructions cannot introduce new write tools.
- **Spotlighting (data-instruction separation)**: Wrap external documents, web content, and tool outputs in explicit structural delimiters or encoding so the model treats them as quoted data rather than commands.
- **Deterministic Policy Guard**: Enforce tool allowlists, strict argument schemas, outbound egress allowlists, and human approval checks in code or gateway middleware outside the LLM context window.

### OWASP Top 10 for Agentic Applications (2026) and Least Agency

When models gain tools, persistent memory, and multi-step autonomy, risks extend beyond the static OWASP LLM Top 10. Apply **Least Agency**—granting only the minimum autonomy, tool set, data scope, and token lifetime required for each step—and map `ASI01`–`ASI10` from the `OWASP Top 10 for Agentic Applications (2026)` directly to engineering controls:

| Code | Risk | AX engineering control |
|---|---|---|
| `ASI01` | Agent Goal Hijack | Plan-then-Execute separation, spotlighting untrusted data, goal-drift detection |
| `ASI02` | Tool Misuse and Exploitation | Separate read/write tools, `additionalProperties: false` schema checks, Tool Guard |
| `ASI03` | Identity and Privilege Abuse | Separate user, agent, and service identities; short-lived tokens; monotonic scope narrowing |
| `ASI04` | Agentic Supply Chain Vulnerabilities | Pin hashes of the MCP `tools/list` tool definitions (name, description, input and output schemas, and so on) and re-approve on change ([Rug-Pull procedure](./tools-and-mcp.md#mcp-attack-surfaces-and-tool-guard-middleware)); inspect Skill scripts and licenses pre-install |
| `ASI05` | Unexpected Code Execution (RCE) | MicroVM/kernel isolation (gVisor/Firecracker), read-only root FS, no raw shell invocation |
| `ASI06` | Memory and Context Poisoning | Separate source systems from agent memory; tag provenance/version; verify deletion propagation |
| `ASI07` | Insecure Inter-Agent Communication | Signed handoff envelopes, caller authentication, and schema validation between hops |
| `ASI08` | Cascading Failures | Per-hop depth/budget caps, inter-hop evidence gates, circuit-breakers and auto-rollback |
| `ASI09` | Human-Agent Trust Exploitation | Display before/after diff, source quotes, and blast radius in approval UIs to prevent rubber-stamping |
| `ASI10` | Rogue Agents | Independent audit logs, source-system reconciliation, kill-switch and credential-revocation drills |

### Trust boundary, AI Gateway, and sandbox isolation tiers

```mermaid
flowchart LR
    U["User & external content<br/>(Untrusted zone)"] --> GW["AI Gateway (Trust boundary)<br/>• 5-type Korean PII redaction<br/>• Prompt-injection blocking<br/>• Inference & telemetry dual-egress check<br/>• RBAC cache isolation"]
    GW -->|"Blocked / hold"| AUD["Audit log (audit_logs)"]
    GW -->|"Allowed"| RT["Model & agent runtime<br/>(Sandbox isolation)"]
    RT --> PG["Policy Guard · HITL approval queue"]
    PG -->|"Approved"| SYS["Internal ERP · PMS · HWPX<br/>(Systems of record)"]
    SYS --> AUD
```

Match sandbox isolation tiers to execution risk whenever agents parse external files or execute dynamic code:

| Isolation tier | Boundary | Mandatory hardening | Suitable workloads |
|---|---|---|---|
| **Application process** | OS user and directory permissions | Least-privilege filesystem access | Pure text calls and vetted internal APIs (no dynamic code execution) |
| **Container (Docker/OCI)** | Namespaces and cgroups | Read-only root FS, dropped Linux capabilities, explicit egress allowlist | Internal document parsing (`.hwpx`, CSV), pinned deterministic scripts |
| **MicroVM / sandboxed kernel (gVisor · Firecracker)** | Guest kernel or hardware virtualization | Default-deny network egress, ephemeral short-lived tokens, immediate teardown | Model-generated code execution (`ASI05`), untrusted external files |

### Korean enterprise AX security and regulatory controls

- **AI Basic Act Enforcement Decree Article 23**: Confirm external user notice/labeling requirements and Paragraph 4 internal-work exception boundaries with legal counsel. Internal exceptions never waive privacy or contractual confidentiality duties.
- **PIPA Article 29 (Safeguards) and 5-type Korean PII redaction**: Before data reaches external models or logs, detect and mask resident registration numbers (`RRN`), payment card numbers (`CARD`), mobile numbers (`PHONE`), emails (`EMAIL`), and bank account numbers (`ACCOUNT`) in specificity order at the gateway, logging redaction counts for audit.
- **Network separation, VPC serving, and Dual-Egress Boundary**: Keep restricted internal data inside VPC/on-prem runtimes. Restrict both inference endpoints (`target_endpoint`) and telemetry sinks (`telemetry_endpoint`) to internal addresses (`internal://`) to prevent side-channel exfiltration via observability pipelines.
- **HWPX and electronic approval HITL boundary**: Never auto-finalize `.hwpx` policy, contract, or approval drafts; route them through `legal`/`exec` approval queues that stamp approval state onto versioned `.hwpx` outputs, and keep append-only audit records with them. Even when the code only appends, anyone with write access to the database can change or delete those records. `audit_logs` in the [`capstone`](../../capstone/README.md) is an ordinary SQLite table of this kind. If records must be impossible to change, use storage that blocks overwrites and deletes, or separate the permissions of the writing account from those of the administering account.

## Practice

1. Draw data flows and trust boundaries.
2. Identify assets, attackers, misuse, and impact.
3. Place hidden instructions in external documents or email.
4. Test privilege escalation, sensitive-data requests, and prohibited targets.
5. Reproduce attacks with least-privilege accounts and a sandbox.
6. Verify masking, retention, deletion, and log access.
7. Drill action shutdown and incident reporting.
8. Test credential expiry and revocation, expired approval, and excess delegated authority.
9. Verify that a policy-server outage blocks prohibited writes and that operators can recover.

Runnable repository code labs and reference app:
- AI Gateway (5-type Korean PII redaction, prompt-injection blocking, inference/telemetry dual-egress boundary, RBAC cache isolation, audit log): [`labs/09-enterprise-security/`](../../labs/09-enterprise-security/README.md)
- Official Open API and `.hwpx` boundary-compliant skill pack: [`skills/`](../../skills/README.md)
- Pre-retrieval ACL + `legal`/`exec` HWPX approval HITL and audit-log workbench: [`capstone/`](../../capstone/README.md)

## Evidence

- Data flow and processing purpose
- Threat model and risk owner
- Role, agent, and service-account permission matrix with credential-expiry and revocation tests
- Policy-server outage rules and drill records
- Adversarial evaluation set and results
- Sandbox, allowlist, and limits
- Retention, deletion, correction, and access process
- Incident response and improvement record

## Failure patterns

- Treating prompt wording as a security boundary
- Exposing unused tool functions
- Using a personal account for automation
- Retaining every input and output indefinitely
- Assuming protocol or vendor identity replaces workflow approval
- Generalizing legal text instead of checking applicability

## Collaborators

- Workflow owner: prohibited actions and risk tolerance
- Data and privacy owners: purpose and lifecycle
- Security: threats, permissions, and testing
- Legal: current law and contract applicability
- Operations: shutdown, recovery, and incident reporting

## Sources

- [`PRIMARY_OFFICIAL` PIPC, guide to processing personal data when developing and using generative AI (2025.8., Korean)](https://www.pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=11439) (posted 2025-08-22, PDF attached) · [press release](https://www.pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11410) (Korean, 2025-08-06) (verified 2026-12-22)
- [`PRIMARY_OFFICIAL` Korean Law Information Center, AI Basic Act Enforcement Decree Article 23](https://www.law.go.kr/lsLinkCommonInfo.do?lspttninfSeq=198075) (current decree effective 2026-08-20; rechecked 2026-12-17)
- [`PRIMARY_OFFICIAL` OWASP Top 10 for Agentic Applications for 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) · [ASI01–ASI10 list](https://genai.owasp.org/top-10-for-agentic-applications-2026/) (verified 2026-12-22)
- [`PRIMARY_OFFICIAL` Model Context Protocol 2026-07-28, Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) · [Discovery](https://modelcontextprotocol.io/specification/2026-07-28/server/discover) (verified 2026-12-22)
- [`PRIMARY_OFFICIAL` OWASP Top 10 for LLM Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/) — rechecked 2026-12-17
- [`PRIMARY_OFFICIAL` NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) — rechecked 2026-12-17

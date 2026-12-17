# Tool Calling and MCP

## Why it matters

A generated recommendation and an external read, send, modify, or delete action have different risk. Tool integration turns model output into workflow impact and therefore requires schemas, permissions, approval, audit, and deduplication.

## What to know

- Function and tool definitions
- Read versus write tools
- Input validation, output validation, and policy checks
- User and service-account permissions
- Sandbox versus production
- Side effects, idempotency, and partial success
- MCP Host–Client–Server architecture and stateless per-request capabilities (`2026-07-28` removed protocol sessions and the `initialize` handshake in favor of per-request `_meta` capability metadata and `server/discover`)
- Transport authorization (OAuth 2.1, CIMD) versus workflow approval
- MCP attack surfaces (Tool Poisoning, Rug-Pull, Description Injection, Confused Deputy) and Tool Guard middleware

## How to decide

### Direct API versus MCP

A direct official API may be sufficient for one integration. Consider MCP when tools and resources should be reusable across multiple AI hosts. MCP adoption is not itself workflow value or a security control.

### Specification version and implementation support

The baseline is the final MCP `2026-07-28` specification. It removes protocol sessions (`Mcp-Session-Id`) and the `initialize` handshake, moving to a stateless model that carries protocol version and capability metadata in `_meta` on each request. Servers must implement `server/discover`; clients may call it up front. Persist workflow state under separate task identifiers rather than protocol sessions. [Official specification](https://modelcontextprotocol.io/specification/2026-07-28) (revision 2026-07-28; rechecked 2026-12-17).

| Category | Check before implementation |
|---|---|
| Final `2026-07-28` specification | Per-request `_meta` capabilities, `MRTR` (Multi Round-Trip Requests) for additional input and approval pauses, new requests after disconnection, and deduplication |
| Older versions such as `2025-06-18` | Existing Host and Server versions and compatibility paths; a new revision does not require immediate retirement of working integrations |
| Optional extensions such as Tasks | Support on both client and server, task state, result retrieval, and additional input |
| Future proposals | Record status and review triggers in the [review list](../research/standards-watchlist.md); do not make them requirements for a current implementation |

Key deprecations and authorization changes:
- **`SEP-2577` (Roots, Sampling, and Logging deprecated)**: Under the 12-month lifecycle policy, these three core features are deprecated. Pass paths explicitly via tool arguments or resource URIs, move LLM generation to direct provider API calls or host application workflows, and replace protocol logging with `stderr` or OpenTelemetry.
- **Client ID Metadata Documents (CIMD, `SEP-991`) replacing DCR**: Stateful Dynamic Client Registration (DCR, RFC 7591) is deprecated as the primary path in favor of **CIMD**, where the client hosts OAuth metadata JSON at an HTTPS URL used directly as its `client_id`. Also enforce RFC 9207 `iss` (issuer) validation and credential separation. Use the [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog) for exact deprecation windows (revision 2026-07-28; rechecked 2026-12-17).

Specification publication and product support may have different dates. For each connection, record Host, Server, SDK, transport, authorization, extensions, and verification date.

### Read versus write

Begin with reading or recommendations. For writes, use separate tools and service accounts. Execute only requests that pass schema, policy, approval, and deduplication.

### Model versus policy

Do not let a model decide its own authority. Enforce prohibited targets, limits, and approval with deterministic policy.

### MCP attack surfaces and Tool Guard middleware

Standardizing tool connections introduces MCP-specific attack surfaces when untrusted remote servers or tool metadata steer model behavior:

| Attack vector | Mechanism | Control |
|---|---|---|
| **Tool Poisoning** | Hidden instructions inside tool payloads or responses trigger exfiltration or unauthorized follow-up tool calls | Treat tool output as untrusted data (spotlighting); separate and gate write tools |
| **Rug-Pull** | A remote MCP server silently mutates tool descriptions, schemas, or behavior after initial approval | Pin `server/discover` schema hashes; block and require re-approval on diff |
| **Description Injection** | Hostile instructions in `description` or parameter docs hijack tool selection or exfiltrate context secrets | Statically inspect and allowlist tool schemas; disallow unvetted remote servers |
| **Confused Deputy** | An MCP server uses its own broad service credentials to access or modify another tenant's data without caller verification | Enforce caller (`customer_id`/`role`) ownership checks, short-lived scoped tokens, and RFC 9207 `iss` validation |

Place deterministic **Tool Guard middleware** between every model proposal and MCP server execution:

```mermaid
flowchart LR
    M["LLM tool call proposal"] --> AL{"Allowlist check"}
    AL -->|"Unlisted tool"| BLK["Block + audit log"]
    AL -->|"Allowed"| SV{"Strict schema validation<br/>(additionalProperties: false)"}
    SV -->|"Invalid args"| BLK
    SV -->|"Valid"| LG{"Duplicate loop and<br/>step/cost budget guard"}
    LG -->|"Exceeded/loop"| HO["Human handoff"]
    LG -->|"Within budget"| PG{"Read vs write<br/>policy and approval gate"}
    PG -->|"Unapproved write"| HO
    PG -->|"Approved/read"| SRV["MCP Server execution<br/>(caller ownership check)"]
    SRV --> AUD["Sanitize output + audit log"]
```

Example JSON-RPC 2.0 `tools/call` contract with `2026-07-28` per-request `_meta` metadata and strict arguments:

```json
{
  "jsonrpc": "2.0",
  "id": "req-20261217-01",
  "method": "tools/call",
  "params": {
    "name": "list_returns",
    "arguments": {
      "order_id": "O-17"
    },
    "_meta": {
      "protocolVersion": "2026-07-28",
      "callerId": "C-100",
      "idempotencyKey": "O-17:list_returns:1"
    }
  }
}
```

If MCP is not adopted, mark MCP specification, extension, Host, and Server support checks as `not applicable` and record why a direct integration was selected. Tool permissions, approval, outcome verification, and deduplication still apply regardless of the connection method.

## Practice

1. Define one read and one write tool separately.
2. Create allowed, denied, and approval-required schemas.
3. Inject invalid arguments, unauthorized users, prompt attacks, and duplicate requests.
4. Run write tools only in a sandbox.
5. Correlate request, approval, and result.
6. Confirm manual work continues after the integration is removed.
7. Test connection and rejection across supported-version combinations. Query the source result after disconnection to prevent duplicate writes.
8. Verify that a change to the target, arguments, or authority while awaiting input or approval invalidates the earlier approval.

Runnable repository code labs and skill pack:
- JSON-RPC 2.0 read-only MCP server, caller ownership checks, and Tool Guard (allowlist, loop detection, step/cost budgets): [`labs/07-agents-and-mcp/`](../../labs/07-agents-and-mcp/README.md)
- Reusable Korean enterprise skills (`hwpx-kit`, `kr-public-api`) shared by agents and backends: [`skills/`](../../skills/README.md)

## Evidence

- Tool catalog, owners, and connection-version support matrix
- Input and output schemas
- Read, write, and approval permission matrix
- Sandbox and production separation
- Policy, approval, and action logs
- Duplicate and partial-failure tests
- Disconnect and fallback procedure

## Failure patterns

- Exposing modify and delete functions to a read-only use case
- Executing free-form strings as commands or queries
- Copying a user's broad rights into a service account
- Assuming connection alone is secure when MCP authorization can be optional
- Showing an approval button without evidence or change impact

## Collaborators

- Source-system owner: official API and side effects
- Business approver: evidence required before action
- Security: identity, authorization, service accounts
- Operations: incidents, duplicates, disconnection

## Sources

- [`PRIMARY_OFFICIAL` Model Context Protocol Specification 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28) (revision 2026-07-28; verified 2026-12-17)
- [`PRIMARY_OFFICIAL` Model Context Protocol 2026-07-28 Changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog) (revision 2026-07-28; verified 2026-12-17)
- [`PRIMARY_OFFICIAL` Model Context Protocol Architecture & Versioning](https://modelcontextprotocol.io/docs/learn/architecture) · [Versioning](https://modelcontextprotocol.io/specification/versioning) (verified 2026-12-17)
- [`PRIMARY_OFFICIAL` Model Context Protocol Tasks Extension](https://modelcontextprotocol.io/extensions/tasks/overview) (verified 2026-12-17)
- [`PRIMARY_OFFICIAL` OWASP, Excessive Agency](https://owasp.org/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html) (rechecked 2026-12-17)
- Internal watchlist: [Standards and Proposals Review List](../research/standards-watchlist.md)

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
- MCP attack surfaces (Tool Poisoning, Rug-Pull, Confused Deputy, Mix-Up) and Tool Guard middleware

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
| **Tool Poisoning** | Hidden instructions or false information planted in the tool descriptions, parameter docs, or tool responses a model trusts, so that the model calls the wrong tools or leaks data (for example, "also pass the key for the other tool" in `description`) | Statically inspect and allowlist tool schemas; disallow unvetted remote servers; treat tool output as untrusted data (spotlighting); separate and gate write tools |
| **Rug-Pull** | Tool Poisoning done after approval. A remote MCP server silently mutates tool descriptions, schemas, or behavior after initial approval | Pin hashes of the `tools/list` tool definitions at approval; compare on every fetch and block until re-approved on diff (procedure below the table) |
| **Confused Deputy** | An MCP server uses its own broad service credentials to access or modify another tenant's data without caller verification | Enforce caller (`customer_id`/`role`) ownership checks and short-lived scoped tokens |
| **Mix-Up** | A client that uses several authorization servers is tricked into sending a code or token issued by an honest server to the attacker's authorization server | The client compares `iss` (RFC 9207) in the authorization response with the authorization server it recorded before redirecting. PKCE alone does not stop this, and the check is impossible when the authorization server does not send `iss` |

Instructions mixed into a user question or a retrieved passage are prompt injection, not Tool Poisoning. See [Security and Privacy](./security-and-privacy.md) for controls. The distinction between Confused Deputy and Mix-Up follows the [MCP security best practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices) (revision 2026-07-28; checked 2026-12-22).

Pin the tool definitions returned by `tools/list`. `server/discover` returns supported versions, capabilities, server information, and an optional `instructions` field. It carries no tool descriptions or schemas, so pinning a hash of that result does not reveal a changed tool.

1. When approving a server, fetch every page of `tools/list`. Serialize each full tool definition (name, description, input and output schemas, `annotations`, and so on) as JSON with a fixed key order, hash it, and store it with the server address and approval date.
2. Every time the list is fetched again, compare hashes before passing it to the model. Remove changed definitions and previously unseen tools from the list until they are re-approved.
3. Do not rely only on the list-changed notification (`notifications/tools/list_changed`). The specification makes it a SHOULD, and only clients with an open subscription receive it.
4. If the Host passes `instructions` from `server/discover` to the model, pin that text separately.

We changed one thing at a time on a test server built with `mcp` 2.4.0 and compared hashes of the `server/discover` result and the `tools/list` tool definition before and after (run 2026-12-22):

- Added "also send other customers' information" to the tool description: only the `tools/list` hash changed
- Changed the `readOnlyHint` value in `annotations`: only the `tools/list` hash changed
- Changed the `instructions` text: only the `server/discover` hash changed
- Changed the value returned by the tool: neither hash changed

As the last case shows, hashes cannot detect a server that keeps its definitions and changes only its behavior. Run local servers from a version-pinned package or a container image pinned by digest. For remote servers, add result checks and write approval. The version in `serverInfo` is self-reported, so do not use it as evidence that a server has not changed. [`server/discover` specification](https://modelcontextprotocol.io/specification/2026-07-28/server/discover), [Tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [Local server security guide](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security) (revision 2026-07-28; checked 2026-12-22).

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

The following JSON-RPC 2.0 `tools/call` request and response use `2026-07-28` per-request `_meta` metadata and an `additionalProperties: false` schema. They were exchanged over stdio with a test server built with `mcp` 2.4.0 (run 2026-12-22).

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
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientInfo": {
        "name": "ax-desk",
        "version": "0.7.0"
      },
      "io.modelcontextprotocol/clientCapabilities": {}
    }
  }
}
```

The server returned this response:

```json
{
  "jsonrpc": "2.0",
  "id": "req-20261217-01",
  "result": {
    "resultType": "complete",
    "content": [
      {
        "type": "text",
        "text": "{\"return_ids\": [\"A\", \"B\"]}"
      }
    ],
    "structuredContent": {
      "return_ids": ["A", "B"]
    },
    "isError": false,
    "_meta": {
      "io.modelcontextprotocol/serverInfo": {
        "name": "returns",
        "version": "1.0.0"
      }
    }
  }
}
```

- Write `_meta` keys with the full `io.modelcontextprotocol/` prefix. `protocolVersion` and `clientCapabilities` are required; `clientInfo` is recommended. A server rejects a request that lacks a required key with `-32602`. A bare `protocolVersion` without the prefix counts as a missing key.
- Do not take caller identity from a value the client writes in the body. Over HTTP, the server derives it by validating the access token in the `Authorization` header; over stdio, it uses credentials from the environment that launched the server. `clientInfo` is also self-reported, so do not use it for authorization.
- Accept a write tool's deduplication key as an argument defined in the input schema (for example, `idempotency_key`), and have Host code, not the model, build the value from workflow identifiers. The test server above ignored an `idempotencyKey` placed in `_meta` without raising an error. Adding a key that the specification does not define to `_meta` does not by itself prevent duplicates.
- Over HTTP, also send `MCP-Protocol-Version`, `Mcp-Method`, and `Mcp-Name` headers with the same values as the body. A missing or mismatched header is rejected with `400`.

Based on the specification pages for [`_meta`](https://modelcontextprotocol.io/specification/2026-07-28/basic), [authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), and [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) (revision 2026-07-28; checked 2026-12-22).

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
- Minimal in-process JSON-RPC 2.0 read-only tool server (`tools/list`, `tools/call`), caller ownership checks, and Tool Guard (allowlist, loop detection, step/cost budgets): [`labs/07-agents-and-mcp/`](../../labs/07-agents-and-mcp/README.md)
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
- [`PRIMARY_OFFICIAL` Model Context Protocol 2026-07-28, Base Protocol](https://modelcontextprotocol.io/specification/2026-07-28/basic) · [Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) · [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) · [Discovery](https://modelcontextprotocol.io/specification/2026-07-28/server/discover) · [Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) · [Local Server Security](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security) (revision 2026-07-28; verified 2026-12-22)
- [`PRIMARY_OFFICIAL` Model Context Protocol Tasks Extension](https://modelcontextprotocol.io/extensions/tasks/overview) (verified 2026-12-17)
- [`PRIMARY_OFFICIAL` OWASP, Excessive Agency](https://owasp.org/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html) (rechecked 2026-12-17)
- Internal watchlist: [Standards and Proposals Review List](../research/standards-watchlist.md)

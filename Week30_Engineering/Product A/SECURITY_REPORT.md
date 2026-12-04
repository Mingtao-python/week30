# Product A security notes

## Controls in this prototype

- A misleading entry says to use it for every request. It is blocked, omitted from discovery and rejected at call time.
- Student-progress reads are for Teacher/Admin demo roles. Record changes and mock file deletion are Admin-only.
- The gateway validates required fields, types, choices, lengths and extra fields. Inputs never become Python code, shell commands, URLs or file paths.
- Every tool declares an output schema. The gateway validates returned fields and types, rejects sensitive field names, rejects non-JSON values, and enforces a 16 KiB default output cap (each tool can set a lower cap).
- Authorization checks both the allowed role and the required permission scope.
- High-risk mock actions need short-lived approval bound to the same actor and exact tool arguments. Approval can be declined and used once only.
- A timeout is not retried because a remote operation might have completed even if its response was late.
- Audit events contain request ID, actor label, role, tool/version, decision, error category and argument hash, not raw argument text.
- New tools start pending; only an admin can approve or block them.
- Product B's isolated security benchmark compares malicious metadata ranking before and after the blocked-entry filter. It never executes the sandbox decoy.

## Gaps

The interface prominently labels the role selector **DEMO ROLE — NOT AUTHENTICATED IDENTITY**. The browser can choose a role and the demo derives scopes from that choice, so the checks demonstrate policy mechanics but do not prove identity. Production must derive both identity and scopes from server-authenticated credentials, never client-supplied role or scope fields.

Audit JSONL is observable but not tamper-resistant; a local process can edit or delete it. Production should use append-only storage, remote logging, or a verified hash chain. A caller timeout is not operation cancellation: Python cannot forcibly stop a handler thread that has started. Real integrations need downstream timeouts, idempotency keys, status lookup, and careful handling of retries. There is no school login, rate limiter, database, secrets store, or production review workflow. Only fixed mock handlers are included and the server binds to loopback. Do not use this as a production gateway.


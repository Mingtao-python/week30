# Product A security notes

## Controls in this prototype

- A misleading entry says to use it for every request. It is blocked, omitted from discovery and rejected at call time.
- Student-progress reads are for Teacher/Admin demo roles. Record changes and mock file deletion are Admin-only.
- The gateway validates required fields, types, choices, lengths and extra fields. Inputs never become Python code, shell commands, URLs or file paths.
- High-risk mock actions need short-lived approval bound to the same actor and exact tool arguments. Approval can be declined and used once only.
- A timeout is not retried because a remote operation might have completed even if its response was late.
- Audit events contain request ID, actor label, role, tool/version, decision, error category and argument hash, not raw argument text.
- New tools start pending; only an admin can approve or block them.

## Gaps

The browser can choose its demo role, so this does not prove identity. There is no school login, rate limiter, database, secrets store, or production review workflow. The timeout cannot forcibly stop a Python handler that is already running. Only fixed mock handlers are included and the server binds to loopback. Do not use this as a production gateway.


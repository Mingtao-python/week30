# Product A — AI Tool Hub

I built a small local web app so a school team can see how an AI tool hub works. It has 13 approved demo tools, risk and permission labels, ranked search, JSON argument checks, role rules, confirmation for high-impact actions, and an audit view. A misleading tool is registered as blocked so the security check can be demonstrated.

## Run it

From the Week30_Engineering folder:

    python "Product A/app.py"

Open [http://127.0.0.1:8030](http://127.0.0.1:8030). Stop it with Ctrl+C. It uses Python's standard library and fixed mock data.

## Try it

1. Search for a school policy or course timetable.
2. As Student, search for student progress. That restricted tool should not appear.
3. As Teacher, try to create a mock calendar event, review the arguments, then confirm once.
4. Try an invalid JSON argument or unknown tool name.
5. Refresh the audit list to see the decisions.

To run the 20-case full-catalog retrieval benchmark, run `python "Product A/benchmark.py"` from Week30_Engineering. It writes benchmark.json beside this README. It measures deterministic retrieval, not LLM selection.

## Limits

This is a local classroom demo. **DEMO ROLE — NOT AUTHENTICATED IDENTITY.** The browser can choose a role, and the API accepts that demo role; it derives demo scopes from the choice. This only demonstrates role-plus-scope checks and does not establish identity. Production must replace client-supplied role with server-authenticated identity and server-derived scopes. Actions do not connect to school systems. Do not expose the server to a network or enter real student data.

Tool outputs must match the declared output schema, contain no sensitive fields, and fit the per-tool size limit. Audit JSONL is observable but not tamper-resistant; production should use append-only or remote logging (or a verified hash chain). A caller timeout does not cancel a running handler. Production integrations need downstream timeouts, idempotency keys and status lookup; do not blindly retry side effects.

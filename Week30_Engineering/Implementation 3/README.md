# Implementation 3 — Invocation Gateway

tool_hub/gateway.py checks approved state, actor role, permission scope and input arguments again at call time. Each ToolSpec also declares an output schema; results are checked for structure, sensitive field names, JSON validity and size before they are returned. The gateway calls only registered local functions. Each decision gets a request ID and an argument hash.

A caller timeout is not operation cancellation. Python cannot stop a handler thread that has started, and a real remote service may have completed its action before the response was lost. Production integrations need downstream timeouts, idempotency keys and status lookup; do not blindly retry side effects.


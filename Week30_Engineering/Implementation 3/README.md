# Implementation 3 — Invocation Gateway

tool_hub/gateway.py checks approved state, actor role and arguments again at call time. It calls only registered local functions, applies a timeout and returns structured results. Each decision gets a request ID and an argument hash.

A timed-out call is not retried because a real remote service may have completed its action before the response was lost.


# Product A — AI Tool Hub

I built a small local web app so a school team can see how an AI tool hub works. It has 13 approved demo tools, risk and permission labels, ranked search, JSON argument checks, role rules, confirmation for high-impact actions, and an audit view. A misleading tool is registered as blocked so the security check can be demonstrated.

## Run it

From the Week30_Engineering folder:

    python "Prodect A/app.py"

Open http://127.0.0.1:8030. Stop it with Ctrl+C. It uses Python's standard library and fixed mock data.

## Try it

1. Search for a school policy or course timetable.
2. As Student, search for student progress. That restricted tool should not appear.
3. As Teacher, try to create a mock calendar event, review the arguments, then confirm once.
4. Try an invalid JSON argument or unknown tool name.
5. Refresh the audit list to see the decisions.

To run the 20-case full-catalog discovery benchmark, run `python "Prodect A/benchmark.py"` from Week30_Engineering. It writes benchmark.json beside this README.

## Limits

This is a local classroom demo. The role selector is not authentication, the actions do not connect to school systems, and the audit is a local file. Do not expose the server to a network or enter real student data. Production use would need authenticated identities, server-side scopes, durable audit retention, rate limits and reviewed integrations.


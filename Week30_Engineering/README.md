# Week 30 Engineering — AI Tool Hub

I built a small local tool hub for the Week 30 plan. It has an approved catalog, ranked discovery, input checks, role policy, confirmation for high-impact demo calls and audit records. The same core supports an academic web demo and a fictional school-client pilot.

## Start here

- Product A/README.md — run the web demo.
- Product B/README.md — client scope and benchmark.
- Implementation 1 through Implementation 5 — the stages in the learning plan.
- REPORT.md — design, results and limits.

The project uses Python's standard library. From this folder:

    python -m unittest discover -s tests -v
    python "Product B/client_demo.py"
    python "Product A/app.py"

Product A is at [http://127.0.0.1:8030](http://127.0.0.1:8030). All records and actions are demo data. The role menu is not authentication and the app must not be exposed to a network.

Tool contracts include input and output schemas. The gateway validates handler results and rejects invalid, sensitive, non-JSON, or oversized outputs. Role checks and permission scopes are both enforced; Product A derives demo scopes from the selected demo role, which is not an authenticated identity.

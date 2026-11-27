# Product B — School Support Tool Gateway

I used a fictional school support team as the client. It wants approved tools for finding school documents and policies, checking a course timetable or progress record, and handling a calendar event or message. It needs to know what the assistant can see, what it can call, and which actions need a person to approve them.

Product B reuses Product A's core, rather than making a second permission system. client_demo.py filters the catalog to the eight tools in the pilot and runs 20 school-specific queries. It writes benchmark.json. The project also includes a failure taxonomy and a direct-catalog comparison.

Run from Week30_Engineering:

    python "Product B/client_demo.py"

The score is a deterministic keyword baseline, not a live LLM comparison. No school service or public MCP server is contacted.


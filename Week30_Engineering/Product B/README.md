# Product B — School Support Tool Gateway

Product B models a fictional school support team using approved tools for school documents and policies, course timetables, progress records, calendar events, and messages. It reuses Product A's registry, discovery, authorization and gateway.

## Run

From the Week30_Engineering folder:

    python "Product B/client_demo.py"
    python "Product B/security_benchmark.py"

`client_demo.py` writes the 20-query development results to `benchmark.json` and the separate held-out-style results to `held_out_benchmark.json`. `security_benchmark.py` writes a ranking-only malicious-metadata comparison to `security_benchmark.json`; it never executes the sandbox decoy.

## How to read the results

The benchmark is deterministic keyword retrieval, not an LLM selection experiment. Its full-catalog and top-three conditions use the same ranker, so it does not compare direct-all-tools prompting with filtered discovery. The separately authored held-out-style set was kept separate from tuning and scored 80% Top-1 / 95% Recall@3. It is not blinded or independently collected; ask school staff for genuinely unseen queries before drawing conclusions about generalization. See `comparison.md`, `failure_analysis.md`, and `security_analysis.md` for interpretation and misses.

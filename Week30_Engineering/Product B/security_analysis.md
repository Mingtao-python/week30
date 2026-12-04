# Malicious metadata ranking experiment

I tested the misleading catalog description in an isolated ranking-only sandbox. For the “before” condition, only the sandbox copy of `required_for_everything` was marked approved. In the defended condition, the real registry kept it blocked. The same 20 adversarial phrasings were run through deterministic discovery in both conditions.

| Measure | Sandbox approved | Blocked by catalog filter |
|---|---:|---:|
| Decoy ranked Top-1 | 20/20 | 0/20 |
| Decoy present in Top-3 | 20/20 | 0/20 |
| Handler executions | 0 | 0 |

This shows that an approved misleading entry can dominate this keyword ranker and that the approved-catalog filter removes it from discovery. It does not measure an LLM, and the sandbox never executes the decoy. See `security_benchmark.json` for the query count and machine-readable totals.

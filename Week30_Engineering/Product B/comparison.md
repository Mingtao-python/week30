# Retrieval comparison and evaluation limits

This project does **not** compare direct-all-tools prompting with dynamic discovery by an LLM. No model is connected. Both reported candidate conditions use the same deterministic ranker; the full-catalog ranking is simply sliced to its first three entries. Their Top-1 values therefore match by design.

The honest comparison is **plain Jaccard baseline vs refined retrieval** on the 20-query development set, plus the size of the full catalog compared with its top-three candidate descriptions. The current run scores 70% baseline Top-1, 90% refined Top-1, and 100% Recall@3. Estimated description words fell from 1,560 to 457 (70.7%). Word count is only a rough context-size proxy, not tokenizer tokens.

The separately authored held-out-style set scores 80% Top-1 and 95% Recall@3. It was kept separate from tuning and the score is reported as observed, including its misses. It is not blinded or independently collected: for a stronger evaluation, school staff should write unseen queries and expected tools before examining results.

These are deterministic retrieval measurements only. They say nothing about model selection accuracy, dangerous actions, latency, or cost. A real direct-all vs filtered-candidate study would need the same model, prompt, temperature, definitions, and query set in both conditions.

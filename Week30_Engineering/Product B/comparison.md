# Direct catalog and dynamic discovery

The client benchmark uses 20 school requests with expected tools and the eight-tool pilot catalog. The raw baseline uses plain Jaccard overlap. The improved ranker adds stop-word filtering, a short query synonym list and a small penalty for high-risk write tools when the wording asks to look something up. Dynamic discovery returns only the top three. The report compares before and after top-1 results, plus recall@3.

In this run, top-1 rose from 70% (14/20) to 100% (20/20), and recall@3 reached 100%. The top-three list contained about 450 description words across the 20 queries, compared with 1,560 words for the full pilot catalog, a 71.2% reduction by this rough measure.

benchmark.json contains top-1 accuracy, recall@3, the candidates and a count of description words as a rough context-cost proxy. Word count is not an exact tokenizer count. This hub has no connected LLM, so the numbers do not measure model behavior.

A stronger evaluation would use a held-out set written by school staff, include ambiguous and out-of-scope requests, compare actual model selections, and count dangerous calls separately. Before/after scores on this small hand-written set show that the lexical changes helped these examples; they do not prove that a real model will behave the same way.


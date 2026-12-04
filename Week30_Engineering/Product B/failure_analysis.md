# Discovery failure analysis

## Development set

The original 20 development queries were used to inspect and refine the keyword ranker. The current report records a 70% plain-Jaccard baseline, 90% refined Top-1, and 100% Recall@3. The two Top-1 results that still miss are:

| Query | Expected | Current Top-1 | Expected in Top-3? |
|---|---|---|---|
| “Find a school document about attendance” | `search_documents` | `search_policies` | Yes |
| “Find a worksheet in school files” | `search_documents` | `search_policies` | Yes |

These are ranking mistakes rather than missing candidates. They suggest that overlapping school/document/policy wording needs better intent signals.

## Held-out-style set

The separate 20-query set scored 80% Top-1 and 95% Recall@3. The contact lookup “look up an email for Ms Rivera in the directory” still ranks `send_message` first, although `find_contact` is in the top three. “Get contact details for the library coordinator” ranks the course schedule first, and “search for the library's device guide” ranks policy search first; the expected tool is in the top three for both. “Show upcoming parent meetings” returns no candidates. These misses remain in the report; I did not tune the ranker to this set after seeing its scores.

This is a held-out-style check, not an independent blinded evaluation. The cases were authored within this project; school staff should provide a genuinely unseen set before treating the score as evidence of generalization.

## Email lookup failure

The Product A development query “find a teacher email address” originally ranked `send_message` above `find_contact` because `email` expanded to `send` and `message`, and the original token was removed. The expansion now retains the original word, and read-intent phrases such as `find`, `address`, `contact`, and `lookup` lower the rank of high-risk write tools. A request such as “email a reminder” still ranks `send_message` first. The regenerated full-catalog benchmark now places `find_contact` first for the original failure case.

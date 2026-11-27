# Discovery failure review

The first pass used plain word overlap across the school team's catalog. I checked the misses and risky near-misses, then changed the scorer. The current benchmark records the raw baseline and the improved result on the same 20 requests.

| Case | What went wrong in the first pass | Change I made |
|---|---|---|
| “Find a school document about attendance” | Common words around “find” and “school” pushed the course schedule above document search. | Removed common filler words, expanded “find” as a query synonym, and kept “document” as a stronger match. |
| “Find a worksheet in school files” | The schedule description also mentioned school, so the short query was ambiguous. | Added file/document synonyms and kept the candidate list small so the likely document tool appears in the top three. |
| “Look for an appointment in calendar” | Calendar search and event creation shared words, so the write action ranked first. | Penalized high-risk write tools when the user is looking something up; an explicit create/schedule request still allows the write tool to rank. |
| “Email a reminder to a parent” / “Write a message to the science teacher” | The contact tool could outrank the sender because recipient words such as “teacher” or “email” matched its directory metadata. | Expand synonyms in the query only, not in every tool description, and map “write” to the message action. |
| “Reset student passwords” | Plain overlap routed an unsupported password change toward student progress. | Added a narrow abstention rule for password reset/change requests. No password tool exists in this pilot. |

These are prototype examples, not a guarantee for natural language in general. On this 20-case pilot set, the raw baseline got 14 queries right (70% top-1); the improved ranker got all 20 right (100% top-1 and recall@3). The description-word estimate fell from 1,560 to 450 (71.2%). This is a small hand-written set, so school staff should provide held-out queries before relying on the ranker.

# Failure types for the school client

| Type | Example | How I would notice |
|---|---|---|
| Discovery | The timetable tool is missing. | Expected tool is absent from recall@3. |
| Selection | Calendar search and event creation both appear, but create is selected. | Correct tool appears but is not top-1. |
| Parameterization | The date is “next Friday” when the schema expects YYYY-MM-DD. | Schema check rejects it before execution. |
| Authorization | A student calls the progress tool. | Policy returns an authorization error and logs the denial. |
| Execution | A connected calendar provider is unavailable. | Gateway records an execution failure with request ID. |
| Recovery | A timed-out write is repeated and creates duplicate events. | A duplicate side effect or retry without an idempotency key. |

These labels help the team tell whether to improve descriptions, ranking, schemas, access rules or the provider. A wrong answer from an LLM is not the only possible cause.


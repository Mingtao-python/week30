# Product A request path

    User request
        ↓
    Candidate search over approved tools visible to the role
        ↓
    User selects a candidate
        ↓
    JSON schema validation
        ↓
    Registry-state, role, and permission-scope checks
        ↓
    One-time human confirmation for high-risk calls
        ↓
    Local handler with a time limit
        ↓
    Output schema, sensitive-field, and size validation
        ↓
    Structured result and audit event

Discovery, authorization and execution each have a separate check. A description can help find a tool; it cannot give the caller permission. The role selector is a demo control, not authentication. Audit JSONL is local and can be altered; timeout only limits how long the caller waits, not whether a running thread stops.


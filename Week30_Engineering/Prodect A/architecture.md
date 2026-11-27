# Product A request path

    User request
        ↓
    Candidate search over approved tools visible to the role
        ↓
    User selects a candidate
        ↓
    JSON schema validation
        ↓
    Registry-state and role policy
        ↓
    One-time human confirmation for high-risk calls
        ↓
    Local handler with a time limit
        ↓
    Structured result and audit event

Discovery, authorization and execution each have a separate check. A description can help find a tool; it cannot give the caller permission.


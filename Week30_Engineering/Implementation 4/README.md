# Implementation 4 — Side-effect Safety

High-risk calls stop and ask for confirmation. The short-lived approval is bound to the actor, tool and exact arguments, and it can be used once. Declining the confirmation ends the flow. The gateway does not retry side effects automatically.

The tests include a blocked entry with a misleading description. It is not discoverable and cannot run when its name is called directly.


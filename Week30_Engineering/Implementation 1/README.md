# Implementation 1 — ToolSpec and Registry

The shared contract and catalog are in tool_hub/spec.py and tool_hub/registry.py. New entries start pending. An admin may approve or block a tool. Pending and blocked entries are omitted from the normal catalog, and the gateway rejects them even if their names are guessed.

The registry is in memory for this prototype. A real school service would persist approved versions and review history.


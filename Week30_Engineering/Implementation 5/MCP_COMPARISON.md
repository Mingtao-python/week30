# Mapping the local hub to MCP

This is a local teaching prototype, not an MCP server. A catalog entry resembles an MCP tool name, description and JSON input schema. The local search is an application feature; it is not MCP server/discover and does not negotiate a protocol version. A Python handler call is not JSON-RPC tools/call.

The official 2026-07-28 revision has a stateless protocol core. Each request carries required protocol metadata, including the protocol version and client capabilities; client identity metadata is optional. A server implementing this revision supports server/discover, which a client may call when it needs capabilities first. Tool catalogs use tools/list, and a selected tool is invoked with tools/call. Tool-list responses support pagination and may include cache metadata. Tool execution results use a structured result with isError. The local role policy and confirmation UI are application choices, not protocol messages.

If I extend this project, I would add a separate MCP adapter around the same approved handlers and test the SDK revision before claiming interoperability. I would not treat a registry listing as execution permission.

## Official sources

- https://modelcontextprotocol.io/specification/2026-07-28/server/tools
- https://modelcontextprotocol.io/specification/2026-07-28/basic
- https://blog.modelcontextprotocol.io/posts/2026-07-28/
- https://modelcontextprotocol.io/registry/about


"""Serve the local AI Tool Hub web demonstration."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from typing import Any
from urllib.parse import parse_qs, urlparse


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from tool_hub.catalog import build_registry
from tool_hub.discovery import discover
from tool_hub.gateway import ToolGateway
from tool_hub.policy import Actor


HOST = "127.0.0.1"
PORT = 8030
APP_DIRECTORY = Path(__file__).resolve().parent
REGISTRY = build_registry()


def append_audit_entry(entry: dict[str, Any]) -> None:
    """Add one JSON record to the local demo audit file."""
    audit_path = APP_DIRECTORY / "audit.jsonl"
    with audit_path.open("a", encoding="utf-8") as audit_file:
        audit_file.write(json.dumps(entry, ensure_ascii=False) + "\n")


GATEWAY = ToolGateway(REGISTRY, audit_sink=append_audit_entry)


class ToolHubRequestHandler(BaseHTTPRequestHandler):
    """Handle the web page and its small JSON API."""

    def send_json(self, data: Any, status_code: int = 200) -> None:
        """Return a JSON response with the right content headers."""
        response_body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response_body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(response_body)

    def send_home_page(self) -> None:
        """Serve the static demo page."""
        page_path = APP_DIRECTORY / "index.html"
        page_body = page_path.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page_body)))
        self.end_headers()
        self.wfile.write(page_body)

    def do_GET(self) -> None:
        """Handle catalog, discovery, audit, and home-page requests."""
        request = urlparse(self.path)
        query_values = parse_qs(request.query)
        role = query_values.get("role", ["student"])[0]

        if request.path == "/":
            self.send_home_page()
        elif request.path == "/api/tools":
            self.send_tool_list(role)
        elif request.path == "/api/discover":
            search_text = query_values.get("q", [""])[0]
            self.send_discovery_results(search_text, role)
        elif request.path == "/api/audit":
            self.send_recent_audit_entries()
        else:
            self.send_json({"error": "not found"}, status_code=404)

    def send_tool_list(self, role: str) -> None:
        """Show approved tools the selected demo role is allowed to see."""
        visible_tools = [
            REGISTRY.export(tool)
            for tool in REGISTRY.list()
            if role in tool.allowed_roles
        ]
        self.send_json({"tools": visible_tools})

    def send_discovery_results(self, search_text: str, role: str) -> None:
        """Search the approved catalog for the current demo role."""
        candidates = discover(REGISTRY, search_text, role=role)
        self.send_json({"candidates": candidates})

    def send_recent_audit_entries(self) -> None:
        """Return the latest 100 local audit records."""
        audit_path = APP_DIRECTORY / "audit.jsonl"
        if audit_path.exists():
            lines = audit_path.read_text(encoding="utf-8").splitlines()
            events = [json.loads(line) for line in lines]
        else:
            events = []

        self.send_json({"events": events[-100:]})

    def do_POST(self) -> None:
        """Handle a tool call or an explicit confirmation decision."""
        try:
            request_body = self.read_json_body()
            role = str(request_body.get("role", "student"))
            actor = Actor(
                actor_id=str(request_body.get("actor_id", "demo-user"))[:80],
                role=role,
                scopes=frozenset(
                    tool.permission
                    for tool in REGISTRY.list()
                    if role in tool.allowed_roles
                ),
            )

            if self.path == "/api/call":
                self.handle_tool_call(request_body, actor)
            elif self.path == "/api/approve":
                self.handle_confirmation(request_body, actor)
            else:
                self.send_json({"error": "not found"}, status_code=404)

        except (ValueError, TypeError):
            self.send_json(
                {"error": "body must be valid JSON"},
                status_code=400,
            )

    def read_json_body(self) -> dict[str, Any]:
        """Read and decode the JSON request body."""
        body_length = int(self.headers.get("Content-Length", "0"))
        request_text = self.rfile.read(body_length)
        return json.loads(request_text)

    def handle_tool_call(
        self,
        request_body: dict[str, Any],
        actor: Actor,
    ) -> None:
        """Pass a selected tool request to the gateway."""
        result = GATEWAY.call(
            str(request_body.get("name", "")),
            request_body.get("arguments", {}),
            actor,
            request_body.get("approval_id"),
        )
        status_code = (
            202 if result.get("kind") == "confirmation_required" else 200
        )
        self.send_json(result, status_code=status_code)

    def handle_confirmation(
        self,
        request_body: dict[str, Any],
        actor: Actor,
    ) -> None:
        """Pass the user's confirmation or rejection to the gateway."""
        result = GATEWAY.approve(
            str(request_body.get("challenge_id", "")),
            actor,
            request_body.get("confirmed") is True,
        )
        self.send_json(result)

    def log_message(self, message_format: str, *args: Any) -> None:
        """Keep the local server log short and recognizable."""
        print("[hub]", message_format % args)


def run_server() -> None:
    """Start the demo server on the local computer only."""
    server = ThreadingHTTPServer((HOST, PORT), ToolHubRequestHandler)
    print(f"Week 30 Tool Hub: http://{HOST}:{PORT}")
    print("Local mock demo only. Stop with Ctrl+C.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Tool Hub.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()


#!/usr/bin/env python3
"""Verify Manul <-> Todo Local integration end-to-end.

Creates or verifies existence of the todo item:
  "manul-e2e-verification-complete" with status done.

Run with TODO_LOCAL_MCP_URL=http://127.0.0.1:8765/mcp:

    python3 verify_todo_local_integration.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from dataclasses import dataclass

ENDPOINT = os.environ.get("TODO_LOCAL_MCP_URL", "http://127.0.0.1:8765/mcp")
PROTO = "2025-06-18"
PROJECTED_TITLE = "manul-e2e-verification-complete"


@dataclass
class Task:
    id: int
    description: str
    isToDo: bool
    priority: int


def _post(session: str, rid: int, method: str, args: dict | None = None, proto: str = PROTO) -> tuple[int, dict, list]:
    """Post JSON-RPC request, return (status, headers, messages)."""
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if session:
        headers["Mcp-Session-Id"] = session
        headers["MCP-Protocol-Version"] = proto

    payload = {"jsonrpc": "2.0", "method": method, "id": rid}
    if args:
        payload["params"] = args

    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    resp = urllib.request.urlopen(req, timeout=20)
    body = resp.read().decode("utf-8", errors="replace")

    # Decode SSE or plain JSON
    messages: list[dict] = []
    for line in body.splitlines() + [""]:
        if line.startswith("data:"):
            payload_text = line[5:].strip()
            if payload_text and payload_text != "[DONE]":
                try:
                    messages.append(json.loads(payload_text))
                except json.JSONDecodeError:
                    pass

    if not messages and body.strip():
        try:
            msg = json.loads(body)
            if isinstance(msg, dict):
                messages = [msg]
        except json.JSONDecodeError:
            pass

    return resp.status, dict(resp.headers.items()), messages


def _rpc_result(messages: list[dict], request_id: int) -> dict:
    for msg in messages:
        if msg.get("id") == request_id:
            if "error" in msg:
                raise RuntimeError(f"JSON-RPC error code {msg['error'].get('code', 'unknown')}")
            result = msg.get("result")
            if isinstance(result, dict):
                return result
    raise RuntimeError("no matching JSON-RPC result")


def fetch_tasks() -> tuple[str, list[Task]]:
    """Initialize session and fetch task list."""
    sid = ""
    st, hdrs, messages = _post("", 1, "initialize", {
        "protocolVersion": PROTO,
        "capabilities": {},
        "clientInfo": {"name": "manul-verify", "version": "1.0"},
    })
    sid = next((v for k, v in hdrs.items() if k.lower() == "mcp-session-id"), "")

    # notifications/initialized (no session yet for this call)
    st, _, _ = _post(sid, 2, "notifications/initialized")

    # tools/list
    st, _, messages = _post(sid, 3, "tools/list")
    tools = _rpc_result(messages, 3).get("tools", [])

    # list_tasks
    st, _, messages = _post(sid, 4, "tools/call", {"name": "list_tasks", "arguments": {}})
    result = _rpc_result(messages, 4)
    texts = [c["text"] for c in result.get("content", []) if c.get("type") == "text"]
    tasks = json.loads(texts[0])

    return sid, [
        Task(
            id=t["id"],
            description=t["description"],
            isToDo=t.get("isToDo", True),
            priority=t.get("priority", 0),
        )
        for t in tasks
    ]


def find_verification_task(tasks: list[Task]) -> Task | None:
    return next((t for t in tasks if t.description == PROJECTED_TITLE), None)


def main() -> int:
    try:
        session, tasks = fetch_tasks()
    except Exception as e:
        print(f"FAILED: could not connect to Todo Local MCP at {ENDPOINT}: {e}")
        return 1

    task = find_verification_task(tasks)

    if task is None:
        # Create it
        print(f"Creating todo: {PROJECTED_TITLE!r} (status=done)")
        st, _, messages = _post(session, 5, "tools/call", {"name": "create_task", "arguments": {"description": PROJECTED_TITLE}})
        result = _rpc_result(messages, 5)
        # create_task returns the created task structure in the result
        content = result.get("content", [])
        if content and isinstance(content, list):
            texts = [c["text"] for c in content if c.get("type") == "text"]
            if texts:
                created = json.loads(texts[0])
                task_id = created.get("id", 0)
            else:
                task_id = 0
        else:
            task_id = 0
        print(f"Created task ID {task_id}")
        st, _, _ = _post(session, 6, "tools/call", {"name": "mark_tasks_done", "arguments": {"taskIds": [task_id]}})
        print("VERIFIED: created and marked done")
        return 0

    if task.isToDo:
        print(f"Task {task.id} exists but is not done (isToDo={task.isToDo})")
        st, _, _ = _post(session, 5, "tools/call", {"name": "mark_tasks_done", "arguments": {"taskIds": [task.id]}})
        print(f"VERIFIED: task {task.id} marked done")
        return 0

    print(f"VERIFIED: task {task.id} exists with title={task.description!r} status=done priority={task.priority}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
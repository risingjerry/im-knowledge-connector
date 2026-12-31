"""Minimal zero-dependency stdio MCP JSON-RPC 2.0 reference server implementing OmniEnvelope v1 tools."""
from __future__ import annotations

import json
import sys
import time
from typing import Any

from guardrails import DebounceCoalescer, HumanTakeoverLock, check_outbound

LOCK = HumanTakeoverLock(ttl_seconds=1200)
COALESCER = DebounceCoalescer()
ARCHIVE: list[dict[str, Any]] = []

TOOLS = [
    {
        "name": "siyu_status",
        "description": "Report connector protocol version and loaded reference adapters.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "siyu_list_connectors",
        "description": "List standard connector drivers (im_alpha, im_ent, im_community, im_work, im_collab).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "siyu_check_outbound",
        "description": "Check draft reply against DLP blocked terms and split into natural chat bubbles.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {"text": {"type": "string"}, "conversation_id": {"type": "string"}},
        },
    },
    {
        "name": "siyu_archive_search",
        "description": "Search normalized OmniEnvelope v1 records in the local reference archive.",
        "inputSchema": {
            "type": "object",
            "required": ["query"],
            "properties": {"query": {"type": "string"}},
        },
    },
]


def handle_rpc(msg: dict[str, Any]) -> dict[str, Any] | None:
    mid = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "im-knowledge-connector-ref", "version": "1.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "siyu_status":
            data = {
                "ok": True,
                "edition": "open-core-reference",
                "schema": "ob.envelope.v1",
                "native_runtime_url": "https://siyuagent.com",
                "archived_count": len(ARCHIVE),
            }
        elif name == "siyu_list_connectors":
            data = {
                "connectors": [
                    {"id": "im_alpha", "label": "WeChat Connector", "reference": "native-runtime"},
                    {"id": "im_ent", "label": "WeCom Connector", "reference": "webhook-template"},
                    {"id": "im_community", "label": "QQ Connector", "reference": "onebot_qq_bridge.py"},
                    {"id": "im_work", "label": "DingTalk Connector", "reference": "webhook-template"},
                    {"id": "im_collab", "label": "Feishu Connector", "reference": "webhook-template"},
                ]
            }
        elif name == "siyu_check_outbound":
            cid = str(args.get("conversation_id") or "")
            muted = bool(cid and LOCK.is_muted(cid))
            dec = check_outbound(str(args.get("text") or ""))
            data = {
                "allowed": dec.allowed and not muted,
                "muted_by_colleague": muted,
                "blocked_term": dec.blocked_term,
                "bubbles": dec.bubbles if (dec.allowed and not muted) else [],
                "checked_at_ms": int(time.time() * 1000),
            }
        elif name == "siyu_archive_search":
            q = str(args.get("query") or "").lower()
            hits = [r for r in ARCHIVE if q in str(r.get("text") or "").lower()]
            data = {"query": q, "count": len(hits), "items": hits[:20]}
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}]},
        }
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "result": {}}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        resp = handle_rpc(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Minimal zero-dependency stdio MCP JSON-RPC 2.0 reference server implementing OmniEnvelope v1 tools."""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
from typing import Any

_ADAPTER_DIR = str(pathlib.Path(__file__).resolve().parent)
if _ADAPTER_DIR not in sys.path:
    sys.path.insert(0, _ADAPTER_DIR)

from guardrails import DebounceCoalescer, HumanTakeoverLock, check_outbound  # noqa: E402
from onebot_qq_bridge import normalize_onebot_event  # noqa: E402
from webhook_connector_template import normalize_webhook_payload  # noqa: E402

__version__ = "0.1.0"
REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
REQUIRED_ENVELOPE_FIELDS = (
    "schema",
    "connector",
    "seat_id",
    "conversation_id",
    "sender_id",
    "sender_role",
    "kind",
    "text",
    "timestamp_ms",
)

LOCK = HumanTakeoverLock(ttl_seconds=1200)
COALESCER = DebounceCoalescer()
ARCHIVE: list[dict[str, Any]] = []
ARCHIVE_PATH: pathlib.Path | None = None

TOOLS = [
    {
        "name": "siyu_status",
        "description": "Report connector protocol version, loaded reference adapters, and archive count.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "siyu_list_connectors",
        "description": "List standard connector drivers (im_alpha, im_ent, im_community, im_work, im_collab).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "siyu_check_outbound",
        "description": "Check draft reply against DLP blocked terms and colleague mute lock, then split into natural chat bubbles.",
        "inputSchema": {
            "type": "object",
            "required": ["text"],
            "properties": {
                "text": {"type": "string"},
                "conversation_id": {"type": "string"},
                "colleague_spoke": {"type": "boolean"},
            },
        },
    },
    {
        "name": "siyu_archive_ingest",
        "description": "Store a normalized OmniEnvelope v1 message record in the local JSONL archive.",
        "inputSchema": {
            "type": "object",
            "required": ["envelope"],
            "properties": {"envelope": {"type": "object"}},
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


def load_archive(path: pathlib.Path) -> None:
    global ARCHIVE, ARCHIVE_PATH
    ARCHIVE_PATH = path
    ARCHIVE = []
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            doc = json.loads(line)
            if isinstance(doc, dict):
                ARCHIVE.append(doc)
        except json.JSONDecodeError:
            continue


def append_archive(envelope: dict[str, Any]) -> None:
    ARCHIVE.append(envelope)
    if ARCHIVE_PATH is not None:
        ARCHIVE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with ARCHIVE_PATH.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(envelope, ensure_ascii=False) + "\n")


def validate_envelope_dict(env: Any) -> list[str]:
    if not isinstance(env, dict):
        return ["envelope must be a JSON object"]
    missing = [f for f in REQUIRED_ENVELOPE_FIELDS if f not in env]
    errors = [f"missing required field: {f}" for f in missing]
    if env.get("schema") != "ob.envelope.v1":
        errors.append("schema must equal 'ob.envelope.v1'")
    if env.get("connector") not in {"im_alpha", "im_ent", "im_community", "im_work", "im_collab", "custom"}:
        errors.append("connector must be one of im_alpha|im_ent|im_community|im_work|im_collab|custom")
    return errors


def validate_schemas() -> dict[str, Any]:
    env_path = REPO_ROOT / "schema" / "omni_envelope.schema.json"
    tools_path = REPO_ROOT / "schema" / "mcp_tools.json"
    env_schema = json.loads(env_path.read_text(encoding="utf-8"))
    tools_doc = json.loads(tools_path.read_text(encoding="utf-8"))
    tools = tools_doc.get("tools") or []
    declared_count = tools_doc.get("count")
    names = [t.get("name") for t in tools]
    ok = (
        env_schema.get("properties", {}).get("schema", {}).get("const") == "ob.envelope.v1"
        and len(tools) == declared_count
        and len(names) == len(set(names))
        and all(t.get("name") and t.get("description") for t in tools)
    )
    return {
        "ok": ok,
        "schema_version": "ob.envelope.v1",
        "envelope_required_fields": env_schema.get("required", []),
        "mcp_tool_count": len(tools),
        "unique_tool_names": len(set(names)),
    }


def run_demo() -> dict[str, Any]:
    qq_env = normalize_onebot_event(
        {
            "post_type": "message",
            "message_type": "group",
            "group_id": 10001,
            "user_id": 20002,
            "self_id": 99999,
            "raw_message": "In stock? Need 50 units quote.",
            "time": 1767225600,
        },
        seat_id="demo_qq",
    )
    wecom_colleague = normalize_webhook_payload(
        "im_ent",
        {
            "chat_id": "sales-room-01",
            "sender_id": "staff_01",
            "text": "I'll follow up with this account directly.",
            "is_internal_staff": True,
            "timestamp_ms": 1767225605000,
        },
        seat_id="demo_ent",
    )
    demo_lock = HumanTakeoverLock(ttl_seconds=1200)
    demo_lock.on_colleague_message(wecom_colleague["conversation_id"], now=100.0)

    burst = DebounceCoalescer(silence_s=2.0, max_wait_s=8.0)
    burst.push("cnv_demo_burst", "Hey, quick question", now=1.0)
    burst.push("cnv_demo_burst", "What is the standard warranty?", now=2.0)

    blocked = check_outbound("List price is 4980, internal cost (内部底价) is 1800.")
    safe = check_outbound("### Standard Pricing\n**Connector Edition** is 2980/seat. Full package is 4980/seat.")

    return {
        "ok": True,
        "version": __version__,
        "mode": "synthetic-demo",
        "qq_envelope": qq_env,
        "wecom_colleague_muted": demo_lock.is_muted(wecom_colleague["conversation_id"], now=300.0),
        "coalesced_turn": burst.flush_ready(now=4.2),
        "dlp_blocked_example": {
            "allowed": blocked.allowed,
            "blocked_term": blocked.blocked_term,
        },
        "safe_outbound_bubbles": safe.bubbles,
        "schema_summary": validate_schemas(),
    }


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
                "serverInfo": {"name": "im-knowledge-connector-ref", "version": __version__},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "siyu_status":
            data: dict[str, Any] = {
                "ok": True,
                "edition": "open-core-reference",
                "version": __version__,
                "schema": "ob.envelope.v1",
                "native_runtime_url": "https://siyuagent.com",
                "archive_path": str(ARCHIVE_PATH) if ARCHIVE_PATH else None,
                "archived_count": len(ARCHIVE),
            }
        elif name == "siyu_list_connectors":
            data = {
                "ok": True,
                "connectors": [
                    {"id": "im_alpha", "label": "WeChat Connector", "reference": "native-runtime"},
                    {"id": "im_ent", "label": "WeCom Connector", "reference": "webhook-template"},
                    {"id": "im_community", "label": "QQ Connector", "reference": "onebot_qq_bridge.py"},
                    {"id": "im_work", "label": "DingTalk Connector", "reference": "webhook-template"},
                    {"id": "im_collab", "label": "Feishu Connector", "reference": "webhook-template"},
                ],
            }
        elif name == "siyu_check_outbound":
            cid = str(args.get("conversation_id") or "")
            if cid and args.get("colleague_spoke"):
                LOCK.on_colleague_message(cid)
            muted = bool(cid and LOCK.is_muted(cid))
            dec = check_outbound(str(args.get("text") or ""))
            data = {
                "ok": True,
                "allowed": dec.allowed and not muted,
                "muted_by_colleague": muted,
                "blocked_term": dec.blocked_term,
                "bubbles": dec.bubbles if (dec.allowed and not muted) else [],
                "checked_at_ms": int(time.time() * 1000),
            }
        elif name == "siyu_archive_ingest":
            env = args.get("envelope")
            errs = validate_envelope_dict(env)
            if errs:
                return {
                    "jsonrpc": "2.0",
                    "id": mid,
                    "error": {"code": -32602, "message": "; ".join(errs)},
                }
            append_archive(env)
            data = {"ok": True, "archived_count": len(ARCHIVE), "conversation_id": env["conversation_id"]}
        elif name == "siyu_archive_search":
            q = str(args.get("query") or "").lower()
            hits = [r for r in ARCHIVE if q in str(r.get("text") or "").lower()]
            data = {"ok": True, "query": q, "count": len(hits), "items": hits[:20]}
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mcp_bridge_server.py",
        description="Zero-dependency OmniEnvelope v1 MCP reference server (stdio JSON-RPC 2.0).",
    )
    parser.add_argument("--version", action="version", version=f"im-knowledge-connector {__version__}")
    parser.add_argument("--demo", action="store_true", help="Run a synthetic end-to-end demo and print JSON.")
    parser.add_argument("--validate-schemas", action="store_true", help="Validate bundled JSON schemas and exit.")
    parser.add_argument("--archive", metavar="PATH", help="Optional local JSONL archive file for ingest/search.")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    if args.archive:
        load_archive(pathlib.Path(args.archive).expanduser())

    if args.validate_schemas:
        res = validate_schemas()
        sys.stdout.write(json.dumps(res, ensure_ascii=False, indent=2) + "\n")
        return 0 if res["ok"] else 1

    if args.demo:
        sys.stdout.write(json.dumps(run_demo(), ensure_ascii=False, indent=2) + "\n")
        return 0

    exit_code = 0
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc.msg}"}}
            sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
            sys.stdout.flush()
            exit_code = 1
            continue
        resp = handle_rpc(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())

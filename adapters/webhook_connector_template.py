"""Generic webhook adapter template for WeCom (im_ent), DingTalk (im_work), and Feishu (im_collab)."""
from __future__ import annotations

import hashlib
import time
from typing import Any


def normalize_webhook_payload(connector_id: str, payload: dict[str, Any], seat_id: str = "ent_01") -> dict[str, Any]:
    raw_conv = str(payload.get("conversation_id") or payload.get("chat_id") or "default")
    raw_sender = str(payload.get("sender_id") or "unknown")
    is_colleague = bool(payload.get("is_internal_staff"))
    return {
        "schema": "ob.envelope.v1",
        "connector": connector_id,
        "seat_id": seat_id,
        "conversation_id": "cnv_" + hashlib.sha256(f"{connector_id}:{raw_conv}".encode()).hexdigest()[:12],
        "sender_id": "act_" + hashlib.sha256(raw_sender.encode()).hexdigest()[:10],
        "sender_role": "colleague" if is_colleague else "external",
        "kind": str(payload.get("kind") or "text"),
        "text": str(payload.get("text") or ""),
        "mentions_seat": bool(payload.get("mentions_bot")),
        "trust_level": "external_untrusted",
        "timestamp_ms": int(payload.get("timestamp_ms") or time.time() * 1000),
    }

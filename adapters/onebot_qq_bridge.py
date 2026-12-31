"""Lightweight OneBot v11 (QQ) event normalizer mapping raw QQ events to OmniEnvelope v1."""
from __future__ import annotations

import hashlib
import time
from typing import Any


def normalize_onebot_event(event: dict[str, Any], seat_id: str = "qq_01") -> dict[str, Any] | None:
    if event.get("post_type") != "message":
        return None
    is_group = event.get("message_type") == "group"
    raw_conv = f"group:{event.get('group_id')}" if is_group else f"user:{event.get('user_id')}"
    conv_id = "cnv_" + hashlib.sha256(f"{seat_id}:{raw_conv}".encode()).hexdigest()[:12]
    raw_msg = event.get("raw_message") or event.get("message") or ""
    if isinstance(raw_msg, list):
        text = "".join(seg.get("data", {}).get("text", "") for seg in raw_msg if seg.get("type") == "text")
    else:
        text = str(raw_msg)
    return {
        "schema": "ob.envelope.v1",
        "connector": "im_community",
        "seat_id": seat_id,
        "conversation_id": conv_id,
        "sender_id": "act_" + hashlib.sha256(str(event.get("user_id", "")).encode()).hexdigest()[:10],
        "sender_role": "external",
        "kind": "text",
        "text": text,
        "mentions_seat": f"[CQ:at,qq={event.get('self_id', '')}]" in text,
        "trust_level": "external_untrusted",
        "timestamp_ms": int(event.get("time") or time.time()) * 1000,
    }

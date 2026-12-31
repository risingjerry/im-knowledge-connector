"""Reference enterprise IM guardrails: debounce coalescing, 20-min colleague mute, DLP blocking, and bubble splitting."""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field


DEFAULT_BLOCKED_TERMS = ("拿货价", "内部底价", "进货价", "毛利率", "成本价")


def strip_markdown(text: str) -> str:
    cleaned = re.sub(r"^#{1,6}\s+(.+)$", r"\1：", text, flags=re.MULTILINE)
    cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"`([^`]+)`", r"\1", cleaned)
    cleaned = re.sub(r"：\s*\n+", "：", cleaned)
    cleaned = re.sub(r"\n{2,}", "\n", cleaned)
    return cleaned.strip()


def split_bubbles(text: str, max_chars: int = 68) -> list[str]:
    clean = strip_markdown(text)
    if not clean:
        return []
    parts = [p.strip() for p in re.split(r"(?<=[。！？\n])", clean) if p.strip()]
    if len(parts) <= 1:
        return [clean]
    merged: list[str] = []
    buf = ""
    for seg in parts:
        if len(buf) + len(seg) <= max_chars:
            buf += seg
        else:
            if buf:
                merged.append(buf)
            buf = seg
    if buf:
        merged.append(buf)
    return merged


@dataclass
class OutboundDecision:
    allowed: bool
    blocked_term: str | None = None
    bubbles: list[str] = field(default_factory=list)


def check_outbound(text: str, blocked_terms: tuple[str, ...] = DEFAULT_BLOCKED_TERMS) -> OutboundDecision:
    lowered = text.lower()
    for term in blocked_terms:
        if term.lower() in lowered:
            return OutboundDecision(allowed=False, blocked_term=term, bubbles=[])
    return OutboundDecision(allowed=True, bubbles=split_bubbles(text))


class HumanTakeoverLock:
    """Silences automated replies for `ttl_seconds` whenever a human colleague speaks in a group."""

    def __init__(self, ttl_seconds: int = 1200):
        self.ttl_seconds = ttl_seconds
        self._muted_until: dict[str, float] = {}

    def on_colleague_message(self, conversation_id: str, now: float | None = None) -> None:
        ts = time.time() if now is None else now
        self._muted_until[conversation_id] = ts + self.ttl_seconds

    def is_muted(self, conversation_id: str, now: float | None = None) -> bool:
        ts = time.time() if now is None else now
        until = self._muted_until.get(conversation_id, 0.0)
        return ts < until


class DebounceCoalescer:
    """Coalesces consecutive customer bursts into one semantic turn before waking an Agent."""

    def __init__(self, silence_s: float = 2.2, max_wait_s: float = 8.0):
        self.silence_s = silence_s
        self.max_wait_s = max_wait_s
        self._buffers: dict[str, dict] = {}

    def push(self, conversation_id: str, text: str, now: float | None = None) -> None:
        ts = time.time() if now is None else now
        entry = self._buffers.get(conversation_id)
        if entry is None:
            self._buffers[conversation_id] = {"started": ts, "last": ts, "texts": [text]}
        else:
            entry["last"] = ts
            entry["texts"].append(text)

    def flush_ready(self, now: float | None = None) -> list[tuple[str, str]]:
        ts = time.time() if now is None else now
        ready: list[tuple[str, str]] = []
        for cid in list(self._buffers):
            entry = self._buffers[cid]
            if (ts - entry["last"]) >= self.silence_s or (ts - entry["started"]) >= self.max_wait_s:
                ready.append((cid, "\n".join(entry["texts"])))
                del self._buffers[cid]
        return ready

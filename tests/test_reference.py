import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters"))

from guardrails import DebounceCoalescer, HumanTakeoverLock, check_outbound
from mcp_bridge_server import handle_rpc, load_archive, validate_schemas
from onebot_qq_bridge import normalize_onebot_event
from webhook_connector_template import normalize_webhook_payload


class ConnectorReferenceTests(unittest.TestCase):
    def test_dlp_blocks_internal_price_and_splits_safe_reply(self):
        bad = check_outbound("对外报 4980，其实我们拿货价只要 1800")
        self.assertFalse(bad.allowed)
        self.assertEqual(bad.blocked_term, "拿货价")
        good = check_outbound("### 报价\n**通用版**首期 2980 元。全包版 4980 元。")
        self.assertTrue(good.allowed)
        self.assertTrue(all("*" not in b and "#" not in b for b in good.bubbles))

    def test_human_takeover_mute_and_debounce(self):
        lock = HumanTakeoverLock(ttl_seconds=1200)
        lock.on_colleague_message("cnv_1", now=100.0)
        self.assertTrue(lock.is_muted("cnv_1", now=500.0))
        self.assertFalse(lock.is_muted("cnv_1", now=1400.0))
        c = DebounceCoalescer(silence_s=2.0, max_wait_s=8.0)
        c.push("cnv_2", "在吗", now=1.0)
        c.push("cnv_2", "多少钱", now=2.0)
        self.assertEqual(c.flush_ready(now=3.0), [])
        self.assertEqual(c.flush_ready(now=4.2), [("cnv_2", "在吗\n多少钱")])

    def test_onebot_webhook_and_mcp_server(self):
        env = normalize_onebot_event(
            {"post_type": "message", "message_type": "group", "group_id": 123, "user_id": 456, "raw_message": "你好", "time": 1700000000}
        )
        self.assertEqual(env["connector"], "im_community")
        self.assertEqual(env["schema"], "ob.envelope.v1")
        wh = normalize_webhook_payload("im_ent", {"chat_id": "g1", "sender_id": "u1", "text": "报价", "is_internal_staff": True})
        self.assertEqual(wh["sender_role"], "colleague")
        listed = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(len(listed["result"]["tools"]), 5)
        unknown = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "no_such_tool"}})
        self.assertEqual(unknown["error"]["code"], -32601)

    def test_archive_ingest_search_and_colleague_mute_via_mcp(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive_file = pathlib.Path(tmp) / "archive.jsonl"
            load_archive(archive_file)
            env = normalize_webhook_payload(
                "im_collab",
                {"chat_id": "proj-1", "sender_id": "u9", "text": "Standard warranty is 12 months", "timestamp_ms": 1767225600000},
            )
            ing = handle_rpc(
                {"jsonrpc": "2.0", "id": 10, "method": "tools/call", "params": {"name": "siyu_archive_ingest", "arguments": {"envelope": env}}}
            )
            ing_payload = json.loads(ing["result"]["content"][0]["text"])
            self.assertTrue(ing_payload["ok"])
            self.assertEqual(ing_payload["archived_count"], 1)

            hit = handle_rpc(
                {"jsonrpc": "2.0", "id": 11, "method": "tools/call", "params": {"name": "siyu_archive_search", "arguments": {"query": "warranty"}}}
            )
            hit_payload = json.loads(hit["result"]["content"][0]["text"])
            self.assertEqual(hit_payload["count"], 1)

            muted = handle_rpc(
                {
                    "jsonrpc": "2.0",
                    "id": 12,
                    "method": "tools/call",
                    "params": {
                        "name": "siyu_check_outbound",
                        "arguments": {"conversation_id": env["conversation_id"], "colleague_spoke": True, "text": "Hello!"},
                    },
                }
            )
            muted_payload = json.loads(muted["result"]["content"][0]["text"])
            self.assertFalse(muted_payload["allowed"])
            self.assertTrue(muted_payload["muted_by_colleague"])

            bad_ing = handle_rpc(
                {"jsonrpc": "2.0", "id": 13, "method": "tools/call", "params": {"name": "siyu_archive_ingest", "arguments": {"envelope": {"bad": True}}}}
            )
            self.assertEqual(bad_ing["error"]["code"], -32602)

    def test_schemas_and_cli_demo(self):
        self.assertTrue(validate_schemas()["ok"])
        proc = subprocess.run(
            [sys.executable, str(ROOT / "adapters" / "mcp_bridge_server.py"), "--demo"],
            cwd=tempfile.gettempdir(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        demo = json.loads(proc.stdout)
        self.assertTrue(demo["ok"])
        self.assertTrue(demo["wecom_colleague_muted"])
        self.assertFalse(demo["dlp_blocked_example"]["allowed"])
        self.assertEqual(demo["schema_summary"]["mcp_tool_count"], 33)


if __name__ == "__main__":
    unittest.main()

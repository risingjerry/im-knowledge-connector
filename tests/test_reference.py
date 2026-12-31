import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "adapters"))

from guardrails import DebounceCoalescer, HumanTakeoverLock, check_outbound
from mcp_bridge_server import handle_rpc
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
        self.assertGreaterEqual(len(listed["result"]["tools"]), 4)


if __name__ == "__main__":
    unittest.main()

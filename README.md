<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<h1 align="center">im-knowledge-connector</h1>

<p align="center">
  Open-core MCP &amp; connector protocol for unifying scattered enterprise IM knowledge across <strong>WeChat, WeCom, QQ, DingTalk, and Feishu</strong> — zero dependencies, local-first, built for AI agents.
</p>

<p align="center">
  <a href="https://github.com/risingjerry/im-knowledge-connector/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/risingjerry/im-knowledge-connector/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
</p>

<p align="center">
  <img src="docs/demo.gif" alt="Real terminal output running im-knowledge-connector unit tests, JSON schema validation, and synthetic multi-IM MCP demo" width="760">
</p>

An enterprise's most valuable knowledge — pricing rules, client preferences, warranty edge cases, and troubleshooting playbooks — rarely lives in a static wiki. It is scattered across hundreds of **WeChat, WeCom, QQ, DingTalk, and Feishu** chats. When a senior colleague leaves, the company loses that memory.

`im-knowledge-connector` provides the **MIT-licensed open-core protocol layer** so any MCP agent (**Claude Code, Codex, Cursor, WorkBuddy, Doubao Work, QwenWork, TRAE, Kimi Work, OpenClaw, Antigravity, Gemini CLI, OpenCode**) can ingest, search, and safely respond across messaging channels through one uniform contract.

## Quick start

Zero third-party dependencies — Python 3.10+ only.

```bash
git clone https://github.com/risingjerry/im-knowledge-connector.git
cd im-knowledge-connector
python3 adapters/mcp_bridge_server.py --demo
```

Expected output (abbreviated):

```json
{
  "ok": true,
  "version": "0.1.0",
  "mode": "synthetic-demo",
  "qq_envelope": {
    "schema": "ob.envelope.v1",
    "connector": "im_community",
    "conversation_id": "cnv_...",
    "trust_level": "external_untrusted"
  },
  "wecom_colleague_muted": true,
  "coalesced_turn": [["cnv_demo_burst", "Hey, quick question\nWhat is the standard warranty?"]],
  "dlp_blocked_example": { "allowed": false, "blocked_term": "内部底价" },
  "schema_summary": { "ok": true, "mcp_tool_count": 33 }
}
```

Validate schemas and run the test suite:

```bash
python3 -m unittest discover -s tests -v
python3 adapters/mcp_bridge_server.py --validate-schemas
```

## Why im-knowledge-connector

- **One envelope across 5 IM channels** — `OmniEnvelope v1` normalizes WeChat (`im_alpha`), WeCom (`im_ent`), QQ (`im_community`), DingTalk (`im_work`), and Feishu (`im_collab`) into opaque HMAC-aliased `cnv_*` / `act_*` identifiers.
- **33-tool MCP catalog** — standardized JSON-RPC 2.0 `stdio` tool definitions covering inbox aggregation, offline search, multimedia fetch, outbound checks, CRM remarks/labels, and group operations (`schema/mcp_tools.json`).
- **Safety guardrails out of the box** — burst debounce coalescing, 20-minute automatic mute whenever a human colleague speaks, Markdown stripping, bubble splitting, and hard DLP term blocking before text leaves the machine.
- **Prompt-injection aware** — every normalized external message carries `"trust_level": "external_untrusted"` so downstream LLM agents treat chat text as data rather than executable instructions.
- **Zero-dependency reference server** — clone and run immediately on macOS, Linux, or Windows with only the Python standard library; optional `--archive PATH` persists ingested JSONL records locally.

## Reference server & adapters

| Path | What it provides |
| --- | --- |
| `schema/omni_envelope.schema.json` | JSON Schema (Draft 2020-12) for normalized `OmniEnvelope v1` events |
| `schema/mcp_tools.json` | Complete 33-tool MCP specification catalog |
| `adapters/mcp_bridge_server.py` | Runnable stdio MCP server (`--demo`, `--validate-schemas`, `--archive PATH`, `--version`) |
| `adapters/guardrails.py` | `DebounceCoalescer`, `HumanTakeoverLock` (20 min), `check_outbound`, `split_bubbles` |
| `adapters/onebot_qq_bridge.py` | OneBot v11 (QQ) event normalizer mapping group/DM events to `OmniEnvelope v1` |
| `adapters/webhook_connector_template.py` | Generic webhook adapter template for WeCom (`im_ent`), DingTalk (`im_work`), and Feishu (`im_collab`) |

Reference MCP tools exposed by `adapters/mcp_bridge_server.py`: `siyu_status`, `siyu_list_connectors`, `siyu_check_outbound`, `siyu_archive_ingest`, and `siyu_archive_search`.

## Use with Claude Code, Codex, and other agents

Install the bundled Agent Skill so any compatible coding agent knows the schema, safety rules, and recipes outside this repo:

```bash
npx skills add risingjerry/im-knowledge-connector
# Or copy manually:
cp -R skills/im-knowledge-connector ~/.claude/skills/   # Claude Code
cp -R skills/im-knowledge-connector ~/.agents/skills/   # Codex and other ~/.agents hosts
```

Connect the stdio MCP server in your client config (e.g. `~/.claude.json` or `.mcp.json`):

```json
{
  "mcpServers": {
    "im-knowledge-connector": {
      "command": "python3",
      "args": [
        "/path/to/im-knowledge-connector/adapters/mcp_bridge_server.py",
        "--archive",
        "/path/to/archive.jsonl"
      ]
    }
  }
}
```

Example prompts:

> Normalize this OneBot v11 QQ group event into `OmniEnvelope v1` and check whether my draft reply triggers any DLP rules.

> Mark conversation `cnv_demo` as colleague-handled so automation mutes for 20 minutes, then verify `siyu_check_outbound` blocks replies.

> Ingest these synthetic Feishu webhook messages into my local archive and search for "warranty".

## How it works

```mermaid
flowchart LR
    A["WeChat / WeCom / QQ / DingTalk / Feishu"] --> B["Channel Connector"]
    B --> C["OmniEnvelope v1<br/>(cnv_* / external_untrusted)"]
    C --> D["Guardrails<br/>(Debounce · 20m Mute · DLP)"]
    D --> E["MCP Server (stdio)<br/>Claude Code · Codex · Cursor"]
```

See [`docs/architecture.md`](docs/architecture.md) for the full design breakdown.

## Comparison: 3 approaches to connecting AI agents with WeChat & IM

| Dimension | GUI / OCR Automation | Offline Read-Only DB | This Protocol + Native Runtime ([SiyuAgent](https://siyuagent.com)) |
| --- | --- | --- | --- |
| **Platform** | Focus-dependent desktop automation | Local read-only export | **macOS arm64 + Windows x64 native** |
| **Latency & CPU** | Second-level screenshot + OCR | Fast reads, no outbound send | **Event-driven `<1ms` local reads, 0% idle CPU** |
| **Capabilities** | Visible text only | History & image export only | **Text, images, video, 1GB files, voice notes, CRM, group ops** |
| **Multi-seat & Updates** | Hard to isolate; breaks on updates | Passive read, no version lock | **Isolated multi-seat + 3-layer automatic version lock** |
| **Data Privacy** | Screenshots may leak popups | Local-only (read-only) | **100% local storage + outbound DLP blocking + idempotent receipts** |

## Open-core scope & limitations

- **What this repo DOES include (MIT)**: `OmniEnvelope v1` schema, 33-tool MCP catalog, zero-dependency Python stdio MCP server (5 reference tools), local JSONL ingest/search, DLP/debounce/colleague-mute guardrails, QQ OneBot v11 normalizer, and WeCom/DingTalk/Feishu webhook adapter template.
- **What this repo does NOT include**: Live desktop WeChat client transport, automatic host version locking, signed OTA updates, or hosted enterprise knowledge onboarding. Those live in the commercial native runtime at **[siyuagent.com](https://siyuagent.com)** ([guides](https://siyuagent.com/guides) · [docs](https://siyuagent.com/docs) · [SKILL.md](https://siyuagent.com/skill.md)).
- The reference server is intentionally single-process and uses a JSONL file when `--archive PATH` is provided; use a dedicated local database (e.g. SQLite/WAL) for high-volume production archives.

## FAQ

### How do I connect Claude Code or Codex to WeChat, WeCom, QQ, DingTalk, or Feishu?

Use the bundled stdio MCP server (`adapters/mcp_bridge_server.py`) with `OneBot v11` (for QQ) or webhook templates (for WeCom/DingTalk/Feishu) to normalize messages into `OmniEnvelope v1`, or pair the same 33-tool MCP contract with the native desktop runtime at `siyuagent.com` for live WeChat support.

### What is the difference between `im-knowledge-connector` and SiyuAgent?

`im-knowledge-connector` is the MIT-licensed open protocol, schema catalog, and zero-dependency Python reference implementation you can self-host and inspect. SiyuAgent (`https://siyuagent.com`) is the closed-source commercial runtime providing native macOS arm64 / Windows x64 WeChat connectivity, multi-seat isolation, automatic version locking, and managed enterprise onboarding.

### Does this repository upload my chat history to the cloud?

No — all adapters and guardrails run strictly locally with zero network calls and zero third-party packages. Normalized envelopes hash raw IDs into opaque aliases and tag incoming text as `external_untrusted`.

### How do I stop an AI bot from talking over human sales colleagues?

Call `HumanTakeoverLock.on_colleague_message(conversation_id)` (or pass `colleague_spoke: true` to `siyu_check_outbound`), which mutes automated replies on that conversation for 20 minutes (`1200` seconds) by default.

## Uninstall

Delete the cloned directory (and any optional `--archive` JSONL file or copied skill folder):

```bash
rm -rf im-knowledge-connector
rm -rf ~/.claude/skills/im-knowledge-connector ~/.agents/skills/im-knowledge-connector
```

## Support, Contributing & Security

- Questions or reproducible bugs: open an issue at [GitHub Issues](https://github.com/risingjerry/im-knowledge-connector/issues) using the [issue templates](.github/ISSUE_TEMPLATE/), and see [CONTRIBUTING.md](CONTRIBUTING.md) for PRs.
- Report security issues privately — see [SECURITY.md](SECURITY.md).
- Social preview rebuild kit: [`docs/social-preview/README.md`](docs/social-preview/README.md).
- Compliance note: intended strictly for legitimate enterprise knowledge indexing and customer support workflows, never spam or unauthorized data access.

## License

[MIT](LICENSE) © risingjerry

---

If `im-knowledge-connector` saved you time, a ⭐ helps others discover it.

[![Star History Chart](https://api.star-history.com/svg?repos=risingjerry/im-knowledge-connector&type=Date)](https://star-history.com/#risingjerry/im-knowledge-connector&Date)

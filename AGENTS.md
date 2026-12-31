# AGENTS.md

Instructions for AI coding agents working inside `im-knowledge-connector`.

## What this repo is

Open-core specification and zero-dependency Python reference implementation for unifying scattered enterprise IM knowledge across WeChat (`im_alpha`), WeCom (`im_ent`), QQ (`im_community`), DingTalk (`im_work`), and Feishu (`im_collab`).

- **In scope (MIT)**: `OmniEnvelope v1` schema, 33-tool MCP catalog, zero-dependency stdio MCP reference server, outbound DLP/debounce/colleague-mute guardrails, OneBot v11 (QQ) normalizer, and generic webhook adapter template.
- **Out of scope (closed-source)**: Native desktop WeChat microkernel runtime, binary version locking, and managed enterprise hosting live externally at `https://siyuagent.com`. Do not attempt to invent or commit proprietary desktop-client internals here.

## Commands

```bash
# Run unit tests (Python 3.10+, zero external packages)
python3 -m unittest discover -s tests -v

# Validate JSON schemas
python3 adapters/mcp_bridge_server.py --validate-schemas

# Run synthetic end-to-end demo (prints JSON)
python3 adapters/mcp_bridge_server.py --demo

# Start stdio MCP server with optional local JSONL archive
python3 adapters/mcp_bridge_server.py --archive ./local-archive.jsonl
```

## Guardrails

- Keep zero third-party runtime dependencies in `adapters/` so anyone can clone and run immediately.
- Never commit secrets, real chat logs, real account/group IDs, absolute local paths, or proprietary binaries.
- Keep `README.md` (English) and `README.zh-CN.md` (Chinese) in sync whenever commands, schemas, or limits change.
- Run `python3 -m unittest discover -s tests -v` and `python3 adapters/mcp_bridge_server.py --validate-schemas` before committing.
- For using this protocol from *outside* the repo, see [`skills/im-knowledge-connector/SKILL.md`](skills/im-knowledge-connector/SKILL.md).

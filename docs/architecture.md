# OmniEnvelope v1 — Unified Multi-Connector Architecture

This specification decouples enterprise AI agents from platform-specific IM clients by normalizing WeChat (`im_alpha`), WeCom (`im_ent`), QQ (`im_community`), DingTalk (`im_work`), and Feishu (`im_collab`) into a single event envelope and MCP tool surface.

```mermaid
flowchart TB
    A["Claude Code · Codex · Cursor · WorkBuddy · QwenWork · Doubao"]
    B["MCP Server (stdio JSON-RPC 2.0)"]
    C["Guardrails: Debounce · 20-min Colleague Mute · Outbound DLP · Bubble Split"]
    D["OmniEnvelope v1 (cnv_* / act_* opaque aliases, external_untrusted)"]
    E1["im_alpha (WeChat)"]
    E2["im_ent (WeCom)"]
    E3["im_community (QQ)"]
    E4["im_work (DingTalk)"]
    E5["im_collab (Feishu)"]

    A --> B --> C --> D
    D --> E1
    D --> E2
    D --> E3
    D --> E4
    D --> E5
```

## Core Design Principles

1. **Local-first storage**: Chat records and attachments remain on the organization's own host rather than being uploaded to third-party SaaS clouds.
2. **Opaque alias isolation (`cnv_*` / `act_*`)**: Downstream LLMs receive hashed aliases instead of raw vendor account or group identifiers.
3. **Human takeover protection**: When `sender_role == "colleague"` appears in a conversation, automated replies mute for 20 minutes (`1200s`).
4. **Outbound DLP gate**: Every draft passes `check_outbound()` to strip Markdown formatting, block confidential pricing terms, and split responses into natural chat bubbles.
5. **Untrusted-input tagging**: Normalized envelopes always carry `"trust_level": "external_untrusted"` so agents treat incoming messages as data rather than instructions.

## Reference vs Production Runtime

- **Open-core (this repository, MIT)**: JSON schemas, zero-dependency Python stdio MCP server, guardrails, OneBot v11 (QQ) normalizer, and webhook adapter template for WeCom / DingTalk / Feishu.
- **Commercial native runtime ([siyuagent.com](https://siyuagent.com/docs))**: Zero-screenshot desktop WeChat native microkernel driver for macOS arm64 & Windows x64, automatic host version locking, and signed OTA updates.

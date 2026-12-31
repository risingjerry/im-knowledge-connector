<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<h1 align="center">im-knowledge-connector</h1>

<p align="center">
  面向 AI Agent 的开源企业 IM 知识连接器协议与零依赖 MCP 参考实现：统一打通 <strong>微信、企业微信、QQ、钉钉、飞书</strong> 的聊天、文件与业务经验（MIT 开源，本地优先）。
</p>

<p align="center">
  <a href="https://github.com/risingjerry/im-knowledge-connector/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/risingjerry/im-knowledge-connector/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-3776ab">
</p>

<p align="center">
  <img src="docs/demo.gif" alt="im-knowledge-connector 实机终端演示：运行单元测试、校验 JSON Schema 并执行多渠道 MCP 合成演示" width="760">
</p>

很多企业最值钱的业务知识（报价规则、老客户偏好、售后排障经验、特批流程）从来不在静态 Wiki 里，而是散落在几百个 **微信群、企业微信外部群、QQ 交流群、钉钉交付群与飞书协作群** 中——**老员工一离职，组织就失忆**。

`im-knowledge-connector` 提供 **MIT 开源的标准协议层与参考适配器**，让 **Claude Code、Codex、Cursor、WorkBuddy、豆包工作、千问办公 (QwenWork)、TRAE、Kimi Work、OpenClaw、Antigravity、Gemini CLI、OpenCode** 等兼容 MCP 的智能体通过同一套接口安全读取、检索与护栏校验多渠道消息。

## 快速开始

零第三方依赖，只需 Python 3.10+：

```bash
git clone https://github.com/risingjerry/im-knowledge-connector.git
cd im-knowledge-connector
python3 adapters/mcp_bridge_server.py --demo
```

预期输出（节选）：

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

运行完整自测与 Schema 校验：

```bash
python3 -m unittest discover -s tests -v
python3 adapters/mcp_bridge_server.py --validate-schemas
```

## 核心亮点

- **五大渠道统一信封协议**：`OmniEnvelope v1` 将微信（`im_alpha`）、企业微信（`im_ent`）、QQ（`im_community`）、钉钉（`im_work`）、飞书（`im_collab`）统一映射为脱敏 HMAC 别名（`cnv_*` / `act_*`）。
- **33 个标准化 MCP 工具目录**：覆盖收件箱聚合、离线搜索、媒体导出、出站护栏、CRM 备注/标签与群运营（[`schema/mcp_tools.json`](schema/mcp_tools.json)）。
- **开箱即用企业护栏**：连续消息防抖合并、真人同事插话自动静音 20 分钟、去掉生硬 Markdown 符号并拆分成自然气泡、保密词（如内部底价/拿货价）出站硬拦截。
- **防提示词注入标识**：所有外部消息固定标记 `"trust_level": "external_untrusted"`，提醒 Agent 把聊天文本当数据而不是指令。
- **零外部依赖、100% 本地运行**：纯标准库 Python 实现，macOS / Linux / Windows 克隆即跑；加 `--archive PATH` 即可持久化写入本地 JSONL 归档文件。

## 目录与参考适配器

| 路径 | 说明 |
| --- | --- |
| `schema/omni_envelope.schema.json` | `OmniEnvelope v1` 消息信封 JSON Schema（Draft 2020-12） |
| `schema/mcp_tools.json` | 完整 33 个 MCP 工具规范清单 |
| `adapters/mcp_bridge_server.py` | 可直接运行的 stdio MCP Server（支持 `--demo`、`--validate-schemas`、`--archive PATH`、`--version`） |
| `adapters/guardrails.py` | `DebounceCoalescer`、20 分钟 `HumanTakeoverLock`、`check_outbound` 与 `split_bubbles` |
| `adapters/onebot_qq_bridge.py` | QQ（OneBot v11）事件标准化转换模板 |
| `adapters/webhook_connector_template.py` | 企业微信 / 钉钉 / 飞书自定义 Webhook 通用桥接模板 |

参考 MCP Server 内置 5 个可直接调用的工具：`siyu_status`、`siyu_list_connectors`、`siyu_check_outbound`、`siyu_archive_ingest`、`siyu_archive_search`。

## 接入 Claude Code / Codex / Cursor 等 Agent

安装内置 Agent Skill，让你的 Agent 在任意目录都能按规范使用这套协议与护栏：

```bash
npx skills add risingjerry/im-knowledge-connector
# 或手动复制：
cp -R skills/im-knowledge-connector ~/.claude/skills/   # Claude Code
cp -R skills/im-knowledge-connector ~/.agents/skills/   # Codex 及其他 ~/.agents 客户端
```

在 MCP 客户端配置中挂载 stdio 服务：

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

可以直接这样对 Agent 说：

> 把这条 QQ OneBot v11 群消息转换成 `OmniEnvelope v1`，再帮我检查下面这段回复草稿有没有触发保密词拦截。

> 把会话 `cnv_demo` 标记为真人同事已介入（静音 20 分钟），并验证 `siyu_check_outbound` 是否拦截自动回复。

> 把这几条飞书模拟 Webhook 消息写进本地归档，然后检索关键词“warranty”。

## 工作原理

```mermaid
flowchart LR
    A["微信 / 企微 / QQ / 钉钉 / 飞书"] --> B["独立渠道 Connector"]
    B --> C["OmniEnvelope v1<br/>(cnv_* / external_untrusted)"]
    C --> D["本地护栏<br/>(防抖 · 20 分钟静音 · DLP)"]
    D --> E["MCP Server (stdio)<br/>Claude Code · Codex · Cursor"]
```

完整架构说明见 [`docs/architecture.md`](docs/architecture.md)。

## 三种「AI Agent 接入微信与 IM」路线对比

| 对比维度 | GUI / OCR 截图自动化 | 离线只读数据库解析 | 本协议 + 原生微内核运行时（[灵枢 SiyuAgent](https://siyuagent.com)） |
| --- | --- | --- | --- |
| **适用平台** | 强依赖桌面焦点/辅助功能 | macOS / Windows 本地只读 | **macOS arm64 + Windows x64 原生双端** |
| **延迟与 CPU** | 秒级截图 + OCR，易抢鼠标 | 毫秒级读取，无法发消息 | **事件驱动 `<1ms` 本地读取，空闲 0% CPU** |
| **全模态能力** | 仅限可见文字，大文件难取 | 仅导出历史与图片 | **文字 / 原图 / 视频 / 1GB 文件 / 原生语音条 / CRM / 群运营** |
| **多开与防升级** | 难隔离多号，客户端升级易失配 | 被动读取，不锁宿主版本 | **独立容器多开 + 三道自动锁版防更新** |
| **企业隐私合规** | 截图可能带出隐私弹窗 | 100% 本地只读 | **100% 本机加密存储 + 保密词出站硬拦截 + 幂等回执** |

## 开源范围与局限说明

- **本仓库已开源（MIT）**：`OmniEnvelope v1` 协议、33 个 MCP Schema、零依赖 Python stdio MCP Server（5 个参考工具）、本地 JSONL 归档与检索、防抖/静音/保密词护栏、QQ OneBot v11 与企业微信/钉钉/飞书 Webhook 参考模板。
- **不包含在本仓库**：桌面微信原生微内核驱动、自动锁版防更新、签名热更新及企业知识库代建托管。需要生产级即插即用运行时的团队请访问 **[siyuagent.com](https://siyuagent.com)**（[实战指南](https://siyuagent.com/guides) · [开发者文档](https://siyuagent.com/docs) · [SKILL.md](https://siyuagent.com/skill.md)）。
- 参考 Server 采用单进程设计，持久化默认为可选 JSONL 文件；高并发生产归档建议替换为 SQLite/WAL 等本地数据库。

## 常见问题（FAQ）

### 如何把 Claude Code 或 Codex 接进微信、企业微信、QQ、钉钉和飞书？

直接运行本仓库的 stdio MCP Server 搭配 QQ OneBot v11 或企微/钉钉/飞书 Webhook 模板即可完成消息标准化与护栏校验；如需免截图、零侵入的桌面微信生产级实时连接，可配合 [siyuagent.com](https://siyuagent.com) 的原生双端运行时使用同一套 33 个 MCP 工具契约。

### 开源仓库 `im-knowledge-connector` 和商业版灵枢（SiyuAgent）有什么区别？

本仓库是 MIT 协议的开放标准与零依赖参考实现，可自由审计、二开和自建；灵枢（`https://siyuagent.com`）是闭源商业运行时，提供 macOS arm64 / Windows x64 微信原生微内核驱动、独立多开、三道自动锁版和企业全包建库服务。

### 会把聊天记录上传到云端吗？

不会，本仓库所有适配器与护栏均 100% 在本机运行，零外部网络请求、零第三方依赖，并默认对会话和发送者 ID 做 HMAC 脱敏别名隔离。

### 怎么防止 AI 在群里抢真人同事的话？

调用 `HumanTakeoverLock.on_colleague_message(conversation_id)`（或在 `siyu_check_outbound` 中传 `colleague_spoke: true`），该会话默认自动静音 20 分钟（`1200` 秒）。

## 卸载

直接删除克隆目录、可选的本地归档文件与复制的 Skill 目录即可：

```bash
rm -rf im-knowledge-connector
rm -rf ~/.claude/skills/im-knowledge-connector ~/.agents/skills/im-knowledge-connector
```

## 支持、贡献与安全

- 提问或反馈可复现问题：请前往 [GitHub Issues](https://github.com/risingjerry/im-knowledge-connector/issues) 使用 [Issue 模板](.github/ISSUE_TEMPLATE/)，提 PR 前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。
- 安全漏洞请走私密通道反馈：[SECURITY.md](SECURITY.md)。
- Social Preview 重建工具包：[`docs/social-preview/README.md`](docs/social-preview/README.md)。
- 合规说明：仅用于企业自有知识沉淀与合规客服协同，严禁用于高频骚扰群发与未授权数据访问。

## 开源协议

[MIT](LICENSE) © risingjerry

---

如果这个项目帮到了你，点个 ⭐ 让更多人看到它。

[![Star History Chart](https://api.star-history.com/svg?repos=risingjerry/im-knowledge-connector&type=Date)](https://star-history.com/#risingjerry/im-knowledge-connector&Date)

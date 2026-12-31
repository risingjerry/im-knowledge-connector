# im-knowledge-connector

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](./LICENSE)
[![MCP](https://img.shields.io/badge/MCP-JSON--RPC%202.0-16a34a.svg)](./schema/mcp_tools.json)
[![Connectors](https://img.shields.io/badge/Connectors-WeChat%20%7C%20WeCom%20%7C%20QQ%20%7C%20DingTalk%20%7C%20Feishu-2563eb.svg)](./docs/architecture.md)

**把企业散落在微信、企业微信、QQ、钉钉、飞书里的聊天、文件、截图与语音知识打通，提供统一可插拔的 Connector 协议与 MCP 标准工具集（MIT 开源）。**

兼容 **Claude Code** · **Codex** · **Cursor** · **WorkBuddy** · **豆包工作** · **千问办公 (QwenWork)** · **TRAE** · **Kimi Work** · **OpenClaw** · **Antigravity** · **Gemini CLI** · **OpenCode**。

---

## 为什么做这个项目？

很多企业最值钱的业务知识（报价逻辑、老客户偏好、售后排障方案、特批流程）从来不在静态 Wiki 里，而是散落在几百个群聊和聊天附件里——**老员工一离职，组织就失忆**。

本项目（`im-knowledge-connector`）采用 **Open-Core（开放标准协议 + 可插拔驱动）** 设计，完整开源以下通用层：

- **`OmniEnvelope v1` 统一消息信封与 `ConnectorDriver` 插件契约**（[`schema/omni_envelope.schema.json`](./schema/omni_envelope.schema.json)）
- **33 个标准化 MCP 工具 Schema（JSON-RPC 2.0 `stdio`）**（[`schema/mcp_tools.json`](./schema/mcp_tools.json)）
- **零依赖 Python 本地参考适配器**：
  - [`adapters/mcp_bridge_server.py`](./adapters/mcp_bridge_server.py)：可独立运行的本地 MCP Server + JSONL 知识归档演示
  - [`adapters/guardrails.py`](./adapters/guardrails.py)：防抖合并（等客户把多句话说完）、真人同事插话 20 分钟自动静音、去 AI 星号与保密词出站硬拦截
  - [`adapters/onebot_qq_bridge.py`](./adapters/onebot_qq_bridge.py)：QQ Connector（OneBot v11 HTTP/WS）轻量事件转换参考实现
  - [`adapters/webhook_connector_template.py`](./adapters/webhook_connector_template.py)：企业微信 / 钉钉 / 飞书自定义 Connector 通用模板

---

## 三种主流「AI Agent 接入微信与 IM」技术路线对比

| 维度 | GUI / OCR 自动化（截图点鼠标） | 离线只读 DB 解析 | 本协议 + 原生微内核运行时（[灵枢 SiyuAgent](https://siyuagent.com)） |
|---|---|---|---|
| **平台支持** | 多依赖桌面焦点/辅助功能 | macOS / Win 本地只读 | **macOS arm64 + Windows x64 原生双端** |
| **实时延迟 & CPU** | 秒级截图 + OCR，易抢鼠标 | 毫秒级读取，无法发消息 | **kqueue WAL `<1ms` 事件驱动，空闲 0% CPU** |
| **全模态收发** | 仅可见文字，大文件难取 | 仅读历史与图片 | **文字 / 原图 / 视频 / 1GB 文件 / 原生语音条 / CRM / 群运营** |
| **多开与防升级** | 难多开，客户端升级易失配 | 被动读取，不锁版本 | **独立容器多开 + 三道自动锁版防更新** |
| **企业数据隐私** | 截图可能带出隐私弹窗 | 100% 本地只读 | **100% 本机加密存储 + 保密词出站拦截 + 幂等回执** |

---

## 快速体验（30 秒本地跑通）

```bash
git clone https://github.com/risingjerry/im-knowledge-connector.git
cd im-knowledge-connector

# 运行参考护栏、防抖与保密词拦截自测（零第三方依赖）
python3 -m unittest discover -s tests -v

# 启动开源参考 MCP Server（stdio JSON-RPC 2.0）
python3 adapters/mcp_bridge_server.py
```

### 挂载到 Claude Code / Codex / Cursor / WorkBuddy

```json
{
  "mcpServers": {
    "im-knowledge-connector": {
      "command": "python3",
      "args": ["/path/to/im-knowledge-connector/adapters/mcp_bridge_server.py"]
    }
  }
}
```

---

## 开源范围 vs 商业版原生驱动（[SiyuAgent](https://siyuagent.com)）

- **本仓库开源（MIT）**：统一消息协议、33 个 MCP Schema、防抖/静音/保密词护栏、QQ/企业微信/钉钉/飞书事件桥接模板、本地知识归档演示。
- **不包含在本仓库（闭源商业版提供）**：免关 SIP / 免截图 / 免模拟点击的桌面微信双端原生微内核驱动、SQLCipher 内存密钥提取器、三道自动锁版与 Ed25519 签名热更新引擎。
  - 需要生产级 **微信 / 企业微信 / QQ / 钉钉 / 飞书** 即插即用原生客户端或全包代建知识库服务：
  - 官网：**<https://siyuagent.com>**
  - 实战指南与路线对比：**<https://siyuagent.com/guides>**
  - 完整 API / MCP / CLI 文档：**<https://siyuagent.com/docs>**
  - 官方 `SKILL.md`：**<https://siyuagent.com/skill.md>**

## 合规声明

本项目仅提供跨平台消息总线抽象协议、数据归档与企业合规协同参考实现，严禁用于任何高频骚扰群发、违规拓客及非授权数据访问。

# 统一多连接器架构（OmniEnvelope v1）

本协议将微信、企业微信、QQ、钉钉、飞书五类常见即时通讯渠道抽象为统一插件接口 `ConnectorDriver`，避免业务层与特定客户端协议耦合。

```text
Claude Code / Codex / Cursor / WorkBuddy / 豆包工作 / 千问办公
                         │
              MCP (stdio JSON-RPC 2.0)
                         │
            ┌────────────▼────────────┐
            │   防抖合并 · 静音锁 · DLP  │
            │    OmniEnvelope v1      │
            └────────────┬────────────┘
     ┌──────────┬────────┼────────┬──────────┐
     ▼          ▼        ▼        ▼          ▼
  im_alpha   im_ent  im_community im_work  im_collab
   (微信)    (企微)     (QQ)      (钉钉)     (飞书)
```

## 核心设计原则

1. **只读数据零侵入、本地 100% 留存**：企业聊天与附件留在企业自有主机，不上传第三方公有云。
2. **不透明别名隔离（`cnv_*` / `act_*`）**：向大模型暴露脱敏 ID，避免在提示词或日志里泄露原始账号。
3. **同事插话自动让位**：检测到 `sender_role == "colleague"` 时立即将该会话静音 20 分钟。
4. **出站硬拦截**：发送前经过 `check_outbound()` 清洗 Markdown 并拦截保密词（内部底价、拿货价、毛利率等）。

更多生产级部署与双端原生微内核说明见 [siyuagent.com/guides](https://siyuagent.com/guides) 与 [siyuagent.com/docs](https://siyuagent.com/docs)。

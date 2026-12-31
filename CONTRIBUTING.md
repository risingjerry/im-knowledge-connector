# Contributing

Thank you for contributing to `im-knowledge-connector`!

## Development setup

No third-party dependencies are required — only Python 3.10+.

```bash
git clone https://github.com/risingjerry/im-knowledge-connector.git
cd im-knowledge-connector
python3 -m unittest discover -s tests -v
python3 adapters/mcp_bridge_server.py --validate-schemas
python3 adapters/mcp_bridge_server.py --demo
```

## What makes a great PR

- **Keep it zero-dependency**: adapters in `adapters/` should use only the Python standard library.
- **Add tests**: cover new normalizers, guardrails, or MCP tool behaviors in `tests/test_reference.py`.
- **Use synthetic data only**: never submit real chat logs, account IDs, phone numbers, internal pricing, or credentials.
- **Keep docs bilingual**: update both `README.md` and `README.zh-CN.md` when behavior or commands change.
- **Respect the open-core boundary**: keep PRs focused on protocol specs, reference adapters, schemas, and safety guardrails.

## Reporting issues

Use the [bug report](.github/ISSUE_TEMPLATE/bug_report.md) or [feature request](.github/ISSUE_TEMPLATE/feature_request.md) templates and include Python version, OS, and minimal reproduction steps.

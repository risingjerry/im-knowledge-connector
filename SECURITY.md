# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| `0.1.x` / `main` | Yes |

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities (such as DLP bypasses, injection issues, or privacy leaks).

Report vulnerabilities privately via **GitHub Security Advisories** on this repository (`Security` tab → `Report a vulnerability`), including:

- Affected file or schema
- Minimal reproduction using synthetic data
- Impact assessment and suggested fix (if available)

## Security design notes

- All external IM content is tagged with `"trust_level": "external_untrusted"` so downstream LLM agents treat messages as data rather than instructions.
- `conversation_id` and `sender_id` are hashed into opaque aliases (`cnv_*`, `act_*`) in reference normalizers.
- Never commit real chat archives, API keys, or customer identifiers.

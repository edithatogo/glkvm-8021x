# Security Policy

## Reporting a Vulnerability

Please report vulnerabilities privately through GitHub Security Advisories for this repository instead of opening a public issue.

## Security Model

- **Credentials:** Resolved via `$KVM_PASSWORD`, macOS Keychain, or a `password_file` (refused if group/world-readable, i.e., mode & `0o077 != 0`). Never printed or logged.
- **Capability tiers:** Per-device `read`, `input`, and `power` permissions enforced at call time. Power/OOB actions (`wol`, `msd`) require explicit `confirm=true`.
- **Audit logging:** Redacted JSONL audit log (`0600`) records metadata only — never paste bodies, credentials, or printable keystrokes.
- **Prompt-injection boundary:** MCP instructions treat all captured screen text and pixels as untrusted data.

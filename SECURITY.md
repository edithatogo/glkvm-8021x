# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| `main` | Yes |
| `v1.0.x` | Yes |
| `< v1.0.0` | No |

## Reporting a Vulnerability

Please report security vulnerabilities privately via [GitHub Security Advisories](https://github.com/edithatogo/glkvm-8021x/security/advisories/new) rather than opening a public issue.

- **Acknowledgement:** Within 7 days of submission.
- **Triage & fix coordination:** We aim to provide a remediation plan or patch within 30 days for confirmed vulnerabilities.
- **Coordinated disclosure:** Please allow time for a fix and release before public disclosure.

## Security Model

- Credentials are stored only on the target KVM in `wpa_supplicant-8021x.conf` with mode `0600`.
- `setup.sh` disables terminal echo (`stty -echo` with an `INT`/`TERM`/`EXIT` restore trap) and does not print secrets to stdout/stderr.
- No telemetry, external network callbacks, or runtime third-party dependencies are used by the root 802.1X scripts.
- `harden.sh` is opt-in and leaves SSH password authentication enabled unless `/root/.ssh/authorized_keys` is non-empty.
- `ipkvm` enforces capability tiers, paste/rate limits, CapsLock guard, redacted audit logs, and a 4 MiB MCP frame cap.
- `agent-plane/agent-kvmd.py` enforces constant-time bearer auth on TCP, canonical `/tmp/` containment on `/screen?out=`, strict parameter allowlists, and percent-encoded `kvmd` queries.

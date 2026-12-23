# Security Policy

## Reporting a Vulnerability

Please report security issues privately through GitHub Security Advisories for this repository instead of opening a public issue.

## Security Model

- Credentials are stored only on the target KVM in `wpa_supplicant-8021x.conf` with mode `0600`.
- `setup.sh` disables terminal echo (`stty -echo` with an `INT`/`TERM`/`EXIT` restore trap) and does not print secrets to stdout/stderr.
- No telemetry, external network callbacks, or runtime third-party dependencies are used.
- `harden.sh` is opt-in and leaves SSH password authentication enabled unless `/root/.ssh/authorized_keys` is non-empty.

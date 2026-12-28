# Tier 1B — Pinned Upstream KVM Container Blueprint

This directory complements the fast Tier 1A protocol simulator (`testbed/docker-compose.yml`) with digest-pinned, non-root (`USER 65532:65532`), `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true` container definitions for all 6 KVM OS platforms.

## Pinned Upstream Sources

| Platform | Upstream Repo | Pinned Commit SHA | Base Image |
| --- | --- | --- | --- |
| GLKVM | `gl-inet/glkvm` (`agent-plane/`) | repo HEAD | `python:3.12-slim@sha256:df5f43...` |
| PiKVM | `pikvm/kvmd` | `19605c0b18d177980a92c3a55d82b2e64a68a0f9` | `python:3.12-slim@sha256:df5f43...` |
| JetKVM | `jetkvm/kvm` | `d2d243fe2c07fdb148ef665ff4ed6e732a522f82` | `golang:1.24-bookworm@sha256:1a6d44...` |
| NanoKVM | `sipeed/NanoKVM` | `432e8505082d8df0ab6effc385692e67c1bd7d35` | `golang:1.24-bookworm@sha256:1a6d44...` |
| TinyPilot | `tiny-pilot/tinypilot` | `75d8d96e6a6a6fe0cf660290b1caa48ce1d9fbee` | `python:3.12-slim@sha256:df5f43...` |
| BliKVM | `blikvm/blikvm` | `ea072ce7b0a366410c742e7e3cbd8442346ccf7f` | `python:3.12-slim@sha256:df5f43...` |

## Local Verification

```sh
colima start
docker compose -f testbed/upstream/docker-compose.upstream.yml build
```

Once full upstream daemons are running on `127.0.0.1:18081..18086`, verify with:

```sh
IPKVM_CONFORMANCE_URLS="pikvm=http://127.0.0.1:18081,glkvm=http://127.0.0.1:18082,blikvm=http://127.0.0.1:18083,jetkvm=http://127.0.0.1:18084,nanokvm=http://127.0.0.1:18085,tinypilot=http://127.0.0.1:18086" \
  cargo test --manifest-path ipkvm/Cargo.toml --test conformance
```

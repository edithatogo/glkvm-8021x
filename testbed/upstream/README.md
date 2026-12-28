# Tier 1B — Real Upstream KVM Container Blueprint

This directory complements the fast Tier 1A protocol simulator (`testbed/docker-compose.yml`) with hardened container definitions for running **real** upstream KVM code locally via `colima` / `limactl` / Docker.

## Included Now
- **`glkvm-agent`**: digest-pinned, non-root (`USER 65532:65532`), `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true` container bundling `agent-plane/agent-kvmd.py`, `agent-plane/agent-kvm`, and `agent-plane/kvm-mode-ctl`.

## Upstream Sources to Pin When Enabling Remaining 5 Services
| Platform | Upstream Repo | Build Target | Key Integration Check |
| --- | --- | --- | --- |
| GLKVM | `gl-inet/glkvm` | `agent-plane/` + `kvmd` | `/api/ws?stream=1` wake + `/api/streamer` + `agent-kvmd.py` |
| PiKVM | `pikvm/kvmd` + `pikvm/ustreamer` | Python `kvmd` + C `ustreamer` | `/api/streamer`, `/api/hid` CapsLock LED, `/api/msd` |
| JetKVM | `jetkvm/kvm` | Go control daemon | JSON-RPC status, HID, snapshot |
| NanoKVM | `sipeed/NanoKVM` | Go `server/` | `/api/auth/login` JWT, `/api/vm/info`, `/api/vm/screen`, `/api/storage/*` |
| TinyPilot | `tiny-pilot/tinypilot` | Python server + `ustreamer` | `/api/v1/screenshot`, `/api/v1/status`, `/api/v1/paste` |
| BliKVM | `blikvm/blikvm` | `kvmd`/REST service | `/api/streamer`, `/api/hid`, `X-KVMD-*` auth headers |

## Local Verification

```sh
colima start
docker compose -f testbed/upstream/docker-compose.upstream.yml build
```

After bringing up real upstream containers on `127.0.0.1:18081..18086`, run:

```sh
IPKVM_CONFORMANCE_URLS="pikvm=http://127.0.0.1:18081,glkvm=http://127.0.0.1:18082,blikvm=http://127.0.0.1:18083,jetkvm=http://127.0.0.1:18084,nanokvm=http://127.0.0.1:18085,tinypilot=http://127.0.0.1:18086" \
  cargo test --manifest-path ipkvm/Cargo.toml --test conformance
```

# Multi-KVM Container & VM Testbed

Two-layer virtualized testbed for testing `glkvm-8021x` and `ipkvm` across **PiKVM**, **GLKVM**, **BliKVM**, **JetKVM**, **NanoKVM**, and **TinyPilot** without touching physical hardware.

## Layer 1 — Fast Container Testbed (`docker-compose.yml`)

```sh
colima start   # on macOS
docker compose -f testbed/docker-compose.yml up -d --wait
```

| Service | Port | Protocol |
| --- | --- | --- |
| `pikvm` | `18081` | `kvmd` (`X-KVMD-User`/`X-KVMD-Passwd`) |
| `glkvm` | `18082` | `kvmd` (`X-KVMD-User`/`X-KVMD-Passwd`) |
| `blikvm` | `18083` | `kvmd` (`X-KVMD-User`/`X-KVMD-Passwd`) |
| `jetkvm` | `18084` | JSON-RPC 2.0 (`/jsonrpc`, `Bearer` auth) |
| `nanokvm` | `18085` | JWT (`/api/auth/login`) + `/api/vm/*` |
| `tinypilot` | `18086` | REST (`/api/v1/*`, `Bearer` auth) |

Optional 802.1X netns lab (`#8`):

```sh
docker compose -f testbed/docker-compose.yml --profile 8021x run --rm lab-8021x
```

## Layer 2 — Full-Kernel Virtual Hardware VM (`lima/kvm-lab.yaml`)

Provides `v4l2loopback` (`/dev/video0`), `dummy_hcd` + `libcomposite` USB gadget (`configfs`), `mac80211_hwsim` virtual Wi-Fi radios, `hostapd`, FreeRADIUS, `ffmpeg`, and `tc netem`.

```sh
limactl start --name=kvm-lab testbed/lima/kvm-lab.yaml
limactl shell kvm-lab sudo sh testbed/vm/setup_virtual_hw.sh
limactl shell kvm-lab sudo sh testbed/vm/run_8021x_hwsim.sh
```

# Tier 1B — Pinned Upstream KVM Contract Containers

This directory complements the fast Tier 1A protocol simulator (`testbed/docker-compose.yml`) with digest-pinned, non-root (`USER 65532:65532`), `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true` container definitions for all 6 KVM OS platforms.

- **`glkvm-agent`** installs pinned `aiohttp==3.14.5` and `pillow==13.0.0` and runs the full `agent-plane/` unit, parser-fuzz, and Unix-socket E2E test suite inside the container (runs on PRs via `.github/workflows/testbed-containers.yml` and weekly via `.github/workflows/testbed-upstream.yml`).
- **`pikvm`, `jetkvm`, `nanokvm`, `tinypilot`, `blikvm`** fetch the exact pinned upstream commit tarball over HTTPS, verify its SHA256 digest at build time, extract safely with `tarfile(..., filter="data")`, and run `verify_upstream_contracts.py` against the real upstream source tree to detect API/route drift.

## Pinned Upstream Sources

| Platform | Upstream Repo | Pinned Commit SHA | Tarball SHA256 | Base Image |
| --- | --- | --- | --- | --- |
| GLKVM local component | `edithatogo/glkvm-8021x` (`agent-plane/`) | exact checkout recorded by each run | local build context; not vendor firmware | `python:3.12-slim@sha256:df5f43...` |
| PiKVM | `pikvm/kvmd` | `19605c0b18d177980a92c3a55d82b2e64a68a0f9` | `4a0b87f3dde237d0...` | `python:3.12-slim@sha256:df5f43...` |
| JetKVM | `jetkvm/kvm` | `d2d243fe2c07fdb148ef665ff4ed6e732a522f82` | `e5a3056500059b99...` | `python:3.12-slim@sha256:df5f43...` |
| NanoKVM | `sipeed/NanoKVM` | `432e8505082d8df0ab6effc385692e67c1bd7d35` | `50137ad5f6e5433e...` | `python:3.12-slim@sha256:df5f43...` |
| TinyPilot | `tiny-pilot/tinypilot` | `75d8d96e6a6a6fe0cf660290b1caa48ce1d9fbee` | `123dba608521c994...` | `python:3.12-slim@sha256:df5f43...` |
| BliKVM | `blikvm/blikvm-web-server` | `cecede74ebe75239576c5eebf2eed7c4003a26fa` | `a38369849ee0f7d2...` | `python:3.12-slim@sha256:df5f43...` |

## Verification

```sh
python3 -m unittest discover -s testbed/upstream -v
docker compose -f testbed/upstream/docker-compose.upstream.yml run --build --rm glkvm-agent
for svc in pikvm jetkvm nanokvm tinypilot blikvm; do
  docker compose -f testbed/upstream/docker-compose.upstream.yml run --build --rm "$svc"
done
```

## Observed scope and receipts — 29 December 2026

See [the original hosted evidence reconciliation](../../conductor/tracks/maturity_alignment_20261229/q03-upstream-receipts-20261229.md). The historical five source-contract inspections passed; the local component container is not vendor firmware. The reviewed checker differs from the historical executed blob. Vendor-runtime and physical qualification are separate and remain open.

Reconciliation at `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a` confirmed that
all five pinned upstream commits still resolve and that the Dockerfile blobs,
commit pins and complete tarball digests match the
[compatibility register](../../conductor/tracks/maturity_alignment_20261229/qualification-evidence-20261229.json).
This was a source-identity check and a reread of the original hosted logs;
it did not redownload the tarballs, rerun the containers or establish new
vendor-runtime or device evidence.

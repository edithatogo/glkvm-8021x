# Spec: Beyond-Frontier Cross-Device Benchmarking, Fault Matrices & Telemetry

## Linked GitHub Items
- Umbrella Issue [#12](https://github.com/edithatogo/glkvm-8021x/issues/12) — coordination + default-off syslog / OpenTelemetry (OTLP) hooks
- Sub-issue [#13](https://github.com/edithatogo/glkvm-8021x/issues/13) — hardware ground-truth glass-to-glass latency breakdowns (`capture_ms`, `encode_ms`, `transport_ms`, `decode_ms`, `hid_return_ms`, `total_ms`)
- Sub-issue [#14](https://github.com/edithatogo/glkvm-8021x/issues/14) — adverse `tc`/netem & 802.1X fault matrices under load (reuses [#8](https://github.com/edithatogo/glkvm-8021x/issues/8) harness)
- Sub-issue [#15](https://github.com/edithatogo/glkvm-8021x/issues/15) — tail-latency (`p50`–`p99.9`), thermal soak, and RSS/FD drift detection
- Sub-issue [#16](https://github.com/edithatogo/glkvm-8021x/issues/16) — standardized scene corpus comparing GL.iNet Comet, PiKVM, and NanoKVM on pinned firmware
- Sub-issue [#17](https://github.com/edithatogo/glkvm-8021x/issues/17) — zero-lockout chaos testing & MTTR measurement behind `--allow-chaos` (tests rollback/watchdog from [#9](https://github.com/edithatogo/glkvm-8021x/issues/9))

## Acceptance Criteria
- Mock/CI modes execute deterministically with zero hardware required.
- Live hardware/chaos runs stay opt-in behind explicit flags with guaranteed teardown to `human` mode.
- Published cross-device baselines under `bench/baselines/` include `device`, `firmware_version`, `codec`, `resolution`, and `network_mode` and pass the fail-closed privacy check.
- Optional syslog / OTLP hooks default to off with zero overhead when disabled.

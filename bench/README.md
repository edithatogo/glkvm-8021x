# IP-KVM Efficiency Benchmark (`bench/`)

Standalone stdlib-only Python benchmark comparing non-agentic IP-KVM operation against each agentic layer (`ipkvm` raw API, vision/OCR/diff helpers, and on-device `agent-plane` modes).

## Usage

```sh
# Deterministic mock run (CI-safe, no hardware required)
python3 bench/run_bench.py --tier all --device mock --mock --out /tmp/bench-mock-out

# Live Tier A mode sweep & capture benchmark on a designated test KVM
python3 bench/run_bench.py --tier a --device <device-id> --ssh-alias <ssh-alias> \
  --trials 20 --warmup 3 --export-baseline rm1v2-tier-a
```

## Outputs
- Raw runs: `bench/results/<YYYYMMDD-HHMMSS>/` (`report.json`, `summary.csv`, `report.md`, gitignored).
- Sanitized baselines: `bench/baselines/<name>.json` and `<name>.md` (IPv4/IPv6, `.ts.net` hostnames, `user@host`, and local home paths stripped; fail-closed privacy check before write).

## Safety
- Tier A always reverts to `human` mode via `try/finally` and `SIGINT`/`SIGTERM` handlers.
- Live Tier B requires explicit `--allow-hid`.

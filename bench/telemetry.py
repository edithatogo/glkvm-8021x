"""Parsers for Linux /proc and thermal zone telemetry snapshots."""

from __future__ import annotations


def parse_proc_stat(raw: str) -> tuple[int, int]:
    """Return (total_jiffies, idle_jiffies) from the aggregate `cpu ` line."""
    for line in raw.splitlines():
        if line.startswith("cpu "):
            parts = line.split()[1:]
            vals = [int(p) for p in parts]
            total = sum(vals)
            idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
            return total, idle
    raise ValueError("missing aggregate cpu line in /proc/stat")


def compute_cpu_pct(before: tuple[int, int], after: tuple[int, int]) -> float:
    total_delta = after[0] - before[0]
    idle_delta = after[1] - before[1]
    if total_delta <= 0:
        return 0.0
    busy = max(0, total_delta - idle_delta)
    return round((busy / float(total_delta)) * 100.0, 2)


def parse_loadavg(raw: str) -> dict[str, float]:
    parts = raw.strip().split()
    if len(parts) < 3:
        raise ValueError("invalid /proc/loadavg format")
    return {
        "load_1m": float(parts[0]),
        "load_5m": float(parts[1]),
        "load_15m": float(parts[2]),
    }


def parse_meminfo(raw: str) -> dict[str, float]:
    vals_kb: dict[str, int] = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        key, rest = line.split(":", 1)
        tokens = rest.strip().split()
        if tokens:
            try:
                vals_kb[key.strip()] = int(tokens[0])
            except ValueError:
                continue
    total_kb = vals_kb.get("MemTotal", 0)
    avail_kb = vals_kb.get("MemAvailable", vals_kb.get("MemFree", 0))
    used_kb = max(0, total_kb - avail_kb)
    return {
        "mem_total_mib": round(total_kb / 1024.0, 2),
        "mem_available_mib": round(avail_kb / 1024.0, 2),
        "mem_used_mib": round(used_kb / 1024.0, 2),
    }


def parse_thermal_mc(raw: str) -> float | None:
    text = raw.strip()
    if not text:
        return None
    try:
        return round(int(text) / 1000.0, 2)
    except ValueError:
        return None

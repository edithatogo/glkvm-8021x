"""JSON, CSV, Markdown reporting and fail-closed privacy sanitization for baselines."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

_IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_IPV6_RE = re.compile(
    r"\b(?:[0-9a-fA-F]{1,4}:){1,7}[0-9a-fA-F]{1,4}\b"
    r"|\b(?:[0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{0,4}\b"
    r"|\b::[0-9a-fA-F]{1,4}(?::[0-9a-fA-F]{1,4}){0,5}\b"
)
_TS_HOST_RE = re.compile(r"\b[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.ts\.net\b")
_USER_HOST_RE = re.compile(r"\b[a-zA-Z0-9._-]+@[a-zA-Z0-9._-]+\b")
_LOCAL_PATH_RE = re.compile(r"/(?:Users|home)/[^\s\"',)]+")
_MAC_RE = re.compile(r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b")
_SSID_RE = re.compile(r'(?i)\b(ssid)\s*[:=]\s*(?:"[^"]*"|\x27[^\x27]*\x27|[^\s,;]+)')
_CERT_CN_RE = re.compile(r'(?i)\b(CN)\s*=\s*([^\s,;/"\x27]+)')

_PRIVACY_CHECKS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ipv4", _IPV4_RE),
    ("ipv6", _IPV6_RE),
    ("ts_net_hostname", _TS_HOST_RE),
    ("user_host", _USER_HOST_RE),
    ("local_home_path", _LOCAL_PATH_RE),
    ("mac_address", _MAC_RE),
    ("wifi_ssid", re.compile(r"(?i)\bssid\s*[:=]\s*(?!<ssid>)[^\s,;]+")),
    ("cert_cn", re.compile(r'(?i)\bCN\s*=\s*(?!<cn>)[^\s,;/"\x27]+')),
)


def sanitize_text(text: str) -> str:
    out = _TS_HOST_RE.sub("<host>", text)
    out = _USER_HOST_RE.sub("<user>@<host>", out)
    out = _LOCAL_PATH_RE.sub("<local-path>", out)
    out = _MAC_RE.sub("<mac>", out)
    out = _SSID_RE.sub(r"\1=<ssid>", out)
    out = _CERT_CN_RE.sub(r"\1=<cn>", out)
    out = _IPV4_RE.sub("<ip>", out)
    out = _IPV6_RE.sub("<ip6>", out)
    return out


def sanitize_obj(obj: Any) -> Any:
    if isinstance(obj, str):
        return sanitize_text(obj)
    if isinstance(obj, list):
        return [sanitize_obj(v) for v in obj]
    if isinstance(obj, dict):
        return {str(k): sanitize_obj(v) for k, v in obj.items()}
    return obj


def assert_no_privacy_leaks(text: str) -> None:
    for label, pattern in _PRIVACY_CHECKS:
        if pattern.search(text):
            raise ValueError(f"privacy sanitizer rejected output matching {label}")


def _fmt_num(val: Any) -> str:
    if val is None:
        return "n/a"
    if isinstance(val, float):
        return f"{val:.2f}"
    return str(val)


def render_markdown(data: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# IP-KVM Efficiency Benchmark ({data.get('device_profile', 'target-kvm')})",
        "",
    ]
    tier_a = data.get("tier_a")
    if tier_a:
        lines.extend(["## Tier A — Mode & Capture Micro-Benchmark", ""])
        modes = tier_a.get("modes", {})
        if modes:
            lines.extend(
                [
                    "| Mode | CPU % | Mem Avail (MiB) | Load 1m | Temp (°C) |",
                    "| --- | ---: | ---: | ---: | ---: |",
                ]
            )
            for mode_name, tel in modes.items():
                lines.append(
                    f"| `{mode_name}` | {_fmt_num(tel.get('cpu_pct'))} | "
                    f"{_fmt_num(tel.get('mem_available_mib'))} | "
                    f"{_fmt_num(tel.get('load_1m'))} | {_fmt_num(tel.get('temp_c'))} |"
                )
            lines.append("")
        delta = tier_a.get("soc_delta_agent_vs_human")
        if delta:
            lines.append(
                f"**Agent vs Human headroom:** CPU saved `{_fmt_num(delta.get('cpu_pct_saved'))}%`,"
                f" RAM reclaimed `{_fmt_num(delta.get('mem_mib_reclaimed'))} MiB`, "
                f"Load 1m delta `{_fmt_num(delta.get('load_1m_delta'))}`, "
                f"Temp delta `{_fmt_num(delta.get('temp_c_delta'))} °C`."
            )
            lines.append("")
        captures = tier_a.get("captures", [])
        if captures:
            lines.extend(
                [
                    "| Method | Mode | Status | p50 (ms) | p95 (ms) | Mean (ms)"
                    " | Bytes/call | Est. Tokens |",
                    "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for cap in captures:
                lat = cap.get("latency", {})
                lines.append(
                    f"| `{cap.get('method')}` | `{cap.get('mode')}` | {cap.get('status')} | "
                    f"{_fmt_num(lat.get('p50_ms'))} | {_fmt_num(lat.get('p95_ms'))} | "
                    f"{_fmt_num(lat.get('mean_ms'))} | {_fmt_num(cap.get('bytes_mean'))} | "
                    f"{_fmt_num(cap.get('tokens_mean'))} |"
                )
            lines.append("")

    tier_b = data.get("tier_b")
    if tier_b:
        lines.extend(["## Tier B — Controlled 5-Step UI Task", ""])
        lines.extend(
            [
                "| Profile | Status | Wall (s) | Success/Total | EAM | KB/Action | Tokens/Action |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for prof in tier_b.get("profiles", []):
            eff = prof.get("efficiency", {})
            lines.append(
                f"| `{prof.get('name')}` | {prof.get('status')} | "
                f"{_fmt_num(prof.get('total_wall_seconds'))} | "
                f"{prof.get('successful_steps')}/{prof.get('total_steps')} | "
                f"{_fmt_num(eff.get('eam'))} | {_fmt_num(eff.get('kb_per_action'))} | "
                f"{_fmt_num(eff.get('tokens_per_action'))} |"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_reports(data: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (out_dir / "report.md").write_text(render_markdown(data), encoding="utf-8")

    csv_path = out_dir / "summary.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["tier", "name", "mode", "status", "p50_ms", "p95_ms", "bytes", "tokens"])
        tier_a = data.get("tier_a") or {}
        for cap in tier_a.get("captures", []):
            lat = cap.get("latency", {})
            writer.writerow(
                [
                    "tier_a",
                    cap.get("method", ""),
                    cap.get("mode", ""),
                    cap.get("status", ""),
                    lat.get("p50_ms", ""),
                    lat.get("p95_ms", ""),
                    cap.get("bytes_mean", ""),
                    cap.get("tokens_mean", ""),
                ]
            )
        tier_b = data.get("tier_b") or {}
        for prof in tier_b.get("profiles", []):
            eff = prof.get("efficiency", {})
            writer.writerow(
                [
                    "tier_b",
                    prof.get("name", ""),
                    prof.get("mode", ""),
                    prof.get("status", ""),
                    "",
                    "",
                    eff.get("kb_per_action", ""),
                    eff.get("tokens_per_action", ""),
                ]
            )


def export_baseline(data: dict[str, Any], baselines_dir: Path, name: str) -> tuple[Path, Path]:
    clean_data = sanitize_obj(data)
    json_text = json.dumps(clean_data, indent=2) + "\n"
    md_text = sanitize_text(render_markdown(clean_data))
    assert_no_privacy_leaks(json_text)
    assert_no_privacy_leaks(md_text)

    baselines_dir.mkdir(parents=True, exist_ok=True)
    json_path = baselines_dir / f"{name}.json"
    md_path = baselines_dir / f"{name}.md"
    json_path.write_text(json_text, encoding="utf-8")
    md_path.write_text(md_text, encoding="utf-8")
    return json_path, md_path

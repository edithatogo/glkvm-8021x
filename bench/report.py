"""JSON, CSV, Markdown reporting and fail-closed privacy sanitization for baselines."""

from __future__ import annotations

import csv
import json
import re
from typing import TYPE_CHECKING, Any

from bench.measurement_evidence import analyze_observations, capture_view, task_view
from bench.recovery_evidence import classify_recovery

if TYPE_CHECKING:
    from pathlib import Path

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
    return _IPV6_RE.sub("<ip6>", out)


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


def _observation_markdown(dataset: dict[str, Any]) -> list[str]:
    analysis = analyze_observations(dataset)
    lines = [
        "## Offline observation assessment",
        "",
        f"- Declared evidence class: `{analysis['evidence_class']}`.",
        f"- Canonical input SHA-256: `{analysis['input_canonical_sha256']}`.",
        "- Sampling-unit and provenance declarations are not independently verified.",
        "- Intervals describe sampling uncertainty conditional on the declared design;",
        "  they do not include calibration error or establish comparisons between conditions.",
        "- Declared measurement uncertainty: "
        f"{_fmt_num(analysis['measurement_uncertainty_ms'])} ms.",
        "- Physical and comparative performance qualification: held.",
        "",
        "| Condition | Listed | Attempted | Observed | Missing | Observed units |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    lines.extend(
        f"| `{group['condition_id']}` | {group['listed_count']} | "
        f"{group['attempted_count']} | {group['observed_count']} | "
        f"{group['missing_count']} | {group['observed_unit_count']} |"
        for group in analysis["conditions"]
    )
    lines.extend(
        [
            "",
            "| Condition | Median of unit medians (ms) | Conditional 95% interval (ms) |"
            " Coverage lower bound | Withheld reason |",
            "| --- | ---: | --- | --- | --- |",
        ]
    )
    for group in analysis["conditions"]:
        interval = group["median_ci95_ms"]
        interval_text = "n/a" if interval is None else "–".join(_fmt_num(x) for x in interval)
        coverage = group["ci_coverage_lower_bound"]
        coverage_text = "n/a" if coverage is None else f"{coverage * 100:.2f}%"
        lines.append(
            f"| `{group['condition_id']}` | {_fmt_num(group['median_of_unit_medians_ms'])} | "
            f"{interval_text} | {coverage_text} | {group['ci_withheld_reason'] or 'none'} |"
        )
    lines.append("")
    for group in analysis["conditions"]:
        if group["missing_reason_counts"]:
            reasons = ", ".join(
                f"{key}: {value}" for key, value in group["missing_reason_counts"].items()
            )
            lines.extend([f"Missing reasons for `{group['condition_id']}`: {reasons}.", ""])
    return lines


def render_markdown(data: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# IP-KVM Efficiency Benchmark ({data.get('device_profile', 'target-kvm')})",
        "",
    ]
    if "benchmark_observations" in data:
        lines.extend(_observation_markdown(data["benchmark_observations"]))
    legacy_sections = [
        data.get(key)
        for key in (
            "tier_a",
            "tier_b",
            "glass_to_glass",
            "fault_matrix",
            "soak",
            "chaos",
            "layered",
            "sota_eval",
        )
    ]
    if any(legacy_sections):
        synthetic = any(
            isinstance(section, dict)
            and (section.get("mock") is True or section.get("source") in ("mock", "synthetic"))
            for section in [data, *legacy_sections]
        )
        evidence = "synthetic data present; unverified" if synthetic else "unverified"
        lines.extend(
            [
                "## Legacy evidence scope",
                "",
                f"- Declared evidence class: `{evidence}`.",
                f"- **Declared source:** `{data.get('source', 'unverified')}`",
                "- Physical performance qualification: not established by legacy summaries.",
                "- Legacy summaries do not establish a qualified comparative ranking.",
                "- Sample counts are reported counts, not independent replications.",
                "- Raw observations and inferential uncertainty are not established.",
                "",
            ]
        )
    tier_a = data.get("tier_a")
    if tier_a:
        lines.extend(["## Tier A — Mode & Capture Micro-Benchmark", ""])
        recovery = classify_recovery(tier_a)
        lines.extend(
            [
                f"**Recovery observation:** `{recovery}`.",
                "**Physical recovery qualification:** not established by this report.",
                "",
            ]
        )
        if tier_a.get("captures"):
            lines.extend(["### Pareto Summary (No Composite Weighting)", ""])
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
                    "| Method | Mode | Status | Evidence | n | p50 (ms) | p95 (ms) | Mean (ms)"
                    " | Bytes/call | Est. Tokens |",
                    "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for cap in captures:
                view = capture_view(cap)
                lat = view["latency"]
                lines.append(
                    f"| `{cap.get('method')}` | `{cap.get('mode')}` | {cap.get('status')} | "
                    f"{view['measurement_status']} | {_fmt_num(view['sample_count'])} | "
                    f"{_fmt_num(lat.get('p50_ms'))} | {_fmt_num(lat.get('p95_ms'))} | "
                    f"{_fmt_num(lat.get('mean_ms'))} | {_fmt_num(view['bytes_mean'])} | "
                    f"{_fmt_num(view['tokens_mean'])} |"
                )
            lines.append("")

    tier_b = data.get("tier_b")
    if tier_b:
        lines.extend(["## Tier B — Controlled 5-Step UI Task", ""])
        lines.extend(
            [
                "| Profile | Status | Wall (s) | Success/Total | EAM | KiB/Action"
                " | Tokens/Action |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for prof in tier_b.get("profiles", []):
            view = task_view(prof)
            eff = view["efficiency"]
            lines.append(
                f"| `{prof.get('name')}` | {prof.get('status')} | "
                f"{_fmt_num(view['total_wall_seconds'])} | "
                f"{_fmt_num(view['successful_steps'])}/{_fmt_num(view['total_steps'])} | "
                f"{_fmt_num(eff.get('eam'))} | {_fmt_num(eff.get('kb_per_action'))} | "
                f"{_fmt_num(eff.get('tokens_per_action'))} |"
            )
        lines.append("")

    meta = data.get("baseline_metadata")
    if meta:
        lines.extend(
            [
                "## Baseline Metadata",
                "",
                "| Device | Firmware | Codec | Resolution | Network Mode |",
                "| --- | --- | --- | --- | --- |",
                f"| {meta.get('device')} | `{meta.get('firmware_version')}` | "
                f"`{meta.get('codec')}` | `{meta.get('resolution')}` | "
                f"`{meta.get('network_mode')}` |",
                "",
            ]
        )

    g2g = data.get("glass_to_glass")
    if g2g:
        lines.extend(
            [
                "## Glass-to-Glass Latency Breakdown",
                "",
                "| capture_ms | encode_ms | transport_ms | decode_ms | hid_return_ms | total_ms |",
                "| ---: | ---: | ---: | ---: | ---: | ---: |",
                f"| {_fmt_num(g2g.get('capture_ms'))} | {_fmt_num(g2g.get('encode_ms'))} | "
                f"{_fmt_num(g2g.get('transport_ms'))} | {_fmt_num(g2g.get('decode_ms'))} | "
                f"{_fmt_num(g2g.get('hid_return_ms'))} | {_fmt_num(g2g.get('total_ms'))} |",
                "",
            ]
        )

    fm = data.get("fault_matrix")
    if fm:
        lines.extend(
            [
                "## Fault Matrix (tc/netem & 802.1X)",
                "",
                "| Profile | Dropped Frames | HID Error Rate | Reauth Recovery (ms) | Passed |",
                "| --- | ---: | ---: | ---: | --- |",
            ]
        )
        lines.extend(
            f"| `{cell.get('profile')}` | {cell.get('dropped_frames')} | "
            f"{_fmt_num(cell.get('hid_error_rate'))} | "
            f"{_fmt_num(cell.get('reauth_recovery_ms'))} | {cell.get('passed')} |"
            for cell in fm.get("profiles", [])
        )
        lines.append("")

    soak = data.get("soak")
    if soak:
        lat = soak.get("latency", {})
        count = lat.get("count")
        count = count if type(count) is int and count >= 0 else None
        if not count:
            lat = {}
        drift = soak.get("drift", {})
        lines.extend(
            [
                "## Tail-Latency & Thermal Soak",
                "",
                "Legacy quantiles are descriptive summaries of the reported samples. "
                "Tail inference is not established by a sample count or these quantiles.",
                "",
                "| n | p50 (ms) | p95 (ms) | p99 (ms) | p99.9 (ms) | Max Jitter (ms) "
                "| RSS Growth (MiB) | FD Growth | Peak Temp (°C) | Drift |",
                "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
                f"| {_fmt_num(count)} | {_fmt_num(lat.get('p50_ms'))} | "
                f"{_fmt_num(lat.get('p95_ms'))} | "
                f"{_fmt_num(lat.get('p99_ms'))} | {_fmt_num(lat.get('p999_ms'))} | "
                f"{_fmt_num(soak.get('max_jitter_spike_ms'))} | "
                f"{_fmt_num(drift.get('rss_growth_mib'))} | {_fmt_num(drift.get('fd_growth'))} | "
                f"{_fmt_num(drift.get('peak_temp_c'))} | {drift.get('drift_detected')} |",
                "",
            ]
        )

    chaos = data.get("chaos")
    if chaos:
        lines.extend(
            [
                "## Zero-Lockout Chaos & MTTR",
                "",
                "| Fault | Watchdog Delay (ms) | Rollback Verified | MTTR (ms) |",
                "| --- | ---: | --- | ---: |",
            ]
        )
        lines.extend(
            f"| `{ev.get('fault')}` | {_fmt_num(ev.get('watchdog_trigger_delay_ms'))} | "
            f"{ev.get('rollback_verified')} | {_fmt_num(ev.get('mttr_ms'))} |"
            for ev in chaos.get("events", [])
        )
        lines.append("")

    layered = data.get("layered")
    if layered:
        lines.extend(
            [
                "## Layered SOTA Agentic-KVM Profile (L1–L5, No Composite Weighting)",
                "",
                f"- **Source:** `{layered.get('source')}`",
                f"- **Pareto axes:** `{', '.join(layered.get('pareto_axes', []))}`",
                "",
            ]
        )
        for layer in layered.get("layers", []):
            lines.extend(
                [
                    f"### {layer.get('layer')} — {layer.get('label')} (`{layer.get('status')}`)",
                    "",
                    "| Metric | Value | SOTA Target |",
                    "| --- | --- | --- |",
                ]
            )
            targets = layer.get("sota_targets") or {}
            for key, val in (layer.get("metrics") or {}).items():
                lines.append(f"| `{key}` | `{_fmt_num(val)}` | `{_fmt_num(targets.get(key))}` |")
            lines.append("")

    sota = data.get("sota_eval")
    if sota:
        lines.extend(["## SOTA Safety, Drift, Fast-Path & Replay Evaluations", ""])
        for section in (
            "policy_preemption",
            "false_recovery",
            "coordinate_drift",
            "local_model_efficiency",
            "replay",
        ):
            block = sota.get(section)
            if not block:
                continue
            lines.extend([f"### `{section}` (`{block.get('status')}`)", ""])
            lines.extend(["| Metric | Value |", "| --- | --- |"])
            for k, v in block.items():
                if k in ("source", "status"):
                    continue
                lines.append(f"| `{k}` | `{_fmt_num(v)}` |")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_reports(data: dict[str, Any], out_dir: Path) -> None:
    markdown = render_markdown(data)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (out_dir / "report.md").write_text(markdown, encoding="utf-8")

    csv_path = out_dir / "summary.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["tier", "name", "mode", "status", "p50_ms", "p95_ms", "bytes", "tokens"])
        tier_a = data.get("tier_a") or {}
        for cap in tier_a.get("captures", []):
            view = capture_view(cap)
            lat = view["latency"]
            writer.writerow(
                [
                    "tier_a",
                    cap.get("method", ""),
                    cap.get("mode", ""),
                    cap.get("status", ""),
                    lat["p50_ms"],
                    lat["p95_ms"],
                    view["bytes_mean"],
                    view["tokens_mean"],
                ]
            )
        tier_b = data.get("tier_b") or {}
        for prof in tier_b.get("profiles", []):
            eff = task_view(prof)["efficiency"]
            kib_per_action = eff["kb_per_action"]
            writer.writerow(
                [
                    "tier_b",
                    prof.get("name", ""),
                    prof.get("mode", ""),
                    prof.get("status", ""),
                    "",
                    "",
                    kib_per_action * 1024 if kib_per_action is not None else None,
                    eff.get("tokens_per_action", ""),
                ]
            )
        layered = data.get("layered") or {}
        for layer in layered.get("layers", []):
            writer.writerow(
                [
                    "layered",
                    layer.get("layer", ""),
                    layered.get("source", ""),
                    layer.get("status", ""),
                    "",
                    "",
                    "",
                    "",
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

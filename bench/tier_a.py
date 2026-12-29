"""Tier A: Non-destructive mode-sweep (human/hybrid/agent) and capture micro-benchmarks."""

from __future__ import annotations

import json
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any

from bench import metrics, telemetry

if TYPE_CHECKING:
    from collections.abc import Callable

_TELEMETRY_SCRIPT = (
    "cat /proc/stat; echo '---LOAD---'; cat /proc/loadavg; "
    "echo '---MEM---'; cat /proc/meminfo; "
    "echo '---TEMP---'; cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || true"
)


def _ssh_run(ssh_alias: str, remote_cmd: str, timeout: int = 20) -> str:
    proc = subprocess.run(  # noqa: S603
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", ssh_alias, remote_cmd],  # noqa: S607
        capture_output=True,
        text=True,
        timeout=timeout,
        check=True,
    )
    return proc.stdout


def _ipkvm_bin() -> str:
    candidate = Path.home() / ".local" / "bin" / "ipkvm"
    return str(candidate) if candidate.exists() else "ipkvm"


def _set_remote_mode(ssh_alias: str, mode: str) -> dict[str, bool]:
    out = _ssh_run(ssh_alias, f"kvm-mode-ctl {mode} --json", timeout=30)
    data = json.loads(out.strip().splitlines()[-1])
    return {
        "gl_pion": bool(data.get("gl_pion")),
        "janus": bool(data.get("janus")),
        "kvmd_media": bool(data.get("kvmd_media")),
    }


def _sample_remote_telemetry(ssh_alias: str) -> dict[str, float | None]:
    raw1 = _ssh_run(ssh_alias, _TELEMETRY_SCRIPT)
    time.sleep(1.0)
    raw2 = _ssh_run(ssh_alias, _TELEMETRY_SCRIPT)

    def _split(raw: str) -> tuple[str, str, str, str]:
        p1, rest = raw.split("---LOAD---", 1)
        p2, rest = rest.split("---MEM---", 1)
        p3, p4 = rest.split("---TEMP---", 1)
        return p1, p2, p3, p4

    s1, _, _, _ = _split(raw1)
    s2, load_raw, mem_raw, temp_raw = _split(raw2)
    cpu_pct = telemetry.compute_cpu_pct(
        telemetry.parse_proc_stat(s1), telemetry.parse_proc_stat(s2)
    )
    load = telemetry.parse_loadavg(load_raw)
    mem = telemetry.parse_meminfo(mem_raw)
    temp_c = telemetry.parse_thermal_mc(temp_raw)
    return {
        "cpu_pct": cpu_pct,
        "load_1m": load["load_1m"],
        "mem_total_mib": mem["mem_total_mib"],
        "mem_available_mib": mem["mem_available_mib"],
        "mem_used_mib": mem["mem_used_mib"],
        "temp_c": temp_c,
    }


def _time_capture(
    fn: Callable[[], tuple[int, int]],
    trials: int,
    warmup: int,
) -> tuple[dict[str, Any], float, float]:
    """Run fn() returning (bytes_transferred, estimated_tokens); return (stats, bytes, tokens)."""
    for _ in range(warmup):
        fn()
    latencies: list[float] = []
    total_bytes = 0
    total_tokens = 0
    for _ in range(trials):
        t0 = time.perf_counter()
        nbytes, tokens = fn()
        latencies.append((time.perf_counter() - t0) * 1000.0)
        total_bytes += nbytes
        total_tokens += tokens
    n = max(1, len(latencies))
    return (
        metrics.compute_latency_stats(latencies),
        round(total_bytes / n, 1),
        round(total_tokens / n, 1),
    )


def _mock_telemetry(mode: str) -> dict[str, float | None]:
    presets: dict[str, dict[str, float | None]] = {
        "human": {"cpu_pct": 38.0, "load_1m": 8.2, "mem_available_mib": 710.0, "temp_c": 45.0},
        "hybrid": {"cpu_pct": 35.0, "load_1m": 7.8, "mem_available_mib": 715.0, "temp_c": 44.8},
        "agent": {"cpu_pct": 11.0, "load_1m": 2.9, "mem_available_mib": 830.0, "temp_c": 42.1},
    }
    return presets[mode]


def _capture_entry(
    method: str,
    mode: str,
    status: str,
    lat: dict[str, Any] | None = None,
    bytes_mean: float = 0.0,
    tokens_mean: float = 0.0,
    note: str = "",
) -> dict[str, Any]:
    return {
        "method": method,
        "mode": mode,
        "status": status,
        "latency": lat or metrics.compute_latency_stats([]),
        "bytes_mean": bytes_mean,
        "tokens_mean": tokens_mean,
        "note": note,
    }


def _run_live_captures(
    device: str,
    ssh_alias: str,
    mode: str,
    trials: int,
    warmup: int,
    skip_browser: bool,
) -> list[dict[str, Any]]:
    ipkvm = _ipkvm_bin()
    entries: list[dict[str, Any]] = []

    if skip_browser:
        entries.append(_capture_entry("browser_screenshot", mode, "skipped_no_playwright"))
    else:
        entries.append(
            _capture_entry(
                "browser_screenshot",
                mode,
                "skipped_no_playwright",
                note="Playwright browser baseline disabled or unavailable",
            )
        )

    with tempfile.TemporaryDirectory() as td:
        snap_path = str(Path(td) / "snap.jpg")
        grid_path = str(Path(td) / "grid.jpg")

        def run_snapshot(out_path: str, grid: bool = False) -> tuple[int, int]:
            cmd = [ipkvm, "-d", device, "snapshot", out_path]
            if grid:
                cmd.append("--grid")
            proc = subprocess.run(cmd, capture_output=True, timeout=20, check=False)  # noqa: S603
            if proc.returncode != 0 or not Path(out_path).exists():
                raise RuntimeError(f"snapshot failed (rc={proc.returncode})")
            size = Path(out_path).stat().st_size
            return size, metrics.estimate_vision_tokens(1920, 1080)

        def run_ocr() -> tuple[int, int]:
            proc = subprocess.run(  # noqa: S603
                [ipkvm, "-d", device, "ocr", "--crop", "0.0,0.0,0.5,0.5"],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"ocr failed (rc={proc.returncode})")
            text = proc.stdout
            return len(text.encode("utf-8")), metrics.estimate_text_tokens(text)

        def run_agent_screen() -> tuple[int, int]:
            # Warm path first (encoder already woken above); pay the --wake round-trip only
            # as a fallback when the streamer reports idle/unavailable.
            last_err: Exception | None = None
            for wake_flag in ("", " --wake"):
                try:
                    out = _ssh_run(
                        ssh_alias, f"agent-kvm screen{wake_flag} --diff-only --json", timeout=20
                    )
                    payload = out.strip()
                    parsed = json.loads(payload)
                    if not parsed.get("ok", True):
                        raise RuntimeError(
                            str(parsed.get("error") or "agent-kvm screen returned ok=false")
                        )
                except (
                    subprocess.CalledProcessError,
                    subprocess.TimeoutExpired,
                    ValueError,
                    RuntimeError,
                ) as exc:
                    last_err = exc
                    continue
                return len(payload.encode("utf-8")), metrics.estimate_text_tokens(payload)
            raise RuntimeError(f"agent-kvm screen failed even with --wake: {last_err}")

        for method, fn in (
            ("ipkvm_snapshot", lambda: run_snapshot(snap_path, False)),
            ("agent_kvm_screen_diff_only", run_agent_screen),
            ("ipkvm_snapshot_grid", lambda: run_snapshot(grid_path, True)),
            ("ipkvm_ocr_crop", run_ocr),
        ):
            try:
                if method == "agent_kvm_screen_diff_only":
                    # Wake idle GLKVM encoder right before agent-kvm samples /dev/shm.
                    subprocess.run(  # noqa: S603
                        [ipkvm, "-d", device, "status", "--wake"],
                        capture_output=True,
                        timeout=15,
                        check=False,
                    )
                lat, bmean, tmean = _time_capture(fn, trials=trials, warmup=warmup)
                entries.append(_capture_entry(method, mode, "ok", lat, bmean, tmean))
            except Exception as exc:  # noqa: BLE001 - any capture failure is reported as unavailable
                entries.append(_capture_entry(method, mode, "unavailable", note=str(exc)))
    return entries


def _mock_captures(mode: str, trials: int) -> list[dict[str, Any]]:
    base = 110.0 if mode != "agent" else 95.0
    return [
        _capture_entry("browser_screenshot", mode, "skipped_no_playwright"),
        _capture_entry(
            "ipkvm_snapshot",
            mode,
            "ok",
            metrics.compute_latency_stats([base + i for i in range(trials)]),
            82000.0,
            float(metrics.estimate_vision_tokens(1920, 1080)),
        ),
        _capture_entry(
            "ipkvm_snapshot_grid",
            mode,
            "ok",
            metrics.compute_latency_stats([base + 40.0 + i for i in range(trials)]),
            94000.0,
            float(metrics.estimate_vision_tokens(1280, 720)),
        ),
        _capture_entry(
            "ipkvm_ocr_crop",
            mode,
            "ok",
            metrics.compute_latency_stats([base + 120.0 + i for i in range(trials)]),
            240.0,
            float(metrics.estimate_text_tokens("x" * 240)),
        ),
        _capture_entry(
            "agent_kvm_screen_diff_only",
            mode,
            "ok",
            metrics.compute_latency_stats([38.0 + i for i in range(trials)]),
            180.0,
            float(metrics.estimate_text_tokens("x" * 180)),
        ),
    ]


def run_tier_a(
    *,
    device: str,
    ssh_alias: str,
    trials: int = 20,
    warmup: int = 3,
    mock: bool = False,
    skip_browser: bool = True,
    wake_input: bool = False,
    mode_hook: Callable[[str], dict[str, bool]] | None = None,
) -> dict[str, Any]:
    """Run Tier A mode sweep & capture micro-benchmark with guaranteed restore to human mode."""
    switch_mode = (
        mode_hook
        if mode_hook is not None
        else (
            (lambda m: {"gl_pion": m != "agent", "janus": m != "agent", "kvmd_media": m != "agent"})
            if mock
            else (lambda m: _set_remote_mode(ssh_alias, m))
        )
    )

    encoder_woken = False
    hdmi_signal: bool | None = True if mock else None
    resolution: str | None = "1920x1080" if mock else None
    if mock:
        encoder_woken = True
    else:
        proc = subprocess.run(  # noqa: S603
            [_ipkvm_bin(), "-d", device, "status", "--wake"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            st = json.loads(proc.stdout)
            hdmi_signal = st.get("hdmi_signal")
            resolution = st.get("resolution")
            encoder_woken = True
        if wake_input:
            # Explicit opt-in harmless modifier tap to wake a host screensaver before capture.
            subprocess.run(  # noqa: S603
                [_ipkvm_bin(), "-d", device, "key", "ShiftLeft"],
                capture_output=True,
                timeout=15,
                check=False,
            )

    modes: dict[str, dict[str, float | None]] = {}
    captures: list[dict[str, Any]] = []
    restored_human = False
    restore_state: dict[str, bool] = {}

    prev_sigint = signal.getsignal(signal.SIGINT)
    prev_sigterm = signal.getsignal(signal.SIGTERM)

    def _on_signal(signum: int, _frame: Any) -> None:
        raise KeyboardInterrupt(f"interrupted by signal {signum}")

    signal.signal(signal.SIGINT, _on_signal)
    signal.signal(signal.SIGTERM, _on_signal)
    try:
        for mode in ("human", "hybrid", "agent"):
            switch_mode(mode)
            if not mock:
                time.sleep(1.5)
            tel = _mock_telemetry(mode) if mock else _sample_remote_telemetry(ssh_alias)
            modes[mode] = tel
            if mock:
                captures.extend(_mock_captures(mode, trials))
            else:
                captures.extend(
                    _run_live_captures(device, ssh_alias, mode, trials, warmup, skip_browser)
                )
    finally:
        signal.signal(signal.SIGINT, prev_sigint)
        signal.signal(signal.SIGTERM, prev_sigterm)
        restore_state = switch_mode("human")
        restored_human = all(restore_state.values())
        if not mock and mode_hook is None and not restored_human:
            for _ in range(5):
                time.sleep(2.0)
                try:
                    raw = _ssh_run(ssh_alias, "kvm-mode-ctl status --json", timeout=15)
                    st = json.loads(raw.strip().splitlines()[-1])
                    restore_state = {
                        "gl_pion": bool(st.get("gl_pion")),
                        "janus": bool(st.get("janus")),
                        "kvmd_media": bool(st.get("kvmd_media")),
                    }
                    restored_human = all(restore_state.values())
                    if restored_human:
                        break
                except Exception:  # noqa: BLE001, S110 - best-effort restore retry loop
                    pass

    soc_delta = metrics.compute_soc_delta(modes["human"], modes["agent"])
    return {
        "encoder_woken": encoder_woken,
        "hdmi_signal": hdmi_signal,
        "resolution": resolution,
        "restored_human": restored_human,
        "restore_services": restore_state,
        "modes": modes,
        "soc_delta_agent_vs_human": soc_delta,
        "captures": captures,
    }

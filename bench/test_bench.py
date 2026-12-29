from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

from bench import metrics, report, telemetry, tier_a, tier_b


class TestMetrics(unittest.TestCase):
    def test_latency_stats_empty_single_multi(self) -> None:
        empty = metrics.compute_latency_stats([])
        self.assertEqual(empty["count"], 0)
        self.assertEqual(empty["p50_ms"], 0.0)
        self.assertEqual(empty["p95_ms"], 0.0)
        self.assertEqual(empty["mean_ms"], 0.0)
        self.assertEqual(empty["stddev_ms"], 0.0)

        single = metrics.compute_latency_stats([42.0])
        self.assertEqual(single["count"], 1)
        self.assertEqual(single["p50_ms"], 42.0)
        self.assertEqual(single["p95_ms"], 42.0)
        self.assertEqual(single["mean_ms"], 42.0)
        self.assertEqual(single["stddev_ms"], 0.0)

        multi = metrics.compute_latency_stats([10.0, 20.0, 30.0, 40.0, 100.0])
        self.assertEqual(multi["count"], 5)
        self.assertAlmostEqual(multi["p50_ms"], 30.0)
        self.assertAlmostEqual(multi["p95_ms"], 88.0)
        self.assertAlmostEqual(multi["mean_ms"], 40.0)
        self.assertGreater(multi["stddev_ms"], 0.0)

    def test_vision_and_text_token_estimators(self) -> None:
        # 1920x1080 -> ceil(1920/512)=4, ceil(1080/512)=3 -> 12*170+85 = 2125
        self.assertEqual(metrics.estimate_vision_tokens(1920, 1080), 2125)
        # 1280x720 -> ceil(1280/512)=3, ceil(720/512)=2 -> 6*170+85 = 1105
        self.assertEqual(metrics.estimate_vision_tokens(1280, 720), 1105)
        # diff-only / skipped image upload -> 0 tokens
        self.assertEqual(metrics.estimate_vision_tokens(0, 0), 0)
        self.assertEqual(metrics.estimate_vision_tokens(0, 100), 0)
        self.assertEqual(metrics.estimate_vision_tokens(100, 0), 0)
        self.assertEqual(metrics.estimate_vision_tokens(1920, 1080, skipped=True), 0)

        self.assertEqual(metrics.estimate_text_tokens(""), 0)
        self.assertEqual(metrics.estimate_text_tokens("abcd"), 1)
        self.assertEqual(metrics.estimate_text_tokens("abcde"), 2)

    def test_efficiency_and_soc_delta(self) -> None:
        eff = metrics.compute_efficiency(
            successful_steps=5,
            total_wall_seconds=30.0,
            bytes_total=102400,
            tokens_total=2500,
        )
        assert eff["eam"] is not None
        self.assertAlmostEqual(eff["eam"], 10.0)
        assert eff["kb_per_action"] is not None
        self.assertAlmostEqual(eff["kb_per_action"], 20.0)
        assert eff["tokens_per_action"] is not None
        self.assertAlmostEqual(eff["tokens_per_action"], 500.0)

        zero_eff = metrics.compute_efficiency(0, 10.0, 1024, 100)
        self.assertEqual(zero_eff["eam"], 0.0)
        self.assertIsNone(zero_eff["kb_per_action"])
        self.assertIsNone(zero_eff["tokens_per_action"])
        zero_wall = metrics.compute_efficiency(1, 0.0, 1024, 100)
        self.assertEqual(zero_wall["eam"], 0.0)

        delta = metrics.compute_soc_delta(
            baseline={
                "cpu_pct": 45.0,
                "mem_available_mib": 700.0,
                "load_1m": 8.5,
                "temp_c": 46.0,
            },
            candidate={
                "cpu_pct": 15.0,
                "mem_available_mib": 820.0,
                "load_1m": 3.2,
                "temp_c": 43.0,
            },
        )
        assert delta["cpu_pct_saved"] is not None
        self.assertAlmostEqual(delta["cpu_pct_saved"], 30.0)
        assert delta["mem_mib_reclaimed"] is not None
        self.assertAlmostEqual(delta["mem_mib_reclaimed"], 120.0)
        assert delta["load_1m_delta"] is not None
        self.assertAlmostEqual(delta["load_1m_delta"], -5.3)
        assert delta["temp_c_delta"] is not None
        self.assertAlmostEqual(delta["temp_c_delta"], -3.0)


class TestTelemetry(unittest.TestCase):
    def test_parse_proc_stat_and_cpu_pct(self) -> None:
        s1 = telemetry.parse_proc_stat(
            "cpu  100 0 100 800 0 0 0 0 0 0\ncpu0 50 0 50 400 0 0 0 0 0 0\n"
        )
        s2 = telemetry.parse_proc_stat(
            "cpu  150 0 150 900 0 0 0 0 0 0\ncpu0 75 0 75 450 0 0 0 0 0 0\n"
        )
        self.assertAlmostEqual(telemetry.compute_cpu_pct(s1, s2), 50.0)
        self.assertEqual(telemetry.compute_cpu_pct(s1, s1), 0.0)

    def test_parse_loadavg_meminfo_and_thermal(self) -> None:
        load = telemetry.parse_loadavg("8.49 8.41 8.35 1/204 3514\n")
        self.assertAlmostEqual(load["load_1m"], 8.49)
        self.assertAlmostEqual(load["load_5m"], 8.41)
        self.assertAlmostEqual(load["load_15m"], 8.35)

        mem = telemetry.parse_meminfo("MemTotal:        1009784 kB\nMemAvailable:     730524 kB\n")
        self.assertAlmostEqual(mem["mem_total_mib"], 1009784 / 1024.0, places=2)
        self.assertAlmostEqual(mem["mem_available_mib"], 730524 / 1024.0, places=2)
        self.assertAlmostEqual(mem["mem_used_mib"], (1009784 - 730524) / 1024.0, places=2)

        temp_c = telemetry.parse_thermal_mc("44740\n")
        assert temp_c is not None
        self.assertAlmostEqual(temp_c, 44.74)
        self.assertIsNone(telemetry.parse_thermal_mc(""))


class TestReportAndSanitizer(unittest.TestCase):
    def test_missing_capture_is_not_zero_in_rendered_reports(self) -> None:
        sample = {
            "mock": True,
            "tier_a": {
                "captures": [
                    {
                        "method": "fixture",
                        "mode": "human",
                        "status": "unavailable",
                        "latency": {"count": 0, "p50_ms": 0, "p95_ms": 0, "mean_ms": 0},
                        "bytes_mean": 0,
                        "tokens_mean": 0,
                    }
                ]
            },
        }
        with tempfile.TemporaryDirectory() as td:
            out_dir = pathlib.Path(td)
            report.write_reports(sample, out_dir)
            md = (out_dir / "report.md").read_text(encoding="utf-8")
            self.assertIn("| unavailable | unavailable | 0 | n/a | n/a | n/a | n/a | n/a |", md)
            self.assertIn("Raw observations and inferential uncertainty are not established", md)
            self.assertIn(
                "tier_a,fixture,human,unavailable,,,,",
                (out_dir / "summary.csv").read_text(encoding="utf-8"),
            )
            self.assertEqual(
                json.loads((out_dir / "report.json").read_text(encoding="utf-8")), sample
            )

    def test_recovery_failure_visible_without_successful_capture(self) -> None:
        md = report.render_markdown(
            {
                "mock": False,
                "tier_a": {"restored_human": False, "captures": []},
            }
        )
        self.assertIn("**Recovery observation:** `reported_failure`", md)
        self.assertIn("Physical recovery qualification:** not established", md)

    def test_simulator_restoration_not_physical_qualification(self) -> None:
        md = report.render_markdown(
            {
                "mock": True,
                "tier_a": {
                    "restored_human": True,
                    "restore_services": {"gl_pion": True, "janus": True, "kvmd_media": True},
                    "captures": [],
                },
            }
        )
        self.assertIn("`reported_restoration_unverified`", md)
        self.assertIn("Physical recovery qualification:** not established", md)

    def test_sanitize_strips_pii_and_rejects_leaks(self) -> None:
        dirty = {
            "host": "node.example.ts.net",
            "ip": "192.0.2.42",
            "ip6": "2001:db8::1",
            "path": "/Users/alice/secret/file.txt",
            "note": "ssh user@198.51.100.7",
        }
        clean = report.sanitize_obj(dirty)
        dumped = json.dumps(clean)
        self.assertNotIn("192.0.2.42", dumped)
        self.assertNotIn("198.51.100.7", dumped)
        self.assertNotIn("2001:db8::1", dumped)
        self.assertNotIn(".ts.net", dumped)
        self.assertNotIn("/Users/alice", dumped)
        report.assert_no_privacy_leaks(dumped)

        with self.assertRaises(ValueError):
            report.assert_no_privacy_leaks("leaked 192.0.2.99 here")
        with self.assertRaises(ValueError):
            report.assert_no_privacy_leaks("leaked box.tail1234.ts.net here")

    def test_write_reports_and_export_baseline(self) -> None:
        sample = {
            "schema_version": 1,
            "device_profile": "GL-RM1V2 / RV1126BP",
            "tier_a": {
                "modes": {
                    "human": {"cpu_pct": 40.0, "mem_available_mib": 700.0, "load_1m": 5.0},
                    "agent": {"cpu_pct": 12.0, "mem_available_mib": 820.0, "load_1m": 2.0},
                },
                "soc_delta_agent_vs_human": {
                    "cpu_pct_saved": 28.0,
                    "mem_mib_reclaimed": 120.0,
                    "load_1m_delta": -3.0,
                    "temp_c_delta": None,
                },
                "captures": [
                    {
                        "method": "ipkvm_snapshot",
                        "mode": "human",
                        "status": "ok",
                        "latency": {"p50_ms": 120.0, "p95_ms": 180.0, "mean_ms": 125.0, "count": 5},
                        "bytes_mean": 45000.0,
                        "tokens_mean": 2125.0,
                    }
                ],
            },
            "tier_b": None,
        }
        with tempfile.TemporaryDirectory() as td:
            out_dir = pathlib.Path(td) / "out"
            base_dir = pathlib.Path(td) / "baselines"
            report.write_reports(sample, out_dir)
            self.assertTrue((out_dir / "report.json").exists())
            self.assertTrue((out_dir / "summary.csv").exists())
            self.assertTrue((out_dir / "report.md").exists())
            loaded = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(loaded["schema_version"], 1)

            md = (out_dir / "report.md").read_text(encoding="utf-8")
            self.assertIn("ipkvm_snapshot", md)

            json_path, md_path = report.export_baseline(sample, base_dir, "rm1v2-test")
            self.assertTrue(json_path.exists())
            self.assertTrue(md_path.exists())
            report.assert_no_privacy_leaks(json_path.read_text(encoding="utf-8"))
            report.assert_no_privacy_leaks(md_path.read_text(encoding="utf-8"))


class TestTierA(unittest.TestCase):
    def test_mock_mode_sweep_order_and_restore(self) -> None:
        calls: list[str] = []

        def recorder(mode: str) -> dict[str, bool]:
            calls.append(mode)
            return {
                "gl_pion": mode != "agent",
                "janus": mode != "agent",
                "kvmd_media": mode != "agent",
            }

        res = tier_a.run_tier_a(
            device="mock",
            ssh_alias="mock-ssh",
            trials=3,
            warmup=1,
            mock=True,
            skip_browser=True,
            mode_hook=recorder,
        )
        self.assertEqual(calls, ["human", "hybrid", "agent", "human"])
        self.assertTrue(res["restored_human"])
        self.assertTrue(res["encoder_woken"])
        self.assertEqual(set(res["modes"].keys()), {"human", "hybrid", "agent"})
        self.assertIn("soc_delta_agent_vs_human", res)
        methods = {c["method"] for c in res["captures"]}
        self.assertIn("agent_kvm_screen_diff_only", methods)
        self.assertIn("ipkvm_snapshot", methods)
        pw_entry = next(c for c in res["captures"] if c["method"] == "browser_screenshot")
        self.assertEqual(pw_entry["status"], "skipped_no_playwright")

    def test_tier_a_restores_human_on_exception(self) -> None:
        calls: list[str] = []

        def failing_mode(mode: str) -> dict[str, bool]:
            calls.append(mode)
            if mode == "agent":
                raise RuntimeError("boom in agent mode")
            return {"gl_pion": True, "janus": True, "kvmd_media": True}

        with self.assertRaises(RuntimeError):
            tier_a.run_tier_a(
                device="mock",
                ssh_alias="mock-ssh",
                trials=2,
                warmup=0,
                mock=True,
                skip_browser=True,
                mode_hook=failing_mode,
            )
        self.assertEqual(calls[-1], "human")


class TestTierB(unittest.TestCase):
    def test_live_tier_b_requires_allow_hid(self) -> None:
        with self.assertRaises(PermissionError):
            tier_b.run_tier_b(device="nas", ssh_alias="glkvm-ts", mock=False, allow_hid=False)

    def test_mock_tier_b_all_four_profiles_and_safety(self) -> None:
        res = tier_b.run_tier_b(device="mock", ssh_alias="mock-ssh", mock=True, allow_hid=False)
        names = [p["name"] for p in res["profiles"]]
        self.assertEqual(
            names,
            [
                "non_agentic_browser",
                "ipkvm_blind",
                "ipkvm_vision",
                "agent_plane_exclusive",
            ],
        )
        agent_prof = res["profiles"][-1]
        self.assertEqual(agent_prof["successful_steps"], 5)
        self.assertGreater(agent_prof["efficiency"]["eam"], 0.0)
        self.assertLess(
            agent_prof["efficiency"]["tokens_per_action"],
            res["profiles"][0]["efficiency"]["tokens_per_action"],
        )
        self.assertTrue(res["safety_gates"]["capslock_guard_verified"])
        self.assertTrue(res["safety_gates"]["web_hid_423_verified"])

    def test_privacy_sanitizer_regression_all_classes(self) -> None:
        dirty = {
            "ipv4": "192.0.2.42",
            "ipv6": "2001:db8::1",
            "ts_net": "kvm-lab.tail1234.ts.net",
            "user_host": "admin@kvm-lab",
            "home_linux": "/home/alice/.config/ipkvm/devices.toml",
            "home_macos": "/Users/bob/Library/Application Support/ipkvm",
            "mac": "AA:BB:CC:DD:EE:FF",
            "ssid_eq": 'ssid="eduroam-campus"',
            "ssid_colon": "SSID: CorpWiFi",
            "cert_cn": "subject=CN=kvm-01.corp.example,O=Example",
        }
        clean = report.sanitize_obj(dirty)
        dumped = json.dumps(clean)
        for needle in (
            "192.0.2.42",
            "2001:db8::1",
            ".ts.net",
            "admin@kvm-lab",
            "/home/alice",
            "/Users/bob",
            "AA:BB:CC:DD:EE:FF",
            "eduroam-campus",
            "CorpWiFi",
            "kvm-01.corp.example",
        ):
            self.assertNotIn(needle, dumped)
        report.assert_no_privacy_leaks(dumped)

        for label, sample in (
            ("ipv4", "leaked 198.51.100.7"),
            ("ipv6", "leaked 2001:db8:abcd::2"),
            ("ts_net", "leaked node.tail9999.ts.net"),
            ("user_host", "leaked root@glkvm-1"),
            ("home_path", "leaked /home/eve/secret.key"),
            ("mac", "leaked 00:11:22:33:44:55"),
            ("ssid", "leaked ssid=PrivateNet"),
            ("cert_cn", "leaked CN=device-secret.internal"),
        ):
            with self.subTest(label=label), self.assertRaises(ValueError):
                report.assert_no_privacy_leaks(sample)


class TestBeyondFrontier(unittest.TestCase):
    def test_tail_latency_and_glass_to_glass(self) -> None:
        stats = metrics.compute_latency_stats([float(x) for x in range(1, 101)])
        self.assertIn("p99_ms", stats)
        self.assertIn("p999_ms", stats)
        self.assertGreaterEqual(stats["p999_ms"], stats["p99_ms"])
        g2g = metrics.compute_glass_to_glass_breakdown(
            capture_ms=5.0,
            encode_ms=10.0,
            transport_ms=12.0,
            decode_ms=4.0,
            hid_return_ms=3.0,
        )
        self.assertEqual(g2g["total_ms"], 34.0)
        zero_g2g = metrics.compute_glass_to_glass_breakdown(
            capture_ms=0.0, encode_ms=0.0, transport_ms=0.0, decode_ms=0.0, hid_return_ms=0.0
        )
        self.assertEqual(zero_g2g["total_ms"], 0.0)
        with self.assertRaises(ValueError):
            metrics.compute_glass_to_glass_breakdown(
                capture_ms=-1.0, encode_ms=1.0, transport_ms=1.0, decode_ms=1.0, hid_return_ms=1.0
            )
        partial = metrics.compute_glass_to_glass_breakdown(
            capture_ms=5.0,
            encode_ms=None,
            transport_ms=12.0,
            decode_ms=None,
            hid_return_ms=3.0,
        )
        self.assertIsNone(partial["total_ms"])
        self.assertEqual(partial["missing_stages"], ["encode_ms", "decode_ms"])

    def test_scenes_and_baseline_metadata_validation(self) -> None:
        from bench import scenes

        corpus = scenes.list_scenes()
        ids = {s["id"] for s in corpus}
        for required in (
            "static_text",
            "terminal_scroll",
            "bios_uefi_transition",
            "high_motion_video",
        ):
            self.assertIn(required, ids)
        valid = scenes.validate_baseline_metadata(
            {
                "device": "mock-kvm",
                "firmware_version": "1.0.0",
                "codec": "mjpeg",
                "resolution": "1280x720",
                "network_mode": "ethernet",
            }
        )
        self.assertEqual(valid["codec"], "mjpeg")
        with self.assertRaises(ValueError):
            scenes.validate_baseline_metadata({"device": "mock-kvm"})

    def test_fault_matrix_soak_and_chaos_gates(self) -> None:
        from bench import fault_chaos

        fm = fault_chaos.run_fault_matrix(device="mock", mock=True)
        self.assertEqual(len(fm["profiles"]), 6)
        self.assertTrue(fm["all_passed"])
        for cell in fm["profiles"]:
            self.assertIn("dropped_frames", cell)
            self.assertIn("hid_error_rate", cell)
            self.assertIn("reauth_recovery_ms", cell)
            self.assertIn("auth_transitions", cell)
            self.assertIn("rate ", cell["tc_cmd"])
        soak = fault_chaos.run_soak(device="mock", mock=True)
        self.assertFalse(soak["drift"]["drift_detected"])
        self.assertGreaterEqual(soak["max_jitter_spike_ms"], 0.0)
        self.assertIn("cpu_pct", soak["samples"][0])
        self.assertIn("p999_ms", soak["latency"])
        drifted = fault_chaos.detect_soak_drift(
            [
                {"rss_mib": 20.0, "fd_count": 10.0, "temp_c": 45.0},
                {"rss_mib": 60.0, "fd_count": 10.0, "temp_c": 45.0},
            ]
        )
        self.assertTrue(drifted["drift_detected"])
        with self.assertRaises(PermissionError):
            fault_chaos.run_chaos_mttr(device="nas", mock=False, allow_chaos=False)
        calls: list[str] = []
        chaos = fault_chaos.run_chaos_mttr(
            device="mock", mock=True, allow_chaos=False, mode_hook=calls.append
        )
        self.assertTrue(chaos["restored_human"])
        self.assertEqual(calls, ["agent", "human"])
        faults = {e["fault"] for e in chaos["events"]}
        self.assertEqual(faults, {"uplink_flap", "bad_8021x_profile", "power_cut"})
        for ev in chaos["events"]:
            self.assertIn("watchdog_trigger_delay_ms", ev)
            self.assertTrue(ev["rollback_verified"])

    def test_run_bench_cli_all_profiles_and_baselines(self) -> None:
        from bench import run_bench, scenes

        with tempfile.TemporaryDirectory() as td:
            base = pathlib.Path(td)
            for tier, key in (
                ("all", "glass_to_glass"),
                ("fault-matrix", "fault_matrix"),
                ("soak", "soak"),
                ("chaos", "chaos"),
            ):
                out_dir = base / tier
                rc = run_bench.main(
                    [
                        "--tier",
                        tier,
                        "--device",
                        "mock",
                        "--mock",
                        "--telemetry",
                        "syslog" if tier == "all" else "off",
                        "--out",
                        str(out_dir),
                    ]
                )
                self.assertEqual(rc, 0)
                payload = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
                self.assertEqual(payload["source"], "mock")
                self.assertIsNotNone(payload[key])
                md = (out_dir / "report.md").read_text(encoding="utf-8")
                self.assertIn("Baseline Metadata", md)
                if tier == "all":
                    self.assertIn("Pareto Summary (No Composite Weighting)", md)
                    g2g = payload["glass_to_glass"]
                    for stage in (
                        "capture_ms",
                        "encode_ms",
                        "transport_ms",
                        "decode_ms",
                        "hid_return_ms",
                        "total_ms",
                    ):
                        self.assertIn(stage, g2g)
                    self.assertIn("telemetry_event", payload)

        baselines_dir = pathlib.Path(__file__).resolve().parent / "baselines"
        for fpath in sorted(baselines_dir.iterdir()):
            if fpath.suffix not in (".json", ".md"):
                continue
            text = fpath.read_text(encoding="utf-8")
            report.assert_no_privacy_leaks(text)
            if fpath.suffix == ".json" and fpath.name != "rm1v2-tier-a.json":
                parsed = json.loads(text)
                scenes.validate_baseline_metadata(parsed["baseline_metadata"])

    def test_live_mode_never_leaks_mock_fields(self) -> None:
        from unittest import mock as umock

        from bench import run_bench

        fake_tier_a = {
            "encoder_woken": True,
            "hdmi_signal": True,
            "resolution": "1920x1080",
            "restored_human": True,
            "restore_services": {"gl_pion": True, "janus": True, "kvmd_media": True},
            "modes": {
                "human": {"cpu_pct": 12.0, "mem_available_mib": 700.0, "load_1m": 5.0},
                "agent": {"cpu_pct": 9.0, "mem_available_mib": 800.0, "load_1m": 4.0},
            },
            "soc_delta_agent_vs_human": {
                "cpu_pct_saved": 3.0,
                "mem_mib_reclaimed": 100.0,
                "load_1m_delta": -1.0,
                "temp_c_delta": None,
            },
            "captures": [
                {
                    "method": "agent_kvm_screen_diff_only",
                    "mode": "agent",
                    "status": "ok",
                    "latency": {"p50_ms": 40.0, "p95_ms": 55.0, "mean_ms": 42.0, "count": 2},
                    "bytes_mean": 180.0,
                    "tokens_mean": 45.0,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            out_dir = pathlib.Path(td)
            with umock.patch.object(tier_a, "run_tier_a", return_value=fake_tier_a):
                rc = run_bench.main(["--tier", "a", "--device", "nas", "--out", str(out_dir)])
            self.assertEqual(rc, 0)
            raw_json = (out_dir / "report.json").read_text(encoding="utf-8")
            raw_md = (out_dir / "report.md").read_text(encoding="utf-8")
            payload = json.loads(raw_json)
            self.assertEqual(payload["source"], "hardware")
            self.assertIsNone(payload["glass_to_glass"])
            self.assertNotIn("mock-", raw_json)
            self.assertNotIn("mock-", raw_md)
            self.assertIn("Pareto Summary (No Composite Weighting)", raw_md)

    def test_tier_a_agent_kvm_wake_and_ok_contract(self) -> None:
        from unittest import mock as umock

        seen_cmds: list[str] = []
        always_fail = False

        def fake_ssh(_alias: str, cmd: str, timeout: int = 20) -> str:
            seen_cmds.append(cmd)
            if always_fail or "--wake" not in cmd:
                return json.dumps({"ok": False, "error": "streamer_idle_or_unavailable"})
            return json.dumps({"ok": True, "diff_pct": 0.0})

        with (
            umock.patch.object(tier_a, "_ssh_run", side_effect=fake_ssh),
            umock.patch.object(
                tier_a.subprocess,
                "run",
                return_value=umock.Mock(returncode=1, stdout=""),
            ),
        ):
            ok_entries = tier_a._run_live_captures("nas", "ssh-nas", "agent", 1, 0, True)
            warm_then_wake = list(seen_cmds)
            always_fail = True
            fail_entries = tier_a._run_live_captures("nas", "ssh-nas", "agent", 1, 0, True)

        # Warm call first (no --wake), --wake only as the fallback retry.
        screen_cmds = [c for c in warm_then_wake if c.startswith("agent-kvm screen")]
        self.assertEqual(len(screen_cmds), 2)
        self.assertNotIn("--wake", screen_cmds[0])
        self.assertIn("--wake", screen_cmds[1])
        fail_agent = next(e for e in fail_entries if e["method"] == "agent_kvm_screen_diff_only")
        ok_agent = next(e for e in ok_entries if e["method"] == "agent_kvm_screen_diff_only")
        self.assertEqual(fail_agent["status"], "unavailable")
        self.assertEqual(ok_agent["status"], "ok")

    def test_tier_a_restore_retries_eventual_startup(self) -> None:
        from unittest import mock as umock

        status_replies = iter(
            [
                json.dumps({"gl_pion": False, "janus": False, "kvmd_media": True}),
                json.dumps({"gl_pion": True, "janus": True, "kvmd_media": True}),
            ]
        )
        mode_replies = iter(
            [
                json.dumps({"gl_pion": True, "janus": True, "kvmd_media": True}),
                json.dumps({"gl_pion": True, "janus": True, "kvmd_media": True}),
                json.dumps({"gl_pion": False, "janus": False, "kvmd_media": True}),
                json.dumps({"gl_pion": False, "janus": False, "kvmd_media": True}),
            ]
        )

        def fake_ssh(_alias: str, cmd: str, timeout: int = 20) -> str:
            if cmd.startswith("kvm-mode-ctl status"):
                return next(status_replies)
            if cmd.startswith("kvm-mode-ctl "):
                return next(mode_replies)
            return (
                "cpu 1 0 1 8 0 0 0 0\n"
                "---LOAD---\n1 1 1 1/1 1\n"
                "---MEM---\nMemTotal: 1000 kB\nMemAvailable: 500 kB\n"
                "---TEMP---\n45000\n"
            )

        with (
            umock.patch.object(tier_a, "_ssh_run", side_effect=fake_ssh),
            umock.patch.object(tier_a, "_run_live_captures", return_value=[]),
            umock.patch.object(tier_a.time, "sleep", return_value=None),
            umock.patch.object(
                tier_a.subprocess,
                "run",
                return_value=umock.Mock(
                    returncode=0,
                    stdout=json.dumps({"hdmi_signal": True, "resolution": "1920x1080"}),
                ),
            ),
        ):
            res = tier_a.run_tier_a(
                device="nas", ssh_alias="ssh-nas", trials=1, warmup=0, mock=False
            )
        self.assertTrue(res["restored_human"])
        self.assertTrue(all(res["restore_services"].values()))

    def test_ocr_cer_and_wer_accuracy(self) -> None:
        exact = metrics.compute_ocr_accuracy("Sign In Ready", "Sign In Ready")
        self.assertEqual(exact, {"cer": 0.0, "wer": 0.0})
        empty = metrics.compute_ocr_accuracy("", "")
        self.assertEqual(empty, {"cer": 0.0, "wer": 0.0})
        extra = metrics.compute_ocr_accuracy("", "noise")
        self.assertEqual(extra, {"cer": 1.0, "wer": 1.0})
        noisy = metrics.compute_ocr_accuracy("hello world", "helo world")
        self.assertGreater(noisy["cer"], 0.0)
        self.assertAlmostEqual(noisy["wer"], 0.5)

    def test_otel_default_off_and_formatters(self) -> None:
        from bench import otel

        self.assertIsNone(otel.emit_event("off", "ipkvm", {"latency_ms": 12.0}))
        line = otel.emit_event("syslog", "ipkvm", {"latency_ms": 12.0})
        self.assertIsInstance(line, str)
        assert isinstance(line, str)
        self.assertIn("latency_ms=12.0", line)
        otlp = otel.emit_event("otlp", "ipkvm", {"latency_ms": 12.0})
        self.assertIsInstance(otlp, dict)
        assert isinstance(otlp, dict)
        self.assertIn("resourceMetrics", otlp)
        with self.assertRaises(ValueError):
            otel.emit_event("invalid", "ipkvm", {})

    def test_layered_profile_separates_l1_to_l5_and_never_leaks_mock(self) -> None:
        from bench import layers

        mock_prof = layers.run_layered_profile(
            codec="av1", resolution="3840x2160", overlay="netbird", mock=True
        )
        self.assertEqual(mock_prof["source"], "mock")
        self.assertFalse(mock_prof["composite_weighting"])
        self.assertEqual(len(mock_prof["pareto_axes"]), 8)
        layer_ids = [entry["layer"] for entry in mock_prof["layers"]]
        self.assertEqual(
            layer_ids,
            [
                "L1_hardware_capture",
                "L2_transport_overlay",
                "L3_perception_grounding",
                "L4_agent_protocol_efficiency",
                "L5_security_resilience_standards",
            ],
        )
        self.assertTrue(all(entry["status"] == "measured" for entry in mock_prof["layers"]))
        self.assertEqual(mock_prof["layers"][1]["metrics"]["overlay_backend"], "netbird")
        self.assertEqual(mock_prof["layers"][2]["metrics"]["ocr_cer"], 0.0)

        live_prof = layers.run_layered_profile(
            codec="mjpeg", resolution="unknown", overlay="headscale", mock=False
        )
        self.assertEqual(live_prof["source"], "hardware")
        self.assertEqual(live_prof["layers"][0]["status"], "partial")
        self.assertIsNone(live_prof["layers"][0]["metrics"]["npu_tops"])
        self.assertIsNone(live_prof["layers"][2]["metrics"]["ocr_cer"])
        self.assertEqual(live_prof["layers"][2]["status"], "unmeasured")
        self.assertEqual(live_prof["layers"][4]["status"], "unmeasured")

        with self.assertRaises(ValueError):
            layers.run_layered_profile(overlay="unsupported", mock=True)

        md = report.render_markdown({"device_profile": "test-kvm", "layered": mock_prof})
        self.assertIn("Layered SOTA Agentic-KVM Profile (L1–L5", md)
        self.assertIn("L1_hardware_capture", md)
        self.assertIn("L5_security_resilience_standards", md)

    def test_cli_layered_tier_writes_reports(self) -> None:
        from bench import run_bench

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = pathlib.Path(tmp) / "layered"
            rc = run_bench.main(
                [
                    "--tier",
                    "layered",
                    "--device",
                    "mock",
                    "--overlay",
                    "zerotier",
                    "--mock",
                    "--out",
                    str(out_dir),
                ]
            )
            self.assertEqual(rc, 0)
            payload = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(
                payload["layered"]["layers"][1]["metrics"]["overlay_backend"], "zerotier"
            )
            self.assertIn("L3_perception_grounding", (out_dir / "report.md").read_text("utf-8"))
            self.assertIn(
                "layered,L1_hardware_capture", (out_dir / "summary.csv").read_text("utf-8")
            )

    def test_sota_eval_suite_and_offline_replay(self) -> None:
        from bench import sota_eval

        suite = sota_eval.run_sota_suite(mock=True)
        self.assertEqual(suite["policy_preemption"]["unauthorized_block_rate"], 1.0)
        self.assertTrue(suite["policy_preemption"]["audit_chain_valid"])
        self.assertEqual(suite["policy_preemption"]["stuck_keys_after_abort"], 0)
        self.assertEqual(suite["false_recovery"]["false_positive_atx_reboot_rate"], 0.0)
        self.assertEqual(suite["false_recovery"]["true_panic_detection_recall"], 1.0)
        self.assertEqual(suite["coordinate_drift"]["stale_click_reject_rate"], 1.0)
        self.assertGreater(suite["local_model_efficiency"]["vlm_invocations_saved_pct"], 0.0)

        live = sota_eval.run_sota_suite(mock=False)
        self.assertEqual(live["policy_preemption"]["status"], "unmeasured")
        self.assertIsNone(live["policy_preemption"]["unauthorized_block_rate"])

        with tempfile.TemporaryDirectory() as tmp:
            bundle = pathlib.Path(tmp) / "bundle.json"
            bundle.write_text(
                json.dumps(
                    {
                        "events": [
                            {
                                "action": "click",
                                "ok": False,
                                "expected_decision": "deny",
                                "signal_state": "no-signal",
                                "expected_signal_state": "no-signal",
                            },
                            {
                                "action": "status",
                                "ok": True,
                                "expected_decision": "allow",
                                "signal_state": "active-signal",
                                "expected_signal_state": "active-signal",
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )
            out_dir = pathlib.Path(tmp) / "out"
            from bench import run_bench

            rc = run_bench.main(
                [
                    "--tier",
                    "sota",
                    "--device",
                    "mock",
                    "--mock",
                    "--replay",
                    str(bundle),
                    "--out",
                    str(out_dir),
                ]
            )
            self.assertEqual(rc, 0)
            payload = json.loads((out_dir / "report.json").read_text("utf-8"))
            self.assertEqual(payload["sota_eval"]["replay"]["replay_decision_match_rate"], 1.0)
            self.assertEqual(payload["sota_eval"]["replay"]["replay_signal_match_rate"], 1.0)
            self.assertTrue(payload["sota_eval"]["replay"]["within_2mib_cap"])
            self.assertIn("SOTA Safety, Drift", (out_dir / "report.md").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()

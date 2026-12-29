"""Hypothesis property tests for pure agent-plane and bench helpers (skipped without hypothesis)."""

from __future__ import annotations

import importlib.util
import ipaddress
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("agent_kvmd", ROOT / "agent-plane" / "agent-kvmd.py")
assert spec
assert spec.loader
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

HAS_HYPOTHESIS = importlib.util.find_spec("hypothesis") is not None

if HAS_HYPOTHESIS:
    from hypothesis import HealthCheck, given, settings  # ty: ignore[import-not-found]
    from hypothesis import strategies as st  # ty: ignore[import-not-found]

    FAST = settings(max_examples=150, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    luma = st.lists(st.integers(0, 255), min_size=4, max_size=64)

    @unittest.skipUnless(HAS_HYPOTHESIS, "hypothesis not installed")
    class TestProperties(unittest.TestCase):
        @FAST
        @given(
            st.floats(-1e6, 1e6, allow_nan=False),
            st.floats(-1e6, 1e6, allow_nan=False),
            st.integers(1, 8192),
            st.integers(1, 8192),
        )
        def test_scale_coords_always_in_hid_range(self, x: float, y: float, w: int, h: int) -> None:
            hx, hy = mod.scale_coords(x, y, w, h)
            self.assertTrue(-32768 <= hx <= 32767)
            self.assertTrue(-32768 <= hy <= 32767)

        @FAST
        @given(
            st.integers(1, 12),
            st.integers(1, 12),
            st.data(),
            st.integers(0, 40),
        )
        def test_diff_matches_per_pixel_reference(
            self, w: int, h: int, data: st.DataObject, threshold: int
        ) -> None:
            n = w * h
            a = data.draw(st.lists(st.integers(0, 255), min_size=n, max_size=n))
            b = data.draw(st.lists(st.integers(0, 255), min_size=n, max_size=n))
            changed = 0
            xs, ys = [], []
            for i in range(n):
                if abs(a[i] - b[i]) > threshold:
                    changed += 1
                    y, x = divmod(i, w)
                    xs.append(x)
                    ys.append(y)
            pct, rect = mod.compute_diff_and_rect_from_luma(a, b, w, h, threshold)
            self.assertAlmostEqual(pct, changed / n * 100.0)
            if not changed:
                self.assertIsNone(rect)
            else:
                assert rect is not None
                self.assertEqual(rect["rx"], round(min(xs) / w, 4))
                self.assertEqual(rect["ry"], round(min(ys) / h, 4))
                self.assertEqual(rect["rw"], round((max(xs) - min(xs) + 1) / w, 4))
                self.assertEqual(rect["rh"], round((max(ys) - min(ys) + 1) / h, 4))

        @FAST
        @given(luma)
        def test_diff_identity_and_bounds(self, buf: list[int]) -> None:
            self.assertEqual(
                mod.compute_diff_and_rect_from_luma(buf, list(buf), len(buf), 1), (0.0, None)
            )
            other = [255 - v for v in buf]
            pct, rect = mod.compute_diff_and_rect_from_luma(buf, other, len(buf), 1)
            self.assertTrue(0.0 <= pct <= 100.0)
            if rect is not None:
                self.assertTrue(0.0 <= rect["rx"] <= 1.0 and rect["rx"] + rect["rw"] <= 1.0001)
            back = mod.compute_diff_and_rect_from_luma(other, buf, len(buf), 1)
            self.assertEqual(pct, back[0], "diff must be symmetric")

        @FAST
        @given(st.ip_addresses(v=4), st.integers(1, 65535))
        def test_bind_never_accepts_public_or_wildcard(
            self, ip: ipaddress.IPv4Address, port: int
        ) -> None:
            cgnat = ipaddress.ip_network("100.64.0.0/10")
            allowed = (
                ip.is_loopback or ip.is_private or ip.is_link_local or ip in cgnat
            ) and not ip.is_unspecified
            try:
                host, got_port = mod.validate_bind_address(f"{ip}:{port}")
            except ValueError:
                self.assertFalse(allowed)
            else:
                self.assertTrue(allowed)
                self.assertEqual((host, got_port), (str(ip), port))

        @FAST
        @given(
            st.lists(
                st.dictionaries(
                    st.sampled_from(["a", "text", "token", "password", "Authorization", "n"]),
                    st.one_of(st.text(max_size=40), st.integers()),
                    max_size=5,
                ),
                max_size=60,
            ),
            st.integers(0, 4096),
        )
        def test_ring_buffer_bounded_and_redacted(self, events: list[dict], cap: int) -> None:
            ring = mod.FailureRingBuffer(max_bytes=cap)
            for ev in events:
                ring.push(ev)
            snap = ring.snapshot()
            self.assertLessEqual(snap["byte_size"], snap["max_bytes"])
            for ev in snap["events"]:
                for key in ("text", "token", "password", "Authorization"):
                    if key in ev:
                        self.assertEqual(ev[key], "<redacted>")

        @FAST
        @given(st.lists(st.text(max_size=12), min_size=1, max_size=8))
        def test_audit_chain_verifies_and_detects_edits(self, actions: list[str]) -> None:
            with tempfile.TemporaryDirectory() as td:
                log = pathlib.Path(td) / "a.jsonl"
                for act in actions:
                    mod.append_chained_audit(log, {"action": act, "ok": True})
                self.assertTrue(mod.verify_chained_audit(log))
                lines = log.read_text(encoding="utf-8").splitlines()
                obj = json.loads(lines[0])
                obj["ok"] = False
                lines[0] = json.dumps(obj, sort_keys=True, separators=(",", ":"))
                log.write_text("\n".join(lines) + "\n", encoding="utf-8")
                self.assertFalse(mod.verify_chained_audit(log))

        @FAST
        @given(st.text(max_size=30), st.booleans())
        def test_msd_mount_result_always_inside_allowlist(self, name: str, force: bool) -> None:
            with tempfile.TemporaryDirectory(dir="/tmp") as td:
                allow = pathlib.Path(td) / "msd"
                allow.mkdir()
                try:
                    out = mod.validate_msd_mount(name, force, allow)
                except (PermissionError, ValueError):
                    return
                self.assertTrue(str(out).startswith(str(allow.resolve()) + "/"))


if __name__ == "__main__":
    unittest.main()

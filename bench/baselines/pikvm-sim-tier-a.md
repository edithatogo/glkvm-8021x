# IP-KVM Efficiency Benchmark (PiKVM / kvmd-sim)

## Tier A — Mode & Capture Micro-Benchmark

| Mode | CPU % | Mem Avail (MiB) | Load 1m | Temp (°C) |
| --- | ---: | ---: | ---: | ---: |
| `human` | 38.00 | 710.00 | 8.20 | 45.00 |
| `hybrid` | 35.00 | 715.00 | 7.80 | 44.80 |
| `agent` | 11.00 | 830.00 | 2.90 | 42.10 |

**Agent vs Human headroom:** CPU saved `27.00%`, RAM reclaimed `120.00 MiB`, Load 1m delta `-5.30`, Temp delta `-2.90 °C`.

| Method | Mode | Status | p50 (ms) | p95 (ms) | Mean (ms) | Bytes/call | Est. Tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `browser_screenshot` | `human` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `human` | ok | 119.50 | 128.05 | 119.50 | 82000.00 | 2125.00 |
| `ipkvm_snapshot_grid` | `human` | ok | 159.50 | 168.05 | 159.50 | 94000.00 | 1105.00 |
| `ipkvm_ocr_crop` | `human` | ok | 239.50 | 248.05 | 239.50 | 240.00 | 60.00 |
| `agent_kvm_screen_diff_only` | `human` | ok | 47.50 | 56.05 | 47.50 | 180.00 | 45.00 |
| `browser_screenshot` | `hybrid` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `hybrid` | ok | 119.50 | 128.05 | 119.50 | 82000.00 | 2125.00 |
| `ipkvm_snapshot_grid` | `hybrid` | ok | 159.50 | 168.05 | 159.50 | 94000.00 | 1105.00 |
| `ipkvm_ocr_crop` | `hybrid` | ok | 239.50 | 248.05 | 239.50 | 240.00 | 60.00 |
| `agent_kvm_screen_diff_only` | `hybrid` | ok | 47.50 | 56.05 | 47.50 | 180.00 | 45.00 |
| `browser_screenshot` | `agent` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `agent` | ok | 104.50 | 113.05 | 104.50 | 82000.00 | 2125.00 |
| `ipkvm_snapshot_grid` | `agent` | ok | 144.50 | 153.05 | 144.50 | 94000.00 | 1105.00 |
| `ipkvm_ocr_crop` | `agent` | ok | 224.50 | 233.05 | 224.50 | 240.00 | 60.00 |
| `agent_kvm_screen_diff_only` | `agent` | ok | 47.50 | 56.05 | 47.50 | 180.00 | 45.00 |

## Tier B — Controlled 5-Step UI Task

| Profile | Status | Wall (s) | Success/Total | EAM | KB/Action | Tokens/Action |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `non_agentic_browser` | mock_ok | 18.50 | 5/5 | 16.22 | 101.56 | 2550.00 |
| `ipkvm_blind` | mock_ok | 14.20 | 5/5 | 21.13 | 89.84 | 2125.00 |
| `ipkvm_vision` | mock_ok | 7.60 | 5/5 | 39.47 | 28.91 | 251.00 |
| `agent_plane_exclusive` | mock_ok | 4.90 | 5/5 | 61.22 | 0.82 | 40.00 |

## Baseline Metadata

| Device | Firmware | Codec | Resolution | Network Mode |
| --- | --- | --- | --- | --- |
| PiKVM / kvmd-sim | `kvmd-19605c0b` | `mjpeg` | `1280x720` | `ethernet` |

## Glass-to-Glass Latency Breakdown

| capture_ms | encode_ms | transport_ms | decode_ms | hid_return_ms | total_ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8.00 | 14.00 | 11.00 | 6.00 | 4.00 | 43.00 |

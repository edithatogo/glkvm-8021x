# IP-KVM Efficiency Benchmark (GL-RM1V2 / RV1126BP)

## Tier A — Mode & Capture Micro-Benchmark

| Mode | CPU % | Mem Avail (MiB) | Load 1m | Temp (°C) |
| --- | ---: | ---: | ---: | ---: |
| `human` | 12.34 | 705.05 | 8.59 | 46.51 |
| `hybrid` | 11.73 | 760.48 | 8.86 | 46.34 |
| `agent` | 8.13 | 805.17 | 9.25 | 45.15 |

**Agent vs Human headroom:** CPU saved `4.21%`, RAM reclaimed `100.12 MiB`, Load 1m delta `0.66`, Temp delta `-1.36 °C`.

| Method | Mode | Status | p50 (ms) | p95 (ms) | Mean (ms) | Bytes/call | Est. Tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `browser_screenshot` | `human` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `human` | ok | 304.97 | 364.67 | 317.49 | 428415.20 | 2125.00 |
| `agent_kvm_screen_diff_only` | `human` | unavailable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot_grid` | `human` | ok | 336.75 | 421.79 | 343.52 | 571665.60 | 2125.00 |
| `ipkvm_ocr_crop` | `human` | ok | 1124.22 | 1240.61 | 1140.96 | 3881.00 | 970.00 |
| `browser_screenshot` | `hybrid` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `hybrid` | ok | 345.38 | 366.59 | 321.11 | 428415.20 | 2125.00 |
| `agent_kvm_screen_diff_only` | `hybrid` | unavailable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot_grid` | `hybrid` | ok | 303.77 | 367.98 | 316.57 | 571669.40 | 2125.00 |
| `ipkvm_ocr_crop` | `hybrid` | ok | 1166.32 | 1221.03 | 1171.91 | 3881.00 | 970.00 |
| `browser_screenshot` | `agent` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `agent` | ok | 274.25 | 333.52 | 288.22 | 428415.20 | 2125.00 |
| `agent_kvm_screen_diff_only` | `agent` | unavailable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot_grid` | `agent` | ok | 352.56 | 401.72 | 341.13 | 571665.60 | 2125.00 |
| `ipkvm_ocr_crop` | `agent` | ok | 1271.34 | 1308.35 | 1257.50 | 3881.00 | 970.00 |

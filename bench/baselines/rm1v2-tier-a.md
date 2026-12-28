# IP-KVM Efficiency Benchmark (GL-RM1V2 / RV1126BP)

## Tier A — Mode & Capture Micro-Benchmark

| Mode | CPU % | Mem Avail (MiB) | Load 1m | Temp (°C) |
| --- | ---: | ---: | ---: | ---: |
| `human` | 13.98 | 709.48 | 8.81 | 45.33 |
| `hybrid` | 13.28 | 777.18 | 8.99 | 44.70 |
| `agent` | 7.29 | 807.31 | 9.05 | 44.17 |

**Agent vs Human headroom:** CPU saved `6.69%`, RAM reclaimed `97.83 MiB`, Load 1m delta `0.24`, Temp delta `-1.16 °C`.

| Method | Mode | Status | p50 (ms) | p95 (ms) | Mean (ms) | Bytes/call | Est. Tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `browser_screenshot` | `human` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `human` | ok | 244.86 | 281.68 | 252.23 | 428415.20 | 2125.00 |
| `ipkvm_snapshot_grid` | `human` | ok | 294.37 | 362.36 | 292.78 | 571669.40 | 2125.00 |
| `ipkvm_ocr_crop` | `human` | ok | 1111.09 | 2306.77 | 1401.58 | 3881.00 | 970.00 |
| `agent_kvm_screen_diff_only` | `human` | unavailable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `browser_screenshot` | `hybrid` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `hybrid` | ok | 276.35 | 318.96 | 259.71 | 428415.20 | 2125.00 |
| `ipkvm_snapshot_grid` | `hybrid` | ok | 297.33 | 332.75 | 293.66 | 571665.60 | 2125.00 |
| `ipkvm_ocr_crop` | `hybrid` | ok | 1080.65 | 1173.29 | 1110.37 | 3881.00 | 970.00 |
| `agent_kvm_screen_diff_only` | `hybrid` | unavailable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `browser_screenshot` | `agent` | skipped_no_playwright | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `ipkvm_snapshot` | `agent` | ok | 294.12 | 338.80 | 278.17 | 428415.20 | 2125.00 |
| `ipkvm_snapshot_grid` | `agent` | ok | 297.13 | 344.65 | 283.20 | 571665.60 | 2125.00 |
| `ipkvm_ocr_crop` | `agent` | ok | 1046.58 | 1101.88 | 1054.67 | 3881.00 | 970.00 |
| `agent_kvm_screen_diff_only` | `agent` | unavailable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

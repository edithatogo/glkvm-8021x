# Upstream Issue & PR Contracts (Drafts — Review Before Posting)

Each KVM OS platform gets **one narrow issue + one narrow PR** focused on a single verified improvement. **Do NOT post externally until approved and validated against real upstream code (Tier 1B) or hardware.**

| Platform | Target Repo | Existing Open Upstream Items | Draft Contract | Verification Gate |
| --- | --- | --- | --- | --- |
| **GLKVM** | `gl-inet/glkvm` | `#183` (issue), `#184` (PR, `MERGEABLE`), `#185`/`#186` (DNS cleanup), `#187`/`#188` (`agent-plane`), `GLiNet-Community-Scripts/Issues#2` | [glkvm.md](glkvm.md) — (1) stale loopback DNS cleanup; (2) opt-in `agent-plane` | **Submitted & hardware-verified** (`kitchen-kvm` + `nas-kvm`) |
| **PiKVM** | `pikvm/kvmd` | None yet | [pikvm.md](pikvm.md) — `O_NOFOLLOW` snapshot output safety & agent health | Tier 1A sim ✅ / Tier 1B pending |
| **JetKVM** | `jetkvm/kvm` | None yet | [jetkvm.md](jetkvm.md) — headless JSON-RPC status/snapshot contract | Tier 1A sim ✅ / Tier 1B pending |
| **NanoKVM** | `sipeed/NanoKVM` | None yet | [nanokvm.md](nanokvm.md) — constant-time auth & no-redirect hardening | Tier 1A sim ✅ / Tier 1B pending |
| **TinyPilot** | `tiny-pilot/tinypilot` | None yet | [tinypilot.md](tinypilot.md) — CapsLock LED & resolution in `/api/v1/status` | Tier 1A sim ✅ / Tier 1B pending |
| **BliKVM** | `blikvm/blikvm` | None yet | [blikvm.md](blikvm.md) — `kvmd` API parity for `/api/streamer` & CapsLock LED | Tier 1A sim ✅ / Tier 1B pending |

## Submission Etiquette Gate
1. Confirm the issue doesn't duplicate an existing upstream issue/PR.
2. Run the upstream repo's own test suite on the narrow patch branch.
3. Keep each PR minimal (one concern, no unrelated formatting or repo scaffolding).
4. Include zero PII, IPs, credentials, or hostnames.

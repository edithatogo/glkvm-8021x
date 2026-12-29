# Upstream Proposals: `gl-inet/glkvm`

Status reconciled on 29 December 2026: both submissions below remain open and
unmerged. Their reported hardware observations have not been independently
qualified by this reconciliation. The
[original summary at source `398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a`](https://github.com/edithatogo/glkvm-8021x/blob/398dad6f3ddc9c507b117cb50b0d2aeabadf4e3a/docs/upstream/glkvm.md)
preserves the historical wording. Deployment-specific identifiers are omitted
from this maintained summary; historical performance and restoration claims
remain reported claims, not accepted device or firmware qualification.

## Proposal 1 — Stale ConnMan Loopback DNS Cleanup After 802.1X Switchover

- **Status:** Submitted — Issue [`gl-inet/glkvm#185`](https://github.com/gl-inet/glkvm/issues/185), PR [`gl-inet/glkvm#186`](https://github.com/gl-inet/glkvm/pull/186), observed open at head `8616e25a5c46529aad40e4566efdb4426c02f212`. Upstream maintainer acceptance remains outstanding.
- **Narrow Issue Title:** `contrib/8021x: stale ConnMan 127.0.0.1/::1 entries in /etc/resolv.conf stall DNS after wpa_supplicant switchover`
- **Narrow PR Scope:** Single-purpose helper (`contrib/8021x-dns-cleanup/strip-loopback-dns.sh`) using atomic temp-file + `mv` to remove stale `127.0.0.1`/`::1` lines left by stopped `connmand` so libc `MAXNS=3` does not block DHCP-supplied nameservers.
- **Historical verification report:** The original summary reported `sh -n`, `shellcheck -s sh`, `shfmt -d -i 2`, the helper's test suite and a live post-reboot reconnect check. It also reported an SSH banner timeout reduction from approximately 11 seconds to 1.59 seconds. This reconciliation did not obtain independently witnessed, source-bound device/firmware observations or comparable measurement conditions for those claims; they are not accepted performance or physical compatibility evidence.

## Proposal 2 — Opt-in Dual-Mode `agent-plane` Headless Control Plane

- **Status:** Submitted — Issue [`gl-inet/glkvm#187`](https://github.com/gl-inet/glkvm/issues/187), PR [`gl-inet/glkvm#188`](https://github.com/gl-inet/glkvm/pull/188), observed open at head `fcd58b9916898bd38ab64c6f02ae0e760d513fd3`. Upstream maintainer acceptance remains outstanding.
- **Narrow Issue Title:** `contrib: opt-in dual-mode agent-plane (human / hybrid / agent) for low-latency automation`
- **Narrow PR Scope:** Self-contained opt-in directory (`contrib/agent-plane/`: `agent-kvmd.py`, `agent-kvm`, `kvm-mode-ctl`, `install.sh`, `rollback.sh`, tests, and docs). Preserving ordinary human access and requesting a transition back to human mode are design requirements; the proposal does not establish that restoration or service health was achieved on every device or firmware.
- **Historical verification report:** The original summary reported local test and lint commands, `10/10` live unit/E2E tests, a `5.20 ms` average `/health` result, a wake check and zero human-mode regression. These are unverified historical assertions in this summary, not independent physical acceptance or a justified general performance claim.

The historical RM1V2 record contains a failed recovery observation. It must
remain visible alongside the contradictory zero-regression assertion; neither
an upstream submission nor a later software test resolves that conflict.
The [Q04 adjudication and owner-operated acceptance checklist](../../conductor/tracks/maturity_alignment_20261229/q04-physical-recovery.md)
requires authorized human observations of ordinary access, expected service
health and the applicable lifecycle cases, with source, artifact and firmware
identities. No new device operation or upstream submission was performed for
this documentation correction.

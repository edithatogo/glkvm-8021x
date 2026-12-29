# Dual-Mode Agentic Control Plane (`agent-plane`)

The implementation targets stock GL.iNet Comet (`GL-RM1V2` / Buildroot
`SysVinit`) service and filesystem conventions. It is intended to run alongside
the vendor interface; physical lifecycle and recovery acceptance remain held.
The historical RM1V2 report records failed human restoration and two unhealthy
services. That observation does not determine the appliance's present state.
See the [recovery adjudication and owner checklist](../conductor/tracks/maturity_alignment_20261229/q04-physical-recovery.md).

## Modes (`kvm-mode-ctl`)

The table describes implemented mode intent, not independently observed
service health on every model or firmware revision.

| Mode | Video Stack | Human Web HID | Agent Plane |
|---|---|---|---|
| `human` (default) | `gl-pion`, `janus`, `kvmd-media` active | Unlocked | Passive reads + CLI/API available |
| `hybrid` | `gl-pion`, `janus`, `kvmd-media` active | Locked (`HTTP 423`) | Primary HID owner |
| `agent` | Stops `gl-pion`, `janus`, `kvmd-media` | Locked (`HTTP 423`) | Exclusive low-overhead capture + dead-man's switch (`--ttl`, default `1800s`) |

## CLI Reference (`agent-kvm`)

Every command supports `--json` for agent consumption:

```sh
agent-kvm mode [human|hybrid|agent|status] [--ttl 1800] [--json]
agent-kvm screen [--diff-only] [--crop rx,ry,rw,rh] [--out /tmp/frame.jpg] [--json]
agent-kvm click --x 0.5 --y 0.5 [--button left] [--double] [--wait-stable] [--json]
agent-kvm type "systemctl status" [--enter] [--ignore-caps] [--wait-stable] [--json]
agent-kvm key-chord ControlLeft,AltLeft,Delete [--wait-stable] [--json]
agent-kvm atx [status|power-short|power-long|reset] [--force] [--json]
agent-kvm mount-iso netboot.xyz.iso [--json]
agent-kvm unmount-iso [--json]
```

## Guardrails

- **Restoration attempt:** Switching back to `human` clears the Nginx include, reloads Nginx after `nginx -t`, and requests restarts of `S98kvmd-media`, `S99kvmd-janus`, and `S99gl-pion`. These actions alone do not establish restored human access or healthy services.
- **Dead-man's switch:** Cron runs `kvm-mode-ctl watchdog` every minute and requests the `agent` → `human` transition if no heartbeat arrives within `ttl`. An operator must verify restored access and the expected services; the request alone does not establish recovery.
- **Destructive action gate:** `atx power-long` and `atx reset` require `--force` (`HTTP 403` otherwise).
- **CapsLock guard:** `type` refuses to paste when `keyboard.leds.caps` is `true` unless `--ignore-caps` is passed (`HTTP 409`).
- **Rollback:** `/userdata/nas-kvm-custom/agent-plane/rollback.sh`.

## Lifecycle acceptance still required

The Comet implementation binds SysV service names, nginx configuration, local
IPC and `/userdata` persistence. It is not a qualified generic Linux adapter.
The [platform track](../conductor/tracks/platform_support_20261229/plan.md)
retains provider separation and a second adapter as explicit open work.

For each proposed supported model/firmware combination, its responsible human
operator must record ordinary interface access and expected service health,
installation, expiry, restart, upgrade, rollback, removal and approved recovery.
Before that work, agree which configuration must survive each operation and
which credentials or audit data must be retained, rotated or removed. Keep
backups and raw operational evidence under restricted access; public receipts
contain sanitised identities and evidence digests only. Missing, skipped or
failed observations hold the corresponding support claim. No fixture or
successful script exit supplies these physical observations.

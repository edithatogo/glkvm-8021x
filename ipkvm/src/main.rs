use anyhow::{Result, anyhow};
use clap::{Parser, Subcommand};
use ipkvm_rs::config::{Capability, DeviceConfig, FleetConfig};
use ipkvm_rs::coords::normalized_to_hid;
use ipkvm_rs::creds::resolve_password;
use ipkvm_rs::drivers::{KvmBackend, MouseButton, build_backend};
use ipkvm_rs::operations::{CliDeviceList, list_devices};
use ipkvm_rs::policy::{
    AuditEntry, PolicyError, TimeoutError, append_audit, check_input_rate_limit, check_paste_limit,
    exit_code_for_error, now_epoch_ms, require_capability, require_confirm,
};
use ipkvm_rs::vision::{
    NormCrop, find_text_tsv_timed, frame_diff_pct, local_tesseract_ocr, render_grid_overlay,
    save_screenshot, wait_for_change, wait_until,
};
use serde_json::json;
use std::io::{self, Read};
use std::path::PathBuf;
use std::process::{Command, ExitCode};
use std::time::{Duration, Instant};

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

#[derive(Parser)]
#[command(
    name = "ipkvm",
    version,
    about = "Out-of-band CLI & MCP server for IP-KVMs"
)]
struct Cli {
    /// Path to devices.toml (defaults to ~/.config/ipkvm/devices.toml or $IPKVM_CONFIG)
    #[arg(long, global = true)]
    config: Option<PathBuf>,

    /// Target device id or alias
    #[arg(long = "kvm", short = 'd', global = true)]
    device: Option<String>,

    /// Optional directory to record redacted before/after visual replay bundles on input actions
    #[arg(long, global = true)]
    record: Option<PathBuf>,

    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    /// List configured IP-KVM devices
    List {
        /// Emit the versioned device.list JSON envelope, including configuration errors
        #[arg(long)]
        json: bool,
    },
    /// Run read-only diagnostics on config, OCR, creds, HTTPS, HID, and SSH
    Doctor,
    /// Show HDMI/streamer/HID status
    Status {
        /// Wake idle GLKVM encoder when streamer status is null
        #[arg(long)]
        wake: bool,
    },
    /// Save JPEG snapshot from HDMI capture
    Snapshot {
        out: PathBuf,
        /// Overlay a 0.1..0.9 normalized coordinate grid onto the saved JPEG
        #[arg(long)]
        grid: bool,
    },
    /// Read screen text via local Tesseract (fallback to KVM OCR)
    Ocr {
        #[arg(long)]
        crop: Option<String>,
        #[arg(long)]
        remote: bool,
    },
    /// Locate text on screen with normalized bounding boxes via Tesseract TSV
    FindText {
        text: String,
        #[arg(long)]
        crop: Option<String>,
        /// Optionally click the center of the first match (left|right|middle)
        #[arg(long)]
        click: Option<String>,
        #[arg(long, default_value_t = 1)]
        clicks: u32,
    },
    /// Wait until OCR text appears on screen
    WaitForText {
        text: String,
        #[arg(long, default_value_t = 30)]
        timeout: u64,
        #[arg(long)]
        crop: Option<String>,
    },
    /// Wait until screen changes by min-diff % and optionally settles
    WaitForChange {
        #[arg(long, default_value_t = 30)]
        timeout: u64,
        #[arg(long, default_value_t = 1.0)]
        min_diff: f64,
        #[arg(long)]
        no_settle: bool,
        #[arg(long)]
        crop: Option<String>,
    },
    /// Type text via virtual keyboard (alias for paste)
    Type {
        text: Vec<String>,
        #[arg(long)]
        ignore_caps: bool,
    },
    /// Paste text (pass '-' to read from stdin so secrets stay out of argv)
    Paste {
        text: String,
        #[arg(long)]
        ignore_caps: bool,
    },
    /// Tap a single key (e.g. Enter, Escape, Tab)
    Key { key: String },
    /// Send a key combo (e.g. ControlLeft,AltLeft,Delete)
    Shortcut { keys: String },
    /// Press and hold a key (e.g. across reboots)
    KeyHold { key: String },
    /// Release a held key
    KeyRelease { key: String },
    /// Move absolute mouse (-32768..32767)
    Move { x: i32, y: i32 },
    /// Click mouse button
    Click {
        #[arg(default_value = "left")]
        button: String,
    },
    /// Move/click/scroll using normalized coordinates (0.0..1.0)
    Mouse {
        #[arg(long)]
        rx: Option<f64>,
        #[arg(long)]
        ry: Option<f64>,
        #[arg(long)]
        click: Option<String>,
        #[arg(long, default_value_t = 1)]
        clicks: u32,
        #[arg(long)]
        scroll: Option<i32>,
    },
    /// Send Wake-on-LAN via device's configured wol_cmd
    Wol {
        #[arg(long)]
        confirm: bool,
    },
    /// Inspect or mount/unmount virtual USB media (MSD)
    Msd {
        #[command(subcommand)]
        action: MsdCmd,
    },
    /// SSH into the KVM appliance
    Ssh { args: Vec<String> },
    /// Raw /api/<path> call
    Api {
        method: String,
        path: String,
        body: Option<String>,
    },
    /// Run stdio MCP server
    Mcp,
}

#[derive(Subcommand)]
enum MsdCmd {
    List,
    Mount {
        image: String,
        #[arg(long)]
        confirm: bool,
    },
    Unmount {
        #[arg(long)]
        confirm: bool,
    },
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(err) => {
            eprintln!("Error: {err:#}");
            ExitCode::from(exit_code_for_error(&err))
        }
    }
}

fn run() -> Result<()> {
    ipkvm_rs::init_tls_provider();
    let argv0 = std::env::args().next();
    let cli = Cli::parse();

    let cfg_path = cli
        .config
        .clone()
        .unwrap_or_else(FleetConfig::default_config_path);
    if matches!(cli.cmd, Cmd::List { json: true }) {
        return run_list_json(&cfg_path);
    }
    let cfg = FleetConfig::load_from_path(&cfg_path)?;

    if matches!(cli.cmd, Cmd::List { .. }) {
        // Preserve the existing JSON array and its formatting for default callers.
        let items = serde_json::to_value(list_devices(&cfg).devices)?;
        println!("{}", serde_json::to_string_pretty(&items)?);
        return Ok(());
    }

    if matches!(cli.cmd, Cmd::Doctor) {
        return run_doctor(&cfg, &cfg_path);
    }

    if matches!(cli.cmd, Cmd::Mcp) {
        return ipkvm_rs::mcp::run_stdio(&cfg);
    }

    let dev = cfg.resolve_device(cli.device.as_deref(), argv0.as_deref())?;
    run_device_cmd(&cfg, dev, cli.cmd, cli.record.as_deref())
}

fn run_list_json(cfg_path: &std::path::Path) -> Result<()> {
    let (envelope, result) = match FleetConfig::load_from_path(cfg_path) {
        Ok(cfg) => (CliDeviceList::success(list_devices(&cfg)), Ok(())),
        Err(_) => (
            CliDeviceList::configuration_error(),
            Err(anyhow!("configuration_error")),
        ),
    };
    println!("{}", serde_json::to_string(&envelope)?);
    result
}

fn run_doctor(cfg: &FleetConfig, cfg_path: &std::path::Path) -> Result<()> {
    #[cfg(unix)]
    let cfg_mode = std::fs::metadata(cfg_path)
        .ok()
        .map(|m| format!("{:o}", m.permissions().mode() & 0o777));
    #[cfg(not(unix))]
    let cfg_mode: Option<String> = None;

    let tesseract_ok = Command::new("tesseract")
        .arg("--version")
        .output()
        .is_ok_and(|o| o.status.success());

    let mut device_reports = Vec::new();
    for dev in &cfg.devices {
        let creds_ok = resolve_password(dev).is_ok();
        let (api_ok, host, hid_connected, err_msg) = if creds_ok {
            match open_backend(dev).and_then(|b| b.status()) {
                Ok(st) => (true, Some(st.host), st.hid_connected, None),
                Err(e) => (false, None, None, Some(e.to_string())),
            }
        } else {
            (false, None, None, Some("missing credentials".to_string()))
        };
        let ssh_ok = dev.ssh_alias.as_deref().map(|alias| {
            Command::new("ssh")
                .args([
                    "-o",
                    "BatchMode=yes",
                    "-o",
                    "ConnectTimeout=5",
                    alias,
                    "true",
                ])
                .status()
                .is_ok_and(|s| s.success())
        });
        device_reports.push(json!({
            "id": dev.id,
            "driver": dev.driver.as_str(),
            "creds_ok": creds_ok,
            "api_ok": api_ok,
            "host": host,
            "hid_connected": hid_connected,
            "ssh_ok": ssh_ok,
            "error": err_msg,
        }));
    }

    println!(
        "{}",
        serde_json::to_string_pretty(&json!({
            "config_path": cfg_path.display().to_string(),
            "config_mode": cfg_mode,
            "tesseract_available": tesseract_ok,
            "devices": device_reports,
        }))?
    );
    Ok(())
}

fn open_backend(dev: &DeviceConfig) -> Result<Box<dyn KvmBackend>> {
    let pw = resolve_password(dev)?;
    build_backend(dev, pw)
}

fn parse_button(name: &str) -> MouseButton {
    match name {
        "right" => MouseButton::Right,
        "middle" => MouseButton::Middle,
        _ => MouseButton::Left,
    }
}

fn run_device_cmd(
    cfg: &FleetConfig,
    dev: &DeviceConfig,
    cmd: Cmd,
    record_dir: Option<&std::path::Path>,
) -> Result<()> {
    let start = Instant::now();
    let action_name = match &cmd {
        Cmd::Status { .. } => "status",
        Cmd::Snapshot { .. } => "snapshot",
        Cmd::Ocr { .. } => "ocr",
        Cmd::FindText { .. } => "find_text",
        Cmd::WaitForText { .. } => "wait_for_text",
        Cmd::WaitForChange { .. } => "wait_for_change",
        Cmd::Type { .. } | Cmd::Paste { .. } => "paste",
        Cmd::Key { .. } => "key",
        Cmd::Shortcut { .. } => "shortcut",
        Cmd::KeyHold { .. } => "key_hold",
        Cmd::KeyRelease { .. } => "key_release",
        Cmd::Move { .. } => "move",
        Cmd::Click { .. } => "click",
        Cmd::Mouse { .. } => "mouse",
        Cmd::Wol { .. } => "wol",
        Cmd::Msd { .. } => "msd",
        Cmd::Ssh { .. } => "ssh",
        Cmd::Api { .. } => "api",
        Cmd::List { .. } | Cmd::Doctor | Cmd::Mcp => unreachable!(),
    };

    let is_input_action = matches!(
        action_name,
        "paste" | "key" | "shortcut" | "key_hold" | "key_release" | "move" | "click" | "mouse"
    );
    let before_frame = if is_input_action && record_dir.is_some() {
        open_backend(dev).and_then(|b| b.snapshot()).ok()
    } else {
        None
    };

    let mut audit_detail: Option<String> = None;
    let result: Result<Option<String>> = match cmd {
        Cmd::Status { wake } => {
            require_capability(dev, cfg, Capability::Read)?;
            let status = open_backend(dev)?.status_with_wake(wake)?;
            audit_detail = Some(format!("signal_state={:?}", status.signal_state));
            println!("{}", serde_json::to_string_pretty(&status)?);
            Ok(None)
        }
        Cmd::Snapshot { out, grid } => {
            require_capability(dev, cfg, Capability::Read)?;
            let raw = open_backend(dev)?.snapshot()?;
            let bytes = if grid {
                render_grid_overlay(&raw)?
            } else {
                raw
            };
            std::fs::write(&out, &bytes)?;
            println!("Saved {} bytes to {}", bytes.len(), out.display());
            Ok(Some(out.display().to_string()))
        }
        Cmd::Ocr { crop, remote } => {
            require_capability(dev, cfg, Capability::Read)?;
            let backend = open_backend(dev)?;
            if remote {
                println!("{}", serde_json::to_string_pretty(&backend.ocr_remote()?)?);
                return Ok(());
            }
            let crop_box = match crop {
                Some(ref s) => Some(NormCrop::parse(s)?),
                None => None,
            };
            let bytes = backend.snapshot()?;
            if let Some(text) = local_tesseract_ocr(&bytes, crop_box)? {
                print!("{text}");
            } else {
                println!("{}", serde_json::to_string_pretty(&backend.ocr_remote()?)?);
            }
            Ok(None)
        }
        Cmd::FindText {
            text,
            crop,
            click,
            clicks,
        } => {
            require_capability(dev, cfg, Capability::Read)?;
            if click.is_some() {
                require_capability(dev, cfg, Capability::Input)?;
            }
            let crop_box = match crop {
                Some(ref s) => Some(NormCrop::parse(s)?),
                None => None,
            };
            let backend = open_backend(dev)?;
            let t_fetch = std::time::Instant::now();
            let bytes = backend.snapshot()?;
            let fetch_ms = t_fetch.elapsed().as_secs_f64() * 1000.0;
            let (matches, ocr_t) = find_text_tsv_timed(&bytes, &text, crop_box)?;
            let has_crop = crop_box.is_some();
            audit_detail = Some(format!(
                "fetch_ms={:.1} decode_ms={:.1} tesseract_ms={:.1} parse_ms={:.1} crop={has_crop} hits={}",
                fetch_ms,
                ocr_t.decode_crop_ms,
                ocr_t.tesseract_ms,
                ocr_t.parse_ms,
                matches.len()
            ));
            if std::env::var_os("IPKVM_TIMINGS").is_some() {
                let total_ms =
                    fetch_ms + ocr_t.decode_crop_ms + ocr_t.tesseract_ms + ocr_t.parse_ms;
                eprintln!(
                    "{}",
                    serde_json::json!({
                        "fetch_ms": (fetch_ms * 100.0).round() / 100.0,
                        "decode_crop_ms": (ocr_t.decode_crop_ms * 100.0).round() / 100.0,
                        "tesseract_ms": (ocr_t.tesseract_ms * 100.0).round() / 100.0,
                        "parse_ms": (ocr_t.parse_ms * 100.0).round() / 100.0,
                        "total_ms": (total_ms * 100.0).round() / 100.0,
                    })
                );
            }
            if let (Some(ref btn), Some(first)) = (click, matches.first()) {
                let (rx, ry) = first.center();
                let (x, y) = normalized_to_hid(rx, ry)?;
                backend.mouse_move_abs(x, y)?;
                backend.mouse_button(parse_button(btn), clicks)?;
            }
            println!("{}", serde_json::to_string_pretty(&matches)?);
            Ok(None)
        }
        Cmd::WaitForText {
            text,
            timeout,
            crop,
        } => {
            require_capability(dev, cfg, Capability::Read)?;
            let crop_box = match crop {
                Some(ref s) => Some(NormCrop::parse(s)?),
                None => None,
            };
            let backend = open_backend(dev)?;
            let found = wait_until(Duration::from_secs(timeout), Duration::from_secs(1), || {
                let bytes = backend.snapshot()?;
                let ocr = match local_tesseract_ocr(&bytes, crop_box)? {
                    Some(t) => t,
                    None => backend.ocr_remote()?.to_string(),
                };
                Ok(ocr.contains(&text))
            })?;
            let bytes = backend.snapshot()?;
            let shot = save_screenshot(
                &cfg.output_dir(),
                &dev.id,
                &bytes,
                cfg.defaults.keep_screenshots,
            )?;
            println!(
                "{}",
                serde_json::to_string_pretty(&json!({
                    "matched": found,
                    "screenshot": shot.display().to_string()
                }))?
            );
            if !found {
                return Err(TimeoutError("timed out waiting for text".to_string()).into());
            }
            Ok(Some(shot.display().to_string()))
        }
        Cmd::WaitForChange {
            timeout,
            min_diff,
            no_settle,
            crop,
        } => {
            require_capability(dev, cfg, Capability::Read)?;
            let crop_box = match crop {
                Some(ref s) => Some(NormCrop::parse(s)?),
                None => None,
            };
            let backend = open_backend(dev)?;
            let baseline = backend.snapshot()?;
            let ch = wait_for_change(
                baseline,
                Duration::from_secs(timeout),
                Duration::from_millis(500),
                min_diff,
                !no_settle,
                crop_box,
                || backend.snapshot(),
            )?;
            let shot = save_screenshot(
                &cfg.output_dir(),
                &dev.id,
                &ch.final_frame,
                cfg.defaults.keep_screenshots,
            )?;
            println!(
                "{}",
                serde_json::to_string_pretty(&json!({
                    "changed": ch.changed,
                    "settled": ch.settled,
                    "max_diff_pct": ch.max_diff_pct,
                    "elapsed_ms": ch.elapsed_ms,
                    "screenshot": shot.display().to_string()
                }))?
            );
            Ok(Some(shot.display().to_string()))
        }
        Cmd::Type { text, ignore_caps } => {
            require_capability(dev, cfg, Capability::Input)?;
            check_input_rate_limit(
                &cfg.audit_log_path(),
                &dev.id,
                cfg.defaults.max_inputs_per_minute,
            )?;
            let joined = text.join(" ");
            check_paste_limit(&joined, cfg.defaults.max_paste_chars)?;
            let backend = open_backend(dev)?;
            if !ignore_caps && backend.status()?.caps_lock == Some(true) {
                return Err(PolicyError(
                    "CapsLock is ON on target host; toggle CapsLock or pass --ignore-caps"
                        .to_string(),
                )
                .into());
            }
            let res = backend.paste_text(&joined)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Paste { text, ignore_caps } => {
            require_capability(dev, cfg, Capability::Input)?;
            check_input_rate_limit(
                &cfg.audit_log_path(),
                &dev.id,
                cfg.defaults.max_inputs_per_minute,
            )?;
            let body = if text == "-" {
                let mut buf = String::new();
                io::stdin().read_to_string(&mut buf)?;
                buf
            } else {
                text
            };
            check_paste_limit(&body, cfg.defaults.max_paste_chars)?;
            let backend = open_backend(dev)?;
            if !ignore_caps && backend.status()?.caps_lock == Some(true) {
                return Err(PolicyError(
                    "CapsLock is ON on target host; toggle CapsLock or pass --ignore-caps"
                        .to_string(),
                )
                .into());
            }
            let res = backend.paste_text(&body)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Key { key } => {
            require_capability(dev, cfg, Capability::Input)?;
            check_input_rate_limit(
                &cfg.audit_log_path(),
                &dev.id,
                cfg.defaults.max_inputs_per_minute,
            )?;
            let res = open_backend(dev)?.key_tap(&key)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Shortcut { keys } => {
            require_capability(dev, cfg, Capability::Input)?;
            check_input_rate_limit(
                &cfg.audit_log_path(),
                &dev.id,
                cfg.defaults.max_inputs_per_minute,
            )?;
            let parts: Vec<String> = keys.split(',').map(|s| s.trim().to_string()).collect();
            let res = open_backend(dev)?.shortcut(&parts)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::KeyHold { key } => {
            require_capability(dev, cfg, Capability::Input)?;
            let res = open_backend(dev)?.key_state(&key, true)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::KeyRelease { key } => {
            require_capability(dev, cfg, Capability::Input)?;
            let res = open_backend(dev)?.key_state(&key, false)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Move { x, y } => {
            require_capability(dev, cfg, Capability::Input)?;
            let res = open_backend(dev)?.mouse_move_abs(x, y)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Click { button } => {
            require_capability(dev, cfg, Capability::Input)?;
            let res = open_backend(dev)?.mouse_button(parse_button(&button), 1)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Mouse {
            rx,
            ry,
            click,
            clicks,
            scroll,
        } => {
            require_capability(dev, cfg, Capability::Input)?;
            let backend = open_backend(dev)?;
            if let (Some(x_norm), Some(y_norm)) = (rx, ry) {
                let (x, y) = normalized_to_hid(x_norm, y_norm)?;
                backend.mouse_move_abs(x, y)?;
            }
            if let Some(ref btn) = click {
                backend.mouse_button(parse_button(btn), clicks)?;
            }
            if let Some(dy) = scroll {
                backend.mouse_wheel(dy)?;
            }
            println!("{}", json!({ "ok": true }));
            Ok(None)
        }
        Cmd::Wol { confirm } => {
            require_capability(dev, cfg, Capability::Power)?;
            require_confirm("wol", confirm)?;
            let ssh = dev
                .ssh_alias
                .as_deref()
                .ok_or_else(|| anyhow!("device '{}' has no ssh_alias", dev.id))?;
            let wol = dev
                .wol_cmd
                .as_deref()
                .ok_or_else(|| anyhow!("device '{}' has no wol_cmd", dev.id))?;
            let status = Command::new("ssh").args([ssh, wol]).status()?;
            if !status.success() {
                return Err(anyhow!("wol_cmd exited with {status}"));
            }
            Ok(None)
        }
        Cmd::Msd { action } => match action {
            MsdCmd::List => {
                require_capability(dev, cfg, Capability::Read)?;
                let res = open_backend(dev)?.msd_list()?;
                println!("{}", serde_json::to_string_pretty(&res)?);
                Ok(None)
            }
            MsdCmd::Mount { image, confirm } => {
                require_capability(dev, cfg, Capability::Power)?;
                require_confirm("msd mount", confirm)?;
                let res = open_backend(dev)?.msd_mount(&image)?;
                println!("{}", serde_json::to_string_pretty(&res)?);
                Ok(None)
            }
            MsdCmd::Unmount { confirm } => {
                require_capability(dev, cfg, Capability::Power)?;
                require_confirm("msd unmount", confirm)?;
                let res = open_backend(dev)?.msd_unmount()?;
                println!("{}", serde_json::to_string_pretty(&res)?);
                Ok(None)
            }
        },
        Cmd::Ssh { args } => {
            let ssh = dev
                .ssh_alias
                .as_deref()
                .ok_or_else(|| anyhow!("device '{}' has no ssh_alias", dev.id))?;
            let status = Command::new("ssh").arg(ssh).args(&args).status()?;
            if !status.success() {
                return Err(anyhow!("ssh exited with {status}"));
            }
            Ok(None)
        }
        Cmd::Api { method, path, body } => {
            let res = open_backend(dev)?.raw_api(&method, &path, body.as_deref())?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::List { .. } | Cmd::Doctor | Cmd::Mcp => unreachable!(),
    };

    let (ok, shot) = match &result {
        Ok(s) => (true, s.as_deref()),
        Err(_) => (false, None),
    };
    if let (Some(rdir), true) = (record_dir, is_input_action) {
        let ts = now_epoch_ms();
        let _ = std::fs::create_dir_all(rdir);
        let before_path = before_frame.as_ref().map(|b| {
            let p = rdir.join(format!("step-{ts}-before.jpg"));
            let _ = std::fs::write(&p, b);
            p
        });
        let after_frame = open_backend(dev).and_then(|b| b.snapshot()).ok();
        let after_path = after_frame.as_ref().map(|a| {
            let p = rdir.join(format!("step-{ts}-after.jpg"));
            let _ = std::fs::write(&p, a);
            p
        });
        let diff_pct = match (&before_frame, &after_frame) {
            (Some(b), Some(a)) => frame_diff_pct(b, a).ok(),
            _ => None,
        };
        let meta = json!({
            "ts_epoch_ms": ts,
            "device": dev.id,
            "action": action_name,
            "ok": ok,
            "diff_pct": diff_pct,
            "before": before_path.map(|p| p.display().to_string()),
            "after": after_path.map(|p| p.display().to_string()),
        });
        let _ = std::fs::write(
            rdir.join(format!("step-{ts}.json")),
            serde_json::to_string_pretty(&meta).unwrap_or_default(),
        );
    }
    let _ = append_audit(
        &cfg.audit_log_path(),
        &AuditEntry {
            ts_epoch_ms: now_epoch_ms(),
            device: &dev.id,
            action: action_name,
            ok,
            duration_ms: start.elapsed().as_millis(),
            detail: audit_detail.as_deref(),
            screenshot: shot,
            prev_hash: None,
            entry_hash: None,
        },
    );
    result.map(|_| ())
}

use anyhow::{anyhow, Result};
use clap::{Parser, Subcommand};
use ipkvm_rs::config::{Capability, DeviceConfig, FleetConfig};
use ipkvm_rs::coords::normalized_to_hid;
use ipkvm_rs::creds::resolve_password;
use ipkvm_rs::drivers::{build_backend, KvmBackend, MouseButton};
use ipkvm_rs::policy::{
    append_audit, now_epoch_ms, require_capability, require_confirm, AuditEntry,
};
use ipkvm_rs::vision::{local_tesseract_ocr, save_screenshot, wait_until, NormCrop};
use serde_json::json;
use std::io::{self, Read};
use std::path::PathBuf;
use std::process::Command;
use std::time::{Duration, Instant};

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

    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Subcommand)]
enum Cmd {
    /// List configured IP-KVM devices
    List,
    /// Show HDMI/streamer/HID status
    Status,
    /// Save JPEG snapshot from HDMI capture
    Snapshot { out: PathBuf },
    /// Read screen text via local Tesseract (fallback to KVM OCR)
    Ocr {
        #[arg(long)]
        crop: Option<String>,
        #[arg(long)]
        remote: bool,
    },
    /// Wait until OCR text appears on screen
    WaitForText {
        text: String,
        #[arg(long, default_value_t = 30)]
        timeout: u64,
        #[arg(long)]
        crop: Option<String>,
    },
    /// Type text via virtual keyboard (alias for paste)
    Type { text: Vec<String> },
    /// Paste text (pass '-' to read from stdin so secrets stay out of argv)
    Paste { text: String },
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

fn main() -> Result<()> {
    ipkvm_rs::init_tls_provider();
    let argv0 = std::env::args().next();
    let cli = Cli::parse();

    let cfg = match cli.config {
        Some(path) => FleetConfig::load_from_path(&path)?,
        None => FleetConfig::load_default()?,
    };

    if matches!(cli.cmd, Cmd::List) {
        let items: Vec<_> = cfg
            .devices
            .iter()
            .map(|d| {
                json!({
                    "id": d.id,
                    "driver": d.driver.as_str(),
                    "aliases": d.aliases,
                    "hosts": d.hosts,
                    "capabilities": d.effective_capabilities(&cfg.defaults)
                })
            })
            .collect();
        println!("{}", serde_json::to_string_pretty(&items)?);
        return Ok(());
    }

    if matches!(cli.cmd, Cmd::Mcp) {
        return ipkvm_rs::mcp::run_stdio(&cfg);
    }

    let dev = cfg.resolve_device(cli.device.as_deref(), argv0.as_deref())?;
    run_device_cmd(&cfg, dev, cli.cmd)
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

fn run_device_cmd(cfg: &FleetConfig, dev: &DeviceConfig, cmd: Cmd) -> Result<()> {
    let start = Instant::now();
    let action_name = match &cmd {
        Cmd::Status => "status",
        Cmd::Snapshot { .. } => "snapshot",
        Cmd::Ocr { .. } => "ocr",
        Cmd::WaitForText { .. } => "wait_for_text",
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
        Cmd::List | Cmd::Mcp => unreachable!(),
    };

    let result: Result<Option<String>> = match cmd {
        Cmd::Status => {
            require_capability(dev, cfg, Capability::Read)?;
            let status = open_backend(dev)?.status()?;
            println!("{}", serde_json::to_string_pretty(&status)?);
            Ok(None)
        }
        Cmd::Snapshot { out } => {
            require_capability(dev, cfg, Capability::Read)?;
            let bytes = open_backend(dev)?.snapshot()?;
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
                let ocr = local_tesseract_ocr(&bytes, crop_box)?.unwrap_or_default();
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
                return Err(anyhow!("timed out waiting for text"));
            }
            Ok(Some(shot.display().to_string()))
        }
        Cmd::Type { text } => {
            require_capability(dev, cfg, Capability::Input)?;
            let joined = text.join(" ");
            let res = open_backend(dev)?.paste_text(&joined)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Paste { text } => {
            require_capability(dev, cfg, Capability::Input)?;
            let body = if text == "-" {
                let mut buf = String::new();
                io::stdin().read_to_string(&mut buf)?;
                buf
            } else {
                text
            };
            let res = open_backend(dev)?.paste_text(&body)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Key { key } => {
            require_capability(dev, cfg, Capability::Input)?;
            let res = open_backend(dev)?.key_tap(&key)?;
            println!("{}", serde_json::to_string_pretty(&res)?);
            Ok(None)
        }
        Cmd::Shortcut { keys } => {
            require_capability(dev, cfg, Capability::Input)?;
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
        Cmd::List | Cmd::Mcp => unreachable!(),
    };

    let (ok, shot) = match &result {
        Ok(s) => (true, s.as_deref()),
        Err(_) => (false, None),
    };
    let _ = append_audit(
        &cfg.audit_log_path(),
        &AuditEntry {
            ts_epoch_ms: now_epoch_ms(),
            device: &dev.id,
            action: action_name,
            ok,
            duration_ms: start.elapsed().as_millis(),
            detail: None,
            screenshot: shot,
        },
    );
    result.map(|_| ())
}

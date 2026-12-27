use crate::config::{Capability, DeviceConfig, FleetConfig};
use anyhow::{Context, Result};
use serde::Serialize;
use serde_json::Value;
use std::fmt;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::Path;
use std::time::{SystemTime, UNIX_EPOCH};

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

/// Deterministic error category mapped to stable CLI exit codes.
#[derive(Debug)]
pub struct PolicyError(pub String);

impl fmt::Display for PolicyError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.0)
    }
}

impl std::error::Error for PolicyError {}

#[derive(Debug)]
pub struct TimeoutError(pub String);

impl fmt::Display for TimeoutError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.0)
    }
}

impl std::error::Error for TimeoutError {}

pub fn exit_code_for_error(err: &anyhow::Error) -> u8 {
    if err.downcast_ref::<PolicyError>().is_some() {
        3
    } else if err.downcast_ref::<TimeoutError>().is_some() {
        2
    } else {
        1
    }
}

pub fn require_capability(dev: &DeviceConfig, cfg: &FleetConfig, needed: Capability) -> Result<()> {
    let caps = dev.effective_capabilities(&cfg.defaults);
    if caps.contains(&needed) {
        Ok(())
    } else {
        Err(PolicyError(format!(
            "Device '{}' lacks required capability '{:?}'",
            dev.id, needed
        ))
        .into())
    }
}

pub fn require_confirm(action: &str, confirmed: bool) -> Result<()> {
    if confirmed {
        Ok(())
    } else {
        Err(PolicyError(format!(
            "Action '{action}' requires explicit confirmation (--confirm / confirm=true)"
        ))
        .into())
    }
}

pub fn check_paste_limit(text: &str, max_chars: usize) -> Result<()> {
    if max_chars == 0 {
        return Ok(());
    }
    let count = text.chars().count();
    if count > max_chars {
        return Err(PolicyError(format!(
            "Paste length {count} exceeds max_paste_chars ({max_chars})"
        ))
        .into());
    }
    Ok(())
}

pub fn check_input_rate_limit(audit_path: &Path, device: &str, max_per_min: usize) -> Result<()> {
    if max_per_min == 0 || !audit_path.exists() {
        return Ok(());
    }
    let raw = match fs::read_to_string(audit_path) {
        Ok(s) => s,
        Err(_) => return Ok(()),
    };
    let cutoff = now_epoch_ms().saturating_sub(60_000);
    let recent = raw
        .lines()
        .filter_map(|line| serde_json::from_str::<Value>(line).ok())
        .filter(|v| {
            let ts = v.get("ts_epoch_ms").and_then(Value::as_u64).unwrap_or(0) as u128;
            let dev = v.get("device").and_then(Value::as_str).unwrap_or("");
            let act = v.get("action").and_then(Value::as_str).unwrap_or("");
            ts >= cutoff
                && dev == device
                && matches!(
                    act,
                    "paste"
                        | "key"
                        | "shortcut"
                        | "key_hold"
                        | "key_release"
                        | "move"
                        | "click"
                        | "mouse"
                        | "kvm_paste"
                        | "kvm_keystroke"
                        | "kvm_key_hold"
                        | "kvm_key_release"
                        | "kvm_mouse"
                )
        })
        .count();
    if recent >= max_per_min {
        return Err(PolicyError(format!(
            "Input rate limit exceeded for '{device}': {recent}/{max_per_min} actions in the last 60s"
        ))
        .into());
    }
    Ok(())
}

#[derive(Debug, Serialize)]
pub struct AuditEntry<'a> {
    pub ts_epoch_ms: u128,
    pub device: &'a str,
    pub action: &'a str,
    pub ok: bool,
    pub duration_ms: u128,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub detail: Option<&'a str>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub screenshot: Option<&'a str>,
}

/// Append a metadata-only JSONL audit line (chmod 0600).
/// Callers must never pass passwords, paste text, or printable keystrokes in `detail`.
pub fn append_audit(path: &Path, entry: &AuditEntry<'_>) -> Result<()> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)
            .with_context(|| format!("failed to create audit dir {}", parent.display()))?;
    }
    let mut file = OpenOptions::new()
        .create(true)
        .append(true)
        .open(path)
        .with_context(|| format!("failed to open audit log {}", path.display()))?;
    #[cfg(unix)]
    {
        let _ = fs::set_permissions(path, fs::Permissions::from_mode(0o600));
    }
    let line = serde_json::to_string(entry)?;
    writeln!(file, "{line}")?;
    Ok(())
}

pub fn now_epoch_ms() -> u128 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_millis())
        .unwrap_or(0)
}

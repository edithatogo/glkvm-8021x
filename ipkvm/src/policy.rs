use crate::config::{Capability, DeviceConfig, FleetConfig};
use anyhow::{anyhow, Context, Result};
use serde::Serialize;
use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::Path;
use std::time::{SystemTime, UNIX_EPOCH};

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

pub fn require_capability(dev: &DeviceConfig, cfg: &FleetConfig, needed: Capability) -> Result<()> {
    let caps = dev.effective_capabilities(&cfg.defaults);
    if caps.contains(&needed) {
        Ok(())
    } else {
        Err(anyhow!(
            "Device '{}' lacks required capability '{:?}'",
            dev.id,
            needed
        ))
    }
}

pub fn require_confirm(action: &str, confirmed: bool) -> Result<()> {
    if confirmed {
        Ok(())
    } else {
        Err(anyhow!(
            "Action '{action}' requires explicit confirmation (--confirm / confirm=true)"
        ))
    }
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

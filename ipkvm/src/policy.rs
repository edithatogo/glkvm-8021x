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
    if caps.iter().any(|held| held.satisfies(needed)) {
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
    #[serde(skip_serializing_if = "Option::is_none")]
    pub prev_hash: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub entry_hash: Option<String>,
}

fn read_last_audit_hash(path: &Path) -> String {
    let genesis = "0".repeat(64);
    let Ok(raw) = fs::read_to_string(path) else {
        return genesis;
    };
    raw.lines()
        .rev()
        .find_map(|line| {
            serde_json::from_str::<Value>(line).ok().and_then(|v| {
                v.get("entry_hash")
                    .and_then(Value::as_str)
                    .map(str::to_string)
            })
        })
        .unwrap_or(genesis)
}

pub fn compute_audit_entry_hash(prev_hash: &str, payload: &Value) -> String {
    let canonical = serde_json::to_string(payload).unwrap_or_default();
    crate::tls::sha256_hex(format!("{prev_hash}\n{canonical}").as_bytes())
}

/// Verify integrity of a hash-chained JSONL audit log.
pub fn verify_audit_chain(path: &Path) -> Result<bool> {
    if !path.exists() {
        return Ok(true);
    }
    let raw = fs::read_to_string(path)?;
    let mut expected_prev = "0".repeat(64);
    for line in raw.lines().filter(|l| !l.trim().is_empty()) {
        let mut obj: Value = serde_json::from_str(line)?;
        let Some(prev) = obj
            .get("prev_hash")
            .and_then(Value::as_str)
            .map(str::to_string)
        else {
            return Ok(false);
        };
        let Some(recorded) = obj
            .get("entry_hash")
            .and_then(Value::as_str)
            .map(str::to_string)
        else {
            return Ok(false);
        };
        if prev != expected_prev {
            return Ok(false);
        }
        if let Some(map) = obj.as_object_mut() {
            map.remove("entry_hash");
        }
        let actual = compute_audit_entry_hash(&prev, &obj);
        if actual != recorded {
            return Ok(false);
        }
        expected_prev = recorded;
    }
    Ok(true)
}

/// Append a tamper-evident metadata-only JSONL audit line (chmod 0600, SHA-256 hash chain).
/// Callers must never pass passwords, paste text, or printable keystrokes in `detail`.
pub fn append_audit(path: &Path, entry: &AuditEntry<'_>) -> Result<()> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent)
            .with_context(|| format!("failed to create audit dir {}", parent.display()))?;
    }
    let prev_hash = read_last_audit_hash(path);
    let mut value = serde_json::to_value(entry)?;
    if let Some(map) = value.as_object_mut() {
        map.insert("prev_hash".to_string(), Value::String(prev_hash.clone()));
        map.remove("entry_hash");
    }
    let entry_hash = compute_audit_entry_hash(&prev_hash, &value);
    if let Some(map) = value.as_object_mut() {
        map.insert("entry_hash".to_string(), Value::String(entry_hash));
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
    let line = serde_json::to_string(&value)?;
    writeln!(file, "{line}")?;
    Ok(())
}

pub fn now_epoch_ms() -> u128 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_millis())
        .unwrap_or(0)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn capability_five_tier_backward_compat() {
        assert!(Capability::Read.satisfies(Capability::Observe));
        assert!(Capability::Input.satisfies(Capability::Operate));
        assert!(Capability::Power.satisfies(Capability::Destroy));
        assert!(!Capability::Observe.satisfies(Capability::Destroy));
        assert!(!Capability::Operate.satisfies(Capability::Mutate));
    }

    #[test]
    fn audit_chain_edge_cases() {
        let dir = std::env::temp_dir().join(format!("ipkvm_audit_edge_{}", now_epoch_ms()));
        let _ = fs::create_dir_all(&dir);
        // Missing file verifies as true; genesis hash used when log absent.
        let missing = dir.join("missing.jsonl");
        assert!(verify_audit_chain(&missing).unwrap());
        assert_eq!(read_last_audit_hash(&missing), "0".repeat(64));
        // Legacy lines without hashes fail verification (fail closed).
        let legacy = dir.join("legacy.jsonl");
        fs::write(&legacy, "{\"action\":\"x\"}\n").unwrap();
        assert!(!verify_audit_chain(&legacy).unwrap());
        // prev_hash present but entry_hash missing fails.
        let partial = dir.join("partial.jsonl");
        fs::write(
            &partial,
            format!("{{\"prev_hash\":\"{}\"}}\n", "0".repeat(64)),
        )
        .unwrap();
        assert!(!verify_audit_chain(&partial).unwrap());
        // Wrong prev_hash fails.
        let wrong = dir.join("wrong.jsonl");
        fs::write(&wrong, "{\"prev_hash\":\"abc\",\"entry_hash\":\"def\"}\n").unwrap();
        assert!(!verify_audit_chain(&wrong).unwrap());
        // Appending after a non-JSON trailing line still chains from the last good hash.
        let log = dir.join("mixed.jsonl");
        let entry = AuditEntry {
            ts_epoch_ms: 1,
            device: "nas",
            action: "status",
            ok: true,
            duration_ms: 1,
            detail: None,
            screenshot: None,
            prev_hash: None,
            entry_hash: None,
        };
        append_audit(&log, &entry).unwrap();
        let first = read_last_audit_hash(&log);
        assert_ne!(first, "0".repeat(64));
        let mut f = OpenOptions::new().append(true).open(&log).unwrap();
        writeln!(f, "not-json").unwrap();
        assert_eq!(read_last_audit_hash(&log), first);
        // Capability checks cross-map legacy and 5-tier names.
        assert!(Capability::Observe.satisfies(Capability::Read));
        assert!(Capability::Operate.satisfies(Capability::Input));
        assert!(Capability::Destroy.satisfies(Capability::Power));
        assert!(Capability::Interrupt.satisfies(Capability::Power));
        assert!(!Capability::Mutate.satisfies(Capability::Destroy));
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn audit_chain_detects_tampering() {
        let dir = std::env::temp_dir().join(format!("ipkvm_audit_test_{}", now_epoch_ms()));
        let _ = fs::create_dir_all(&dir);
        let log = dir.join("audit.jsonl");
        let e1 = AuditEntry {
            ts_epoch_ms: 1,
            device: "nas",
            action: "status",
            ok: true,
            duration_ms: 5,
            detail: None,
            screenshot: None,
            prev_hash: None,
            entry_hash: None,
        };
        let e2 = AuditEntry {
            ts_epoch_ms: 2,
            device: "nas",
            action: "click",
            ok: true,
            duration_ms: 12,
            detail: None,
            screenshot: None,
            prev_hash: None,
            entry_hash: None,
        };
        append_audit(&log, &e1).unwrap();
        append_audit(&log, &e2).unwrap();
        assert!(verify_audit_chain(&log).unwrap());
        let tampered = fs::read_to_string(&log).unwrap().replace("click", "reset");
        fs::write(&log, tampered).unwrap();
        assert!(!verify_audit_chain(&log).unwrap());
        let _ = fs::remove_dir_all(&dir);
    }
}

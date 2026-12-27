use crate::config::{expand_tilde, DeviceConfig};
use anyhow::{anyhow, Context, Result};
use std::fs;
use std::path::Path;
use std::process::Command;

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

/// Resolve device password in order: `$KVM_PASSWORD` -> macOS Keychain -> `password_file` (`0600`).
pub fn resolve_password(dev: &DeviceConfig) -> Result<String> {
    if let Ok(pw) = std::env::var("KVM_PASSWORD") {
        if !pw.is_empty() {
            return Ok(pw);
        }
    }

    if let Some(service) = &dev.keychain_service {
        if cfg!(target_os = "macos") {
            if let Ok(pw) = read_macos_keychain(&dev.user, service) {
                return Ok(pw);
            }
        }
    }

    if let Some(file) = &dev.password_file {
        let path = expand_tilde(file);
        return read_secret_file(&path);
    }

    Err(anyhow!(
        "No credentials found for device '{}'. Set KVM_PASSWORD, keychain_service, or password_file (0600).",
        dev.id
    ))
}

pub fn read_secret_file(path: &Path) -> Result<String> {
    let meta = fs::metadata(path)
        .with_context(|| format!("failed to stat password file {}", path.display()))?;
    #[cfg(unix)]
    {
        let mode = meta.permissions().mode() & 0o777;
        if mode & 0o077 != 0 {
            return Err(anyhow!(
                "Refusing to read password file {} with insecure permissions {:o} (must be 600).",
                path.display(),
                mode
            ));
        }
    }
    let content = fs::read_to_string(path)
        .with_context(|| format!("failed to read password file {}", path.display()))?;
    let trimmed = content.trim_end_matches(['\r', '\n']).to_string();
    if trimmed.is_empty() {
        return Err(anyhow!("password file {} is empty", path.display()));
    }
    Ok(trimmed)
}

fn read_macos_keychain(account: &str, service: &str) -> Result<String> {
    let out = Command::new("security")
        .args(["find-generic-password", "-a", account, "-s", service, "-w"])
        .output()
        .context("failed to run macOS security CLI")?;
    if !out.status.success() {
        return Err(anyhow!(
            "Keychain lookup failed for service '{service}', account '{account}'"
        ));
    }
    let pw = String::from_utf8_lossy(&out.stdout)
        .trim_end_matches(['\r', '\n'])
        .to_string();
    if pw.is_empty() {
        return Err(anyhow!("Keychain returned empty password"));
    }
    Ok(pw)
}

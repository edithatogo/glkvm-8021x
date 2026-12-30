use crate::config::{DeviceConfig, expand_tilde};
use anyhow::{Context, Result, anyhow};
use std::fs::OpenOptions;
use std::io::Read;
use std::path::Path;
use std::process::Command;
use zeroize::Zeroizing;

#[cfg(unix)]
use std::os::unix::fs::{OpenOptionsExt, PermissionsExt};

/// Resolve device password in order: `$KVM_PASSWORD` -> macOS Keychain -> `password_file` (`0600`).
pub fn resolve_password(dev: &DeviceConfig) -> Result<Zeroizing<String>> {
    if let Ok(pw) = std::env::var("KVM_PASSWORD") {
        let pw = Zeroizing::new(pw);
        if !pw.is_empty() {
            return Ok(pw);
        }
    }

    if let Some(pw) = keychain_password(dev, cfg!(target_os = "macos"), read_macos_keychain) {
        return Ok(pw);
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

fn keychain_password(
    dev: &DeviceConfig,
    platform_enabled: bool,
    lookup: impl FnOnce(&str, &str) -> Result<Zeroizing<String>>,
) -> Option<Zeroizing<String>> {
    let service = dev.keychain_service.as_deref()?;
    if !platform_enabled {
        return None;
    }
    lookup(&dev.user, service).ok()
}

pub fn read_secret_file(path: &Path) -> Result<Zeroizing<String>> {
    let mut opts = OpenOptions::new();
    opts.read(true);
    #[cfg(unix)]
    opts.custom_flags(libc::O_NOFOLLOW);

    let mut file = opts
        .open(path)
        .with_context(|| format!("failed to open password file {}", path.display()))?;
    let meta = file
        .metadata()
        .with_context(|| format!("failed to stat password file {}", path.display()))?;
    #[cfg(unix)]
    {
        if !meta.file_type().is_file() {
            return Err(anyhow!(
                "Refusing to read password file {} because it is not a regular file.",
                path.display()
            ));
        }
        let mode = meta.permissions().mode() & 0o777;
        if mode & 0o077 != 0 {
            return Err(anyhow!(
                "Refusing to read password file {} with insecure permissions {:o} (must be 600).",
                path.display(),
                mode
            ));
        }
    }
    let mut content = Zeroizing::new(String::new());
    file.read_to_string(&mut content)
        .with_context(|| format!("failed to read password file {}", path.display()))?;
    let trimmed = Zeroizing::new(content.trim_end_matches(['\r', '\n']).to_string());
    if trimmed.is_empty() {
        return Err(anyhow!("password file {} is empty", path.display()));
    }
    Ok(trimmed)
}

fn read_macos_keychain(account: &str, service: &str) -> Result<Zeroizing<String>> {
    let out = Command::new("security")
        .args(["find-generic-password", "-a", account, "-s", service, "-w"])
        .output()
        .context("failed to run macOS security CLI")?;
    if !out.status.success() {
        return Err(anyhow!(
            "Keychain lookup failed for service '{service}', account '{account}'"
        ));
    }
    let stdout = Zeroizing::new(out.stdout);
    let pw = Zeroizing::new(
        String::from_utf8_lossy(&stdout)
            .trim_end_matches(['\r', '\n'])
            .to_string(),
    );
    if pw.is_empty() {
        return Err(anyhow!("Keychain returned empty password"));
    }
    Ok(pw)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

    #[cfg(unix)]
    #[test]
    fn rejects_symlink_secret_file() {
        let dir = std::env::temp_dir().join(format!("ipkvm-creds-test-{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let target = dir.join("secret.txt");
        let link = dir.join("secret.link");
        fs::write(&target, "hunter2\n").unwrap();
        fs::set_permissions(&target, fs::Permissions::from_mode(0o600)).unwrap();
        std::os::unix::fs::symlink(&target, &link).unwrap();
        assert!(read_secret_file(&link).is_err());
        let _ = fs::remove_dir_all(&dir);
    }

    fn fixture_device(service: Option<&str>) -> DeviceConfig {
        DeviceConfig {
            id: "credential-fixture".to_string(),
            aliases: vec![],
            driver: crate::config::BackendKind::Glkvm,
            hosts: vec![],
            user: "fixture-user".to_string(),
            keychain_service: service.map(str::to_string),
            password_file: None,
            ssh_alias: None,
            wol_cmd: None,
            tls_verify: Some(true),
            tls_pin_sha256: None,
            capabilities: None,
        }
    }

    #[test]
    fn keychain_guard_does_not_invoke_unavailable_lookup() {
        for (service, enabled) in [
            (None, true),
            (None, false),
            (Some("fixture-service"), false),
        ] {
            let result = keychain_password(&fixture_device(service), enabled, |_, _| {
                panic!("unavailable fixture lookup must not run")
            });
            assert!(result.is_none());
        }
    }

    #[test]
    fn keychain_guard_preserves_lookup_failure_for_fallback() {
        let called = std::cell::Cell::new(false);
        let result = keychain_password(
            &fixture_device(Some("fixture-service")),
            true,
            |account, service| {
                assert_eq!(account, "fixture-user");
                assert_eq!(service, "fixture-service");
                called.set(true);
                Err(anyhow!("synthetic lookup failure"))
            },
        );
        assert!(called.get());
        assert!(result.is_none());
    }

    #[test]
    fn keychain_guard_returns_the_exact_lookup_value() -> Result<()> {
        let result = keychain_password(
            &fixture_device(Some("fixture-service")),
            true,
            |account, service| {
                assert_eq!(account, "fixture-user");
                assert_eq!(service, "fixture-service");
                Ok(Zeroizing::new("synthetic-keychain-fixture".to_string()))
            },
        )
        .context("fixture lookup did not return a credential")?;
        assert_eq!(result.as_str(), "synthetic-keychain-fixture");
        Ok(())
    }
}

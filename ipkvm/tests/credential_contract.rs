//! Credential fixtures use isolated child environments and synthetic passwords.

use anyhow::{Context, Result, bail, ensure};
use ipkvm_rs::config::{BackendKind, DeviceConfig};
use ipkvm_rs::creds::resolve_password;
use std::process::Command;

const CASE_ENV: &str = "IPKVM_CREDENTIAL_CONTRACT_CASE";
const SYNTHETIC_PASSWORD: &str = "synthetic-credential-fixture";
const MISSING_CREDENTIALS: &str = concat!(
    "No credentials found for device 'credential-fixture'. ",
    "Set KVM_PASSWORD, keychain_service, or password_file (0600)."
);

#[test]
fn password_resolution_contract() -> Result<()> {
    if let Ok(case) = std::env::var(CASE_ENV) {
        let device = DeviceConfig {
            id: "credential-fixture".to_string(),
            aliases: vec![],
            driver: BackendKind::Glkvm,
            hosts: vec![],
            user: "fixture-user".to_string(),
            keychain_service: None,
            password_file: None,
            ssh_alias: None,
            wol_cmd: None,
            tls_verify: Some(true),
            tls_pin_sha256: None,
            capabilities: None,
        };
        let resolved = resolve_password(&device);
        match case.as_str() {
            "nonempty" => {
                let password = resolved.context("synthetic credential was not resolved")?;
                ensure!(
                    password.as_str() == SYNTHETIC_PASSWORD,
                    "resolved credential did not match the explicit fixture"
                );
            }
            "empty" | "unset" => {
                let error = resolved.err().context("missing credential was accepted")?;
                ensure!(
                    error.to_string() == MISSING_CREDENTIALS,
                    "missing credential did not produce the expected error"
                );
            }
            _ => bail!("unknown credential fixture case"),
        }
        println!("IPKVM_CREDENTIAL_CASE_COMPLETED:{case}");
        return Ok(());
    }

    let executable = std::env::current_exe().context("locate credential test executable")?;
    let profile_file = std::env::var_os("LLVM_PROFILE_FILE");
    for (case, password) in [
        ("nonempty", Some(SYNTHETIC_PASSWORD)),
        ("empty", Some("")),
        ("unset", None),
    ] {
        let mut child = Command::new(&executable);
        child
            .env_clear()
            .env(CASE_ENV, case)
            .arg("--exact")
            .arg(stringify!(password_resolution_contract))
            .arg("--nocapture");
        if let Some(profile) = &profile_file {
            child.env("LLVM_PROFILE_FILE", profile);
        }
        if let Some(password) = password {
            child.env("KVM_PASSWORD", password);
        }
        let output = child.output().context("run isolated credential fixture")?;
        let stdout = String::from_utf8(output.stdout).context("decode fixture stdout")?;
        let stderr = String::from_utf8_lossy(&output.stderr);
        ensure!(
            output.status.success(),
            "credential fixture {case} failed:\n{stdout}\n{stderr}"
        );
        ensure!(
            stdout.contains(&format!("IPKVM_CREDENTIAL_CASE_COMPLETED:{case}")),
            "selected credential fixture {case} did not complete its assertions"
        );
    }
    Ok(())
}

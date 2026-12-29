use anyhow::{Context, Result, anyhow};
use serde::{Deserialize, Serialize};
use std::fs;
use std::path::{Path, PathBuf};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Capability {
    // Legacy v1 tiers (preserved for backward compatibility).
    Read,
    Input,
    Power,
    // 5-tier policy model (Observe < Operate < Interrupt < Mutate < Destroy).
    Observe,
    Operate,
    Interrupt,
    Mutate,
    Destroy,
}

impl Capability {
    /// Check whether holding `self` satisfies a required capability tier.
    pub fn satisfies(self, needed: Capability) -> bool {
        if self == needed {
            return true;
        }
        matches!(
            (self, needed),
            (Capability::Read, Capability::Observe)
                | (Capability::Observe, Capability::Read)
                | (
                    Capability::Input,
                    Capability::Operate | Capability::Observe | Capability::Read
                )
                | (
                    Capability::Operate,
                    Capability::Input | Capability::Observe | Capability::Read
                )
                | (
                    Capability::Power,
                    Capability::Interrupt | Capability::Destroy | Capability::Mutate
                )
                | (Capability::Interrupt, Capability::Power)
                | (
                    Capability::Destroy,
                    Capability::Power | Capability::Interrupt
                )
        )
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum BackendKind {
    Glkvm,
    Pikvm,
    Blikvm,
    Jetkvm,
    Nanokvm,
    Tinypilot,
}

impl BackendKind {
    pub fn as_str(&self) -> &'static str {
        match self {
            BackendKind::Glkvm => "glkvm",
            BackendKind::Pikvm => "pikvm",
            BackendKind::Blikvm => "blikvm",
            BackendKind::Jetkvm => "jetkvm",
            BackendKind::Nanokvm => "nanokvm",
            BackendKind::Tinypilot => "tinypilot",
        }
    }
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(untagged)]
pub enum HostEntry {
    Simple(String),
    Detailed {
        host: String,
        #[serde(default)]
        tls_verify: Option<bool>,
    },
}

impl HostEntry {
    pub fn host_str(&self) -> &str {
        match self {
            HostEntry::Simple(h) => h.as_str(),
            HostEntry::Detailed { host, .. } => host.as_str(),
        }
    }

    pub fn verify_tls(&self, dev_default: Option<bool>) -> bool {
        if let HostEntry::Detailed {
            tls_verify: Some(explicit),
            ..
        } = self
        {
            return *explicit;
        }
        if let Some(explicit) = dev_default {
            return explicit;
        }
        strip_scheme_and_port(self.host_str()).ends_with(".ts.net")
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Defaults {
    #[serde(default = "default_output_dir")]
    pub output_dir: String,
    #[serde(default = "default_audit_log")]
    pub audit_log: String,
    #[serde(default = "default_keep_screenshots")]
    pub keep_screenshots: usize,
    #[serde(default = "default_max_paste_chars")]
    pub max_paste_chars: usize,
    #[serde(default = "default_max_inputs_per_minute")]
    pub max_inputs_per_minute: usize,
    #[serde(default = "default_capabilities")]
    pub capabilities: Vec<Capability>,
}

impl Default for Defaults {
    fn default() -> Self {
        Self {
            output_dir: default_output_dir(),
            audit_log: default_audit_log(),
            keep_screenshots: default_keep_screenshots(),
            max_paste_chars: default_max_paste_chars(),
            max_inputs_per_minute: default_max_inputs_per_minute(),
            capabilities: default_capabilities(),
        }
    }
}

fn default_schema_version() -> u32 {
    1
}

fn default_output_dir() -> String {
    "~/.local/share/ipkvm/screenshots".to_string()
}

fn default_audit_log() -> String {
    "~/.local/share/ipkvm/audit.jsonl".to_string()
}

fn default_keep_screenshots() -> usize {
    200
}

fn default_max_paste_chars() -> usize {
    4096
}

fn default_max_inputs_per_minute() -> usize {
    120
}

fn default_capabilities() -> Vec<Capability> {
    vec![Capability::Read, Capability::Input]
}

fn default_user() -> String {
    "admin".to_string()
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DeviceConfig {
    pub id: String,
    #[serde(default)]
    pub aliases: Vec<String>,
    pub driver: BackendKind,
    pub hosts: Vec<HostEntry>,
    #[serde(default = "default_user")]
    pub user: String,
    #[serde(default)]
    pub keychain_service: Option<String>,
    #[serde(default)]
    pub password_file: Option<String>,
    #[serde(default)]
    pub ssh_alias: Option<String>,
    #[serde(default)]
    pub wol_cmd: Option<String>,
    #[serde(default)]
    pub tls_verify: Option<bool>,
    #[serde(default)]
    pub tls_pin_sha256: Option<String>,
    #[serde(default)]
    pub capabilities: Option<Vec<Capability>>,
}

impl DeviceConfig {
    pub fn effective_capabilities(&self, defaults: &Defaults) -> Vec<Capability> {
        self.capabilities
            .clone()
            .unwrap_or_else(|| defaults.capabilities.clone())
    }

    pub fn verify_tls_for_host(&self, host: &str) -> bool {
        if let Some(entry) = self.hosts.iter().find(|h| h.host_str() == host) {
            return entry.verify_tls(self.tls_verify);
        }
        if let Some(explicit) = self.tls_verify {
            return explicit;
        }
        strip_scheme_and_port(host).ends_with(".ts.net")
    }
}

pub fn strip_scheme_and_port(raw: &str) -> &str {
    let without_scheme = raw
        .strip_prefix("https://")
        .or_else(|| raw.strip_prefix("http://"))
        .unwrap_or(raw);
    let authority = without_scheme.split('/').next().unwrap_or(without_scheme);
    authority.split(':').next().unwrap_or(authority)
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FleetConfig {
    #[serde(default = "default_schema_version")]
    pub schema_version: u32,
    #[serde(default)]
    pub defaults: Defaults,
    #[serde(default)]
    pub devices: Vec<DeviceConfig>,
}

impl Default for FleetConfig {
    fn default() -> Self {
        Self {
            schema_version: 1,
            defaults: Defaults::default(),
            devices: Vec::new(),
        }
    }
}

impl FleetConfig {
    pub fn load_from_path(path: &Path) -> Result<Self> {
        let raw = fs::read_to_string(path)
            .with_context(|| format!("failed to read config {}", path.display()))?;
        let cfg: FleetConfig = toml::from_str(&raw)
            .with_context(|| format!("failed to parse TOML config {}", path.display()))?;
        cfg.validate()?;
        Ok(cfg)
    }

    pub fn validate(&self) -> Result<()> {
        if self.schema_version != 1 {
            return Err(anyhow!(
                "unsupported schema_version {} (expected 1)",
                self.schema_version
            ));
        }
        for dev in &self.devices {
            if let Some(pin) = dev.tls_pin_sha256.as_deref() {
                let compact: String = pin.chars().filter(|c| *c != ':').collect();
                if compact.len() != 64 || !compact.chars().all(|c| c.is_ascii_hexdigit()) {
                    return Err(anyhow!(
                        "invalid tls_pin_sha256 for device '{}': expected 64 hex chars",
                        dev.id
                    ));
                }
            }
        }
        Ok(())
    }

    pub fn default_config_path() -> PathBuf {
        if let Ok(custom) = std::env::var("IPKVM_CONFIG") {
            return PathBuf::from(custom);
        }
        expand_tilde("~/.config/ipkvm/devices.toml")
    }

    pub fn load_default() -> Result<Self> {
        let path = Self::default_config_path();
        if path.exists() {
            Self::load_from_path(&path)
        } else {
            Err(anyhow!(
                "No config found at {}. Copy examples/devices.toml there (chmod 600) or pass --config.",
                path.display()
            ))
        }
    }

    pub fn resolve_device<'a>(
        &'a self,
        explicit: Option<&str>,
        argv0: Option<&str>,
    ) -> Result<&'a DeviceConfig> {
        if self.devices.is_empty() {
            return Err(anyhow!("no devices configured in devices.toml"));
        }
        if let Some(target) = explicit {
            return self
                .find_by_id_or_alias(target)
                .ok_or_else(|| anyhow!("unknown device '{target}'"));
        }
        if let Some(prog) = argv0 {
            let base = Path::new(prog)
                .file_name()
                .and_then(|s| s.to_str())
                .unwrap_or(prog);
            if let Some(dev) = self.find_by_id_or_alias(base) {
                return Ok(dev);
            }
        }
        Ok(&self.devices[0])
    }

    pub fn find_by_id_or_alias(&self, name: &str) -> Option<&DeviceConfig> {
        self.devices
            .iter()
            .find(|d| d.id == name || d.aliases.iter().any(|a| a == name))
    }

    pub fn output_dir(&self) -> PathBuf {
        expand_tilde(&self.defaults.output_dir)
    }

    pub fn audit_log_path(&self) -> PathBuf {
        expand_tilde(&self.defaults.audit_log)
    }
}

pub fn expand_tilde(path: &str) -> PathBuf {
    if let Some(rest) = path.strip_prefix("~/") {
        if let Ok(home) = std::env::var("HOME") {
            return PathBuf::from(home).join(rest);
        }
    }
    PathBuf::from(path)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn fleet(extra: &str) -> FleetConfig {
        let raw = format!(
            "schema_version = 1\n[[devices]]\nid = \"nas\"\naliases = [\"nas-alias\"]\n\
             driver = \"glkvm\"\nhosts = [\"192.0.2.10\"]\n{extra}\n\
             [[devices]]\nid = \"other\"\ndriver = \"pikvm\"\nhosts = [\"192.0.2.11\"]\n"
        );
        toml::from_str(&raw).unwrap()
    }

    #[test]
    fn secure_defaults_are_pinned() {
        let d = Defaults::default();
        assert_eq!(d.output_dir, "~/.local/share/ipkvm/screenshots");
        assert_eq!(d.audit_log, "~/.local/share/ipkvm/audit.jsonl");
        assert_eq!(d.keep_screenshots, 200);
        assert_eq!(d.max_paste_chars, 4096);
        assert_eq!(d.max_inputs_per_minute, 120);
        assert_eq!(d.capabilities, vec![Capability::Read, Capability::Input]);
        let cfg = fleet("");
        assert_eq!(cfg.schema_version, 1);
        assert_eq!(cfg.devices[0].user, "admin");
        // Power-class actions are never granted by default.
        assert!(
            !cfg.devices[0]
                .effective_capabilities(&cfg.defaults)
                .contains(&Capability::Power)
        );
    }

    #[test]
    fn omitted_schema_version_defaults_to_one() {
        let cfg: FleetConfig = toml::from_str("").unwrap();
        assert_eq!(cfg.schema_version, 1);
        assert!(cfg.validate().is_ok());
    }

    #[test]
    fn schema_version_is_enforced() {
        let mut cfg = fleet("");
        assert!(cfg.validate().is_ok());
        cfg.schema_version = 2;
        assert!(cfg.validate().is_err());
    }

    #[test]
    fn tls_pin_must_be_64_hex_chars() {
        let good = "a".repeat(64);
        assert!(
            fleet(&format!("tls_pin_sha256 = \"{good}\""))
                .validate()
                .is_ok()
        );
        let colons = good
            .as_bytes()
            .chunks(2)
            .map(|c| std::str::from_utf8(c).unwrap())
            .collect::<Vec<_>>()
            .join(":");
        assert!(
            fleet(&format!("tls_pin_sha256 = \"{colons}\""))
                .validate()
                .is_ok()
        );
        // Right length but non-hex must fail (kills || -> && mutant).
        let non_hex = "g".repeat(64);
        assert!(
            fleet(&format!("tls_pin_sha256 = \"{non_hex}\""))
                .validate()
                .is_err()
        );
        // Hex but wrong length must fail.
        let short = "a".repeat(63);
        assert!(
            fleet(&format!("tls_pin_sha256 = \"{short}\""))
                .validate()
                .is_err()
        );
    }

    #[test]
    fn device_lookup_by_id_and_alias_is_exact() {
        let cfg = fleet("");
        assert_eq!(cfg.find_by_id_or_alias("nas").unwrap().id, "nas");
        assert_eq!(cfg.find_by_id_or_alias("nas-alias").unwrap().id, "nas");
        assert_eq!(cfg.find_by_id_or_alias("other").unwrap().id, "other");
        assert!(cfg.find_by_id_or_alias("missing").is_none());
        assert_eq!(cfg.resolve_device(Some("other"), None).unwrap().id, "other");
        assert!(cfg.resolve_device(Some("missing"), None).is_err());
        assert_eq!(
            cfg.resolve_device(None, Some("/usr/bin/nas-alias"))
                .unwrap()
                .id,
            "nas"
        );
        assert_eq!(cfg.resolve_device(None, Some("unknown")).unwrap().id, "nas");
    }

    #[test]
    fn output_dir_and_config_path_are_nonempty_and_expanded() {
        let mut cfg = FleetConfig::default();
        cfg.defaults.output_dir = "/var/tmp/ipkvm-shots".to_string();
        assert_eq!(cfg.output_dir(), PathBuf::from("/var/tmp/ipkvm-shots"));
        cfg.defaults.audit_log = "/var/tmp/ipkvm-audit.jsonl".to_string();
        assert_eq!(
            cfg.audit_log_path(),
            PathBuf::from("/var/tmp/ipkvm-audit.jsonl")
        );
        assert!(!FleetConfig::default_config_path().as_os_str().is_empty());
    }
}

use anyhow::{anyhow, Context, Result};
use serde::{Deserialize, Serialize};
use std::fs;
use std::path::{Path, PathBuf};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Capability {
    Read,
    Input,
    Power,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum BackendKind {
    Glkvm,
    Pikvm,
    Jetkvm,
    Tinypilot,
    Redfish,
}

impl BackendKind {
    pub fn as_str(&self) -> &'static str {
        match self {
            BackendKind::Glkvm => "glkvm",
            BackendKind::Pikvm => "pikvm",
            BackendKind::Jetkvm => "jetkvm",
            BackendKind::Tinypilot => "tinypilot",
            BackendKind::Redfish => "redfish",
        }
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
    #[serde(default = "default_capabilities")]
    pub capabilities: Vec<Capability>,
}

impl Default for Defaults {
    fn default() -> Self {
        Self {
            output_dir: default_output_dir(),
            audit_log: default_audit_log(),
            keep_screenshots: default_keep_screenshots(),
            capabilities: default_capabilities(),
        }
    }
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
    pub hosts: Vec<String>,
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
    pub capabilities: Option<Vec<Capability>>,
}

impl DeviceConfig {
    pub fn effective_capabilities(&self, defaults: &Defaults) -> Vec<Capability> {
        self.capabilities
            .clone()
            .unwrap_or_else(|| defaults.capabilities.clone())
    }

    pub fn verify_tls_for_host(&self, host: &str) -> bool {
        if let Some(explicit) = self.tls_verify {
            return explicit;
        }
        let host_only = strip_scheme_and_port(host);
        host_only.ends_with(".ts.net")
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

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct FleetConfig {
    #[serde(default)]
    pub defaults: Defaults,
    #[serde(default)]
    pub devices: Vec<DeviceConfig>,
}

impl FleetConfig {
    pub fn load_from_path(path: &Path) -> Result<Self> {
        let raw = fs::read_to_string(path)
            .with_context(|| format!("failed to read config {}", path.display()))?;
        let cfg: FleetConfig = toml::from_str(&raw)
            .with_context(|| format!("failed to parse TOML config {}", path.display()))?;
        Ok(cfg)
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

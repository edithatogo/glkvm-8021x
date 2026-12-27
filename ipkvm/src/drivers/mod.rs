pub mod kvmd;

use crate::config::{BackendKind, DeviceConfig};
use anyhow::{anyhow, Result};
use serde::{Deserialize, Serialize};
use serde_json::Value;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct KvmStatus {
    pub device_id: String,
    pub driver: String,
    pub host: String,
    pub online: bool,
    pub hdmi_signal: Option<bool>,
    pub resolution: Option<String>,
    pub hid_online: Option<bool>,
    pub hid_connected: Option<bool>,
    pub mouse_absolute: Option<bool>,
    pub raw: Value,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum MouseButton {
    Left,
    Right,
    Middle,
}

impl MouseButton {
    pub fn as_str(&self) -> &'static str {
        match self {
            MouseButton::Left => "left",
            MouseButton::Right => "right",
            MouseButton::Middle => "middle",
        }
    }
}

/// Pluggable out-of-band IP-KVM backend contract.
/// v0.1 implements `Glkvm` and `Pikvm` via the shared `kvmd` driver.
/// Future v0.2 backends (`Jetkvm`, `Tinypilot`, `Redfish`) plug in here.
pub trait KvmBackend {
    fn status(&self) -> Result<KvmStatus>;
    fn status_with_wake(&self, _wake: bool) -> Result<KvmStatus> {
        self.status()
    }
    fn snapshot(&self) -> Result<Vec<u8>>;
    fn ocr_remote(&self) -> Result<Value>;
    fn paste_text(&self, text: &str) -> Result<Value>;
    fn key_tap(&self, key: &str) -> Result<Value>;
    fn shortcut(&self, keys: &[String]) -> Result<Value>;
    fn key_state(&self, key: &str, pressed: bool) -> Result<Value>;
    fn mouse_move_abs(&self, x: i32, y: i32) -> Result<Value>;
    fn mouse_button(&self, button: MouseButton, clicks: u32) -> Result<Value>;
    fn mouse_wheel(&self, dy: i32) -> Result<Value>;
    fn msd_list(&self) -> Result<Value>;
    fn msd_mount(&self, image: &str) -> Result<Value>;
    fn msd_unmount(&self) -> Result<Value>;
    fn raw_api(&self, method: &str, path: &str, json_body: Option<&str>) -> Result<Value>;
}

pub fn build_backend(dev: &DeviceConfig, password: String) -> Result<Box<dyn KvmBackend>> {
    match dev.driver {
        BackendKind::Glkvm | BackendKind::Pikvm => Ok(Box::new(kvmd::KvmdDriver::new(
            dev.clone(),
            password,
            dev.driver == BackendKind::Glkvm,
        ))),
        BackendKind::Jetkvm | BackendKind::Tinypilot | BackendKind::Redfish => Err(anyhow!(
            "Driver '{}' is reserved for v0.2 and not implemented in v0.1 (currently supported: glkvm, pikvm).",
            dev.driver.as_str()
        )),
    }
}

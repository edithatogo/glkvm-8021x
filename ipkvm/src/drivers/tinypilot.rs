use crate::config::DeviceConfig;
use crate::drivers::{KvmBackend, KvmStatus, MouseButton};
use anyhow::{Result, anyhow};
use reqwest::Method;
use reqwest::blocking::{Client, Response};
use serde_json::{Value, json};
use std::time::Duration;
use zeroize::Zeroizing;

pub struct TinyPilotDriver {
    device: DeviceConfig,
    api_key: Zeroizing<String>,
    timeout: Duration,
}

impl TinyPilotDriver {
    pub fn new(device: DeviceConfig, api_key: Zeroizing<String>) -> Self {
        Self {
            device,
            api_key,
            timeout: Duration::from_secs(15),
        }
    }

    fn base_url(host: &str) -> String {
        if host.starts_with("http://") || host.starts_with("https://") {
            host.trim_end_matches('/').to_string()
        } else {
            format!("https://{}", host.trim_end_matches('/'))
        }
    }

    fn client(&self, host: &str) -> Result<Client> {
        crate::tls::build_http_client(&self.device, host, Duration::from_secs(5), self.timeout)
    }

    fn send(&self, method: Method, path: &str, body: Option<Value>) -> Result<(u16, Vec<u8>)> {
        let mut last_err = None;
        for entry in &self.device.hosts {
            let host = entry.host_str();
            let url = format!("{}{}", Self::base_url(host), path);
            let client = match self.client(host) {
                Ok(c) => c,
                Err(e) => {
                    last_err = Some(e);
                    continue;
                }
            };
            let mut req = client
                .request(method.clone(), &url)
                .bearer_auth(self.api_key.as_str());
            if let Some(ref payload) = body {
                req = req.json(payload);
            }
            match req.send().and_then(|r: Response| {
                let code = r.status().as_u16();
                r.bytes().map(|b| (code, b.to_vec()))
            }) {
                Ok(res) => return Ok(res),
                Err(e) => last_err = Some(anyhow!("request to {host} failed: {e}")),
            }
        }
        Err(last_err.unwrap_or_else(|| anyhow!("no hosts configured for {}", self.device.id)))
    }

    fn post_json(&self, path: &str, body: Value) -> Result<Value> {
        let (code, bytes) = self.send(Method::POST, path, Some(body))?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("TinyPilot HTTP {code} on {path}"));
        }
        serde_json::from_slice(&bytes).or_else(|_| Ok(json!({ "ok": true })))
    }
}

impl KvmBackend for TinyPilotDriver {
    fn status(&self) -> Result<KvmStatus> {
        let (code, bytes) = self.send(Method::GET, "/api/v1/status", None)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("TinyPilot status HTTP {code}"));
        }
        let raw: Value = serde_json::from_slice(&bytes)?;
        Ok(KvmStatus {
            device_id: self.device.id.clone(),
            driver: "tinypilot".to_string(),
            host: self
                .device
                .hosts
                .first()
                .map(|h| h.host_str().to_string())
                .unwrap_or_default(),
            online: raw
                .get("online")
                .and_then(serde_json::Value::as_bool)
                .unwrap_or(true),
            hdmi_signal: raw.get("hdmi_signal").and_then(serde_json::Value::as_bool),
            signal_state: super::classify_signal_state(
                raw.get("hdmi_signal").and_then(serde_json::Value::as_bool),
                raw.get("resolution").and_then(|v| v.as_str()),
                raw.get("cable").and_then(serde_json::Value::as_bool),
                raw.get("unsupported_mode")
                    .and_then(serde_json::Value::as_bool),
            ),
            resolution: raw
                .get("resolution")
                .and_then(|v| v.as_str())
                .map(str::to_string),
            hid_online: Some(true),
            hid_connected: Some(true),
            mouse_absolute: Some(true),
            caps_lock: raw.get("caps_lock").and_then(serde_json::Value::as_bool),
            raw,
        })
    }

    fn snapshot(&self) -> Result<Vec<u8>> {
        let (code, bytes) = self.send(Method::GET, "/api/v1/screenshot", None)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("TinyPilot screenshot HTTP {code}"));
        }
        Ok(bytes)
    }

    fn ocr_remote(&self) -> Result<Value> {
        Err(anyhow!(
            "TinyPilot does not expose remote OCR; use local OCR"
        ))
    }

    fn paste_text(&self, text: &str) -> Result<Value> {
        self.post_json("/api/v1/paste", json!({ "text": text }))
    }

    fn key_tap(&self, key: &str) -> Result<Value> {
        self.post_json("/api/v1/hid/key", json!({ "key": key }))
    }

    fn shortcut(&self, keys: &[String]) -> Result<Value> {
        self.post_json("/api/v1/hid/shortcut", json!({ "keys": keys }))
    }

    fn key_state(&self, key: &str, pressed: bool) -> Result<Value> {
        self.post_json(
            "/api/v1/hid/key-state",
            json!({ "key": key, "pressed": pressed }),
        )
    }

    fn mouse_move_abs(&self, x: i32, y: i32) -> Result<Value> {
        self.post_json("/api/v1/hid/mouse-move", json!({ "x": x, "y": y }))
    }

    fn mouse_button(&self, button: MouseButton, clicks: u32) -> Result<Value> {
        self.post_json(
            "/api/v1/hid/mouse-button",
            json!({ "button": button.as_str(), "clicks": clicks }),
        )
    }

    fn mouse_wheel(&self, dy: i32) -> Result<Value> {
        self.post_json("/api/v1/hid/mouse-wheel", json!({ "dy": dy }))
    }

    fn msd_list(&self) -> Result<Value> {
        Err(anyhow!("TinyPilot MSD API is not supported by this driver"))
    }

    fn msd_mount(&self, _image: &str) -> Result<Value> {
        Err(anyhow!(
            "TinyPilot MSD mount is not supported by this driver"
        ))
    }

    fn msd_unmount(&self) -> Result<Value> {
        Err(anyhow!(
            "TinyPilot MSD unmount is not supported by this driver"
        ))
    }

    fn raw_api(&self, method: &str, path: &str, json_body: Option<&str>) -> Result<Value> {
        let m = method.parse::<Method>()?;
        let body = match json_body {
            Some(s) => Some(serde_json::from_str::<Value>(s)?),
            None => None,
        };
        let (code, bytes) = self.send(m, path, body)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("TinyPilot HTTP {code} on {path}"));
        }
        serde_json::from_slice(&bytes)
            .or_else(|_| Ok(json!({ "raw": String::from_utf8_lossy(&bytes) })))
    }
}

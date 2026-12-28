use crate::config::DeviceConfig;
use crate::drivers::{KvmBackend, KvmStatus, MouseButton};
use anyhow::{Result, anyhow};
use reqwest::Method;
use reqwest::blocking::{Client, Response};
use serde_json::{Value, json};
use std::time::Duration;
use zeroize::Zeroizing;

/// JetKVM JSON-RPC 2.0 control-bridge driver.
pub struct JetKvmDriver {
    device: DeviceConfig,
    token: Zeroizing<String>,
    timeout: Duration,
}

impl JetKvmDriver {
    pub fn new(device: DeviceConfig, token: Zeroizing<String>) -> Self {
        Self {
            device,
            token,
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

    fn rpc(&self, method: &str, params: Value) -> Result<Value> {
        let payload = json!({ "jsonrpc": "2.0", "id": 1, "method": method, "params": params });
        let (code, bytes) = self.send(Method::POST, "/jsonrpc", Some(payload))?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("JetKVM HTTP {code} on JSON-RPC {method}"));
        }
        let val: Value = serde_json::from_slice(&bytes)?;
        if let Some(err) = val.get("error") {
            return Err(anyhow!("JetKVM RPC error on {method}: {err}"));
        }
        Ok(val.get("result").cloned().unwrap_or(Value::Null))
    }

    fn send(&self, method: Method, path: &str, body: Option<Value>) -> Result<(u16, Vec<u8>)> {
        let mut last_err = None;
        for entry in &self.device.hosts {
            let host = entry.host_str();
            let client = match self.client(host) {
                Ok(c) => c,
                Err(e) => {
                    last_err = Some(e);
                    continue;
                }
            };
            let url = format!("{}{}", Self::base_url(host), path);
            let mut req = client
                .request(method.clone(), &url)
                .bearer_auth(self.token.as_str());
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
}

impl KvmBackend for JetKvmDriver {
    fn status(&self) -> Result<KvmStatus> {
        let raw = self.rpc("getDeviceStatus", json!({}))?;
        Ok(KvmStatus {
            device_id: self.device.id.clone(),
            driver: "jetkvm".to_string(),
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
            hid_online: raw.get("hid_online").and_then(serde_json::Value::as_bool),
            hid_connected: raw.get("hid_online").and_then(serde_json::Value::as_bool),
            mouse_absolute: Some(true),
            caps_lock: None,
            raw,
        })
    }

    fn snapshot(&self) -> Result<Vec<u8>> {
        let (code, bytes) = self.send(Method::GET, "/snapshot", None)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("JetKVM snapshot HTTP {code}"));
        }
        Ok(bytes)
    }

    fn ocr_remote(&self) -> Result<Value> {
        Err(anyhow!("JetKVM does not expose remote OCR; use local OCR"))
    }

    fn paste_text(&self, text: &str) -> Result<Value> {
        self.rpc("typeText", json!({ "text": text }))
    }

    fn key_tap(&self, key: &str) -> Result<Value> {
        self.rpc("sendKey", json!({ "key": key }))
    }

    fn shortcut(&self, keys: &[String]) -> Result<Value> {
        self.rpc("sendShortcut", json!({ "keys": keys }))
    }

    fn key_state(&self, key: &str, pressed: bool) -> Result<Value> {
        self.rpc("setKeyState", json!({ "key": key, "pressed": pressed }))
    }

    fn mouse_move_abs(&self, x: i32, y: i32) -> Result<Value> {
        self.rpc("absMouseReport", json!({ "x": x, "y": y }))
    }

    fn mouse_button(&self, button: MouseButton, clicks: u32) -> Result<Value> {
        self.rpc(
            "mouseButton",
            json!({ "button": button.as_str(), "clicks": clicks }),
        )
    }

    fn mouse_wheel(&self, dy: i32) -> Result<Value> {
        self.rpc("wheelReport", json!({ "dy": dy }))
    }

    fn msd_list(&self) -> Result<Value> {
        self.rpc("listStorageImages", json!({}))
    }

    fn msd_mount(&self, image: &str) -> Result<Value> {
        self.rpc("mountWithImage", json!({ "image": image }))
    }

    fn msd_unmount(&self) -> Result<Value> {
        self.rpc("unmountImage", json!({}))
    }

    fn raw_api(&self, method: &str, path: &str, json_body: Option<&str>) -> Result<Value> {
        let m = method.parse::<Method>()?;
        let body = match json_body {
            Some(s) => Some(serde_json::from_str::<Value>(s)?),
            None => None,
        };
        let (code, bytes) = self.send(m, path, body)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("JetKVM HTTP {code} on {path}"));
        }
        serde_json::from_slice(&bytes)
            .or_else(|_| Ok(json!({ "raw": String::from_utf8_lossy(&bytes) })))
    }
}

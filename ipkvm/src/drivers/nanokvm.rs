use crate::config::DeviceConfig;
use crate::drivers::{KvmBackend, KvmStatus, MouseButton};
use anyhow::{Context, Result, anyhow};
use reqwest::Method;
use reqwest::blocking::{Client, Response};
use serde_json::{Value, json};
use std::sync::Mutex;
use std::time::Duration;
use zeroize::Zeroizing;

pub struct NanoKvmDriver {
    device: DeviceConfig,
    password: Zeroizing<String>,
    token: Mutex<Option<Zeroizing<String>>>,
    timeout: Duration,
}

impl NanoKvmDriver {
    pub fn new(device: DeviceConfig, password: Zeroizing<String>) -> Self {
        Self {
            device,
            password,
            token: Mutex::new(None),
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

    fn ensure_token(&self, host: &str) -> Result<Zeroizing<String>> {
        if let Some(tok) = self
            .token
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner)
            .clone()
        {
            return Ok(tok);
        }
        let client = self.client(host)?;
        let url = format!("{}/api/auth/login", Self::base_url(host));
        let resp = client
            .post(&url)
            .json(&json!({ "username": self.device.user, "password": self.password.as_str() }))
            .send()
            .context("NanoKVM login request failed")?;
        if !resp.status().is_success() {
            return Err(anyhow!("NanoKVM login HTTP {}", resp.status().as_u16()));
        }
        let val: Value = resp.json()?;
        let tok = Zeroizing::new(
            val.pointer("/data/token")
                .and_then(|v| v.as_str())
                .ok_or_else(|| anyhow!("NanoKVM login response missing token"))?
                .to_string(),
        );
        *self
            .token
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner) = Some(tok.clone());
        Ok(tok)
    }

    fn send(&self, method: Method, path: &str, body: Option<Value>) -> Result<(u16, Vec<u8>)> {
        let mut last_err = None;
        for entry in &self.device.hosts {
            let host = entry.host_str();
            let tok = match self.ensure_token(host) {
                Ok(t) => t,
                Err(e) => {
                    last_err = Some(e);
                    continue;
                }
            };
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
                .bearer_auth(tok.as_str());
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
            return Err(anyhow!("NanoKVM HTTP {code} on {path}"));
        }
        serde_json::from_slice(&bytes).or_else(|_| Ok(json!({ "code": 0 })))
    }
}

impl KvmBackend for NanoKvmDriver {
    fn status(&self) -> Result<KvmStatus> {
        let (code, bytes) = self.send(Method::GET, "/api/vm/info", None)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("NanoKVM status HTTP {code}"));
        }
        let raw: Value = serde_json::from_slice(&bytes)?;
        let data = raw.get("data").unwrap_or(&raw);
        Ok(KvmStatus {
            device_id: self.device.id.clone(),
            driver: "nanokvm".to_string(),
            host: self
                .device
                .hosts
                .first()
                .map(|h| h.host_str().to_string())
                .unwrap_or_default(),
            online: data
                .get("online")
                .and_then(serde_json::Value::as_bool)
                .unwrap_or(true),
            hdmi_signal: data.get("hdmi").and_then(serde_json::Value::as_bool),
            signal_state: super::classify_signal_state(
                data.get("hdmi").and_then(serde_json::Value::as_bool),
                data.get("resolution").and_then(|v| v.as_str()),
                data.get("cable").and_then(serde_json::Value::as_bool),
                data.get("unsupported_mode")
                    .and_then(serde_json::Value::as_bool),
            ),
            resolution: data
                .get("resolution")
                .and_then(|v| v.as_str())
                .map(str::to_string),
            hid_online: Some(true),
            hid_connected: Some(true),
            mouse_absolute: Some(true),
            caps_lock: data.get("capsLock").and_then(serde_json::Value::as_bool),
            raw,
        })
    }

    fn snapshot(&self) -> Result<Vec<u8>> {
        let (code, bytes) = self.send(Method::GET, "/api/vm/screen", None)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("NanoKVM screen HTTP {code}"));
        }
        Ok(bytes)
    }

    fn ocr_remote(&self) -> Result<Value> {
        Err(anyhow!("NanoKVM does not expose remote OCR; use local OCR"))
    }

    fn paste_text(&self, text: &str) -> Result<Value> {
        self.post_json("/api/hid/paste", json!({ "content": text }))
    }

    fn key_tap(&self, key: &str) -> Result<Value> {
        self.post_json("/api/hid/key", json!({ "key": key }))
    }

    fn shortcut(&self, keys: &[String]) -> Result<Value> {
        self.post_json("/api/hid/shortcut", json!({ "keys": keys }))
    }

    fn key_state(&self, key: &str, pressed: bool) -> Result<Value> {
        self.post_json(
            "/api/hid/key-state",
            json!({ "key": key, "pressed": pressed }),
        )
    }

    fn mouse_move_abs(&self, x: i32, y: i32) -> Result<Value> {
        self.post_json("/api/hid/mouse", json!({ "x": x, "y": y }))
    }

    fn mouse_button(&self, button: MouseButton, clicks: u32) -> Result<Value> {
        self.post_json(
            "/api/hid/mouse/click",
            json!({ "button": button.as_str(), "clicks": clicks }),
        )
    }

    fn mouse_wheel(&self, dy: i32) -> Result<Value> {
        self.post_json("/api/hid/mouse/wheel", json!({ "dy": dy }))
    }

    fn msd_list(&self) -> Result<Value> {
        let (code, bytes) = self.send(Method::GET, "/api/storage/image", None)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("NanoKVM storage list HTTP {code}"));
        }
        Ok(serde_json::from_slice(&bytes)?)
    }

    fn msd_mount(&self, image: &str) -> Result<Value> {
        self.post_json("/api/storage/image/mount", json!({ "file": image }))
    }

    fn msd_unmount(&self) -> Result<Value> {
        self.post_json("/api/storage/image/unmount", json!({}))
    }

    fn raw_api(&self, method: &str, path: &str, json_body: Option<&str>) -> Result<Value> {
        let m = method.parse::<Method>()?;
        let body = match json_body {
            Some(s) => Some(serde_json::from_str::<Value>(s)?),
            None => None,
        };
        let (code, bytes) = self.send(m, path, body)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!("NanoKVM HTTP {code} on {path}"));
        }
        serde_json::from_slice(&bytes)
            .or_else(|_| Ok(json!({ "raw": String::from_utf8_lossy(&bytes) })))
    }
}

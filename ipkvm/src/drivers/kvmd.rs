use crate::config::DeviceConfig;
use crate::coords::clamp_hid;
use crate::drivers::{KvmBackend, KvmStatus, MouseButton};
use anyhow::{Context, Result, anyhow};
use reqwest::Method;
use reqwest::blocking::{Client, Response};
use rustls::client::danger::{HandshakeSignatureValid, ServerCertVerified, ServerCertVerifier};
use rustls::pki_types::{CertificateDer, ServerName, UnixTime};
use rustls::{ClientConfig, DigitallySignedStruct, RootCertStore, SignatureScheme};
use serde_json::{Value, json};
use std::sync::Arc;
use std::time::Duration;
use tungstenite::Connector;
use tungstenite::client::IntoClientRequest;
use zeroize::Zeroizing;

pub struct KvmdDriver {
    device: DeviceConfig,
    password: Zeroizing<String>,
    wake_on_503: bool,
    timeout: Duration,
    connect_timeout: Duration,
}

impl KvmdDriver {
    pub fn new(device: DeviceConfig, password: Zeroizing<String>, wake_on_503: bool) -> Self {
        Self {
            device,
            password,
            wake_on_503,
            timeout: Duration::from_secs(15),
            connect_timeout: Duration::from_secs(4),
        }
    }

    pub fn with_timeouts(mut self, connect_timeout: Duration, timeout: Duration) -> Self {
        self.connect_timeout = connect_timeout;
        self.timeout = timeout;
        self
    }

    fn base_url(host: &str) -> String {
        if host.starts_with("http://") || host.starts_with("https://") {
            host.trim_end_matches('/').to_string()
        } else {
            format!("https://{}", host.trim_end_matches('/'))
        }
    }

    fn ws_url(host: &str) -> String {
        let base = Self::base_url(host);
        if let Some(rest) = base.strip_prefix("https://") {
            format!("wss://{rest}/api/ws?stream=1")
        } else if let Some(rest) = base.strip_prefix("http://") {
            format!("ws://{rest}/api/ws?stream=1")
        } else {
            format!("wss://{base}/api/ws?stream=1")
        }
    }

    fn http_client(&self, host: &str) -> Result<Client> {
        let verify = self.device.verify_tls_for_host(host);
        Client::builder()
            .danger_accept_invalid_certs(!verify)
            .redirect(reqwest::redirect::Policy::none())
            .connect_timeout(self.connect_timeout)
            .timeout(self.timeout)
            .build()
            .context("failed to build HTTP client")
    }

    fn send_with_failover(
        &self,
        method: Method,
        path: &str,
        body: Option<(Vec<u8>, &'static str)>,
    ) -> Result<(String, u16, Vec<u8>)> {
        let clean_path = if path.starts_with('/') {
            path.to_string()
        } else {
            format!("/{path}")
        };
        let mut last_err: Option<anyhow::Error> = None;
        for entry in &self.device.hosts {
            let host = entry.host_str();
            let client = self.http_client(host)?;
            let url = format!("{}/api{}", Self::base_url(host), clean_path);
            let mut req = client
                .request(method.clone(), &url)
                .header("X-KVMD-User", &self.device.user)
                .header("X-KVMD-Passwd", self.password.as_str());
            if let Some((ref bytes, ctype)) = body {
                req = req.header("Content-Type", ctype).body(bytes.clone());
            }
            match req.send() {
                Ok(resp) => {
                    return read_response(host.to_string(), resp);
                }
                Err(err) => {
                    last_err = Some(anyhow!("{} ({url}): {err}", self.device.id));
                }
            }
        }
        Err(last_err.unwrap_or_else(|| anyhow!("no hosts configured for '{}'", self.device.id)))
    }

    fn request_json(
        &self,
        method: Method,
        path: &str,
        body: Option<(Vec<u8>, &'static str)>,
    ) -> Result<Value> {
        let (host, code, bytes) = self.send_with_failover(method, path, body)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!(
                "HTTP {code} from {host}{path}: {}",
                String::from_utf8_lossy(&bytes)
            ));
        }
        if bytes.is_empty() {
            return Ok(json!({ "ok": true }));
        }
        serde_json::from_slice(&bytes)
            .or_else(|_| Ok(json!({ "raw": String::from_utf8_lossy(&bytes) })))
    }

    fn wake_streamer(&self, host: &str) -> Result<()> {
        let url = Self::ws_url(host);
        let mut req = url
            .into_client_request()
            .context("failed to build WS wake request")?;
        req.headers_mut()
            .insert("X-KVMD-User", self.device.user.parse()?);
        req.headers_mut()
            .insert("X-KVMD-Passwd", self.password.parse()?);

        let verify = self.device.verify_tls_for_host(host);
        let ws_result = if Self::base_url(host).starts_with("http://") {
            tungstenite::connect(req)
        } else {
            let connector = build_ws_connector(verify)?;
            let stream = connect_tcp_for_ws(host, self.connect_timeout)?;
            let _ = stream.set_read_timeout(Some(Duration::from_secs(2)));
            let _ = stream.set_write_timeout(Some(Duration::from_secs(2)));
            tungstenite::client_tls_with_config(req, stream, None, Some(connector))
                .map_err(|e| tungstenite::Error::Io(std::io::Error::other(e.to_string())))
        };

        if let Ok((mut socket, _)) = ws_result {
            std::thread::sleep(Duration::from_millis(600));
            let _ = socket.close(None);
            Ok(())
        } else {
            Err(anyhow!("WS wake failed for {host}"))
        }
    }
}

impl KvmBackend for KvmdDriver {
    fn status(&self) -> Result<KvmStatus> {
        let (host, code, st_bytes) = self.send_with_failover(Method::GET, "/streamer", None)?;
        if !(200..300).contains(&code) {
            return Err(anyhow!(
                "HTTP {code} from {host}/streamer: {}",
                String::from_utf8_lossy(&st_bytes)
            ));
        }
        let st_json: Value = serde_json::from_slice(&st_bytes).unwrap_or_else(|_| json!({}));
        let hid_json = self
            .request_json(Method::GET, "/hid", None)
            .unwrap_or_else(|_| json!({}));

        let streamer = st_json.pointer("/result/streamer").unwrap_or(&Value::Null);
        let hdmi = streamer.get("hdmi").unwrap_or(&Value::Null);
        let source = streamer.get("source").unwrap_or(&Value::Null);
        let hid = hid_json.get("result").unwrap_or(&Value::Null);

        let resolution = source
            .get("resolution")
            .and_then(|r| {
                let w = r.get("width")?.as_u64()?;
                let h = r.get("height")?.as_u64()?;
                Some(format!("{w}x{h}"))
            })
            .or_else(|| {
                hdmi.get("real_resolution")
                    .and_then(Value::as_str)
                    .map(str::to_string)
            });

        Ok(KvmStatus {
            device_id: self.device.id.clone(),
            driver: self.device.driver.as_str().to_string(),
            host,
            online: true,
            hdmi_signal: hdmi.get("signal").and_then(Value::as_bool),
            resolution,
            hid_online: hid.get("online").and_then(Value::as_bool),
            hid_connected: hid.get("connected").and_then(Value::as_bool),
            mouse_absolute: hid.pointer("/mouse/absolute").and_then(Value::as_bool),
            caps_lock: hid.pointer("/keyboard/leds/caps").and_then(Value::as_bool),
            raw: json!({
                "streamer": streamer,
                "hid": hid,
            }),
        })
    }

    fn status_with_wake(&self, wake: bool) -> Result<KvmStatus> {
        let st = self.status()?;
        if wake && self.wake_on_503 && st.hdmi_signal.is_none() && st.resolution.is_none() {
            let _ = self.wake_streamer(&st.host);
            return self.status();
        }
        Ok(st)
    }

    fn snapshot(&self) -> Result<Vec<u8>> {
        let (host, code, bytes) =
            self.send_with_failover(Method::GET, "/streamer/snapshot?allow_offline=1", None)?;
        if code == 503 && self.wake_on_503 {
            let _ = self.wake_streamer(&host);
            let (host2, code2, bytes2) =
                self.send_with_failover(Method::GET, "/streamer/snapshot?allow_offline=1", None)?;
            if !(200..300).contains(&code2) {
                return Err(anyhow!(
                    "HTTP {code2} from {host2}/streamer/snapshot after WS wake: {}",
                    String::from_utf8_lossy(&bytes2)
                ));
            }
            return Ok(bytes2);
        }
        if !(200..300).contains(&code) {
            return Err(anyhow!(
                "HTTP {code} from {host}/streamer/snapshot: {}",
                String::from_utf8_lossy(&bytes)
            ));
        }
        Ok(bytes)
    }

    fn ocr_remote(&self) -> Result<Value> {
        self.request_json(Method::GET, "/streamer/ocr", None)
    }

    fn paste_text(&self, text: &str) -> Result<Value> {
        let res = self.request_json(
            Method::POST,
            "/hid/print",
            Some((text.as_bytes().to_vec(), "text/plain; charset=utf-8")),
        )?;
        // Short UI settle after blocking kvmd /hid/print completes.
        std::thread::sleep(Duration::from_millis(250));
        Ok(res)
    }

    fn key_tap(&self, key: &str) -> Result<Value> {
        let path = format!("/hid/events/send_key?key={}", encode_query(key));
        self.request_json(Method::POST, &path, None)
    }

    fn shortcut(&self, keys: &[String]) -> Result<Value> {
        let joined = keys.join(",");
        let path = format!("/hid/events/send_shortcut?keys={}", encode_query(&joined));
        self.request_json(Method::POST, &path, None)
    }

    fn key_state(&self, key: &str, pressed: bool) -> Result<Value> {
        let path = format!(
            "/hid/events/send_key?key={}&state={}",
            encode_query(key),
            if pressed { "true" } else { "false" }
        );
        self.request_json(Method::POST, &path, None)
    }

    fn mouse_move_abs(&self, x: i32, y: i32) -> Result<Value> {
        let (cx, cy) = clamp_hid(x, y);
        let path = format!("/hid/events/send_mouse_move?to_x={cx}&to_y={cy}");
        self.request_json(Method::POST, &path, None)
    }

    fn mouse_button(&self, button: MouseButton, clicks: u32) -> Result<Value> {
        let mut last = json!({ "ok": true });
        for _ in 0..clicks.max(1) {
            let path = format!(
                "/hid/events/send_mouse_button?button={}",
                encode_query(button.as_str())
            );
            last = self.request_json(Method::POST, &path, None)?;
        }
        Ok(last)
    }

    fn mouse_wheel(&self, dy: i32) -> Result<Value> {
        let path = format!("/hid/events/send_mouse_wheel?delta_y={dy}");
        self.request_json(Method::POST, &path, None)
    }

    fn msd_list(&self) -> Result<Value> {
        self.request_json(Method::GET, "/msd", None)
    }

    fn msd_mount(&self, image: &str) -> Result<Value> {
        let params = format!("/msd/set_params?image={}&cdrom=true", encode_query(image));
        let _ = self.request_json(Method::POST, &params, None)?;
        self.request_json(Method::POST, "/msd/set_connected?connected=true", None)
    }

    fn msd_unmount(&self) -> Result<Value> {
        self.request_json(Method::POST, "/msd/set_connected?connected=false", None)
    }

    fn raw_api(&self, method: &str, path: &str, json_body: Option<&str>) -> Result<Value> {
        let m = Method::from_bytes(method.as_bytes())
            .with_context(|| format!("invalid HTTP method '{method}'"))?;
        let body = json_body.map(|b| (b.as_bytes().to_vec(), "application/json"));
        self.request_json(m, path, body)
    }
}

fn read_response(host: String, resp: Response) -> Result<(String, u16, Vec<u8>)> {
    let code = resp.status().as_u16();
    let bytes = resp.bytes().context("failed to read response body")?;
    Ok((host, code, bytes.to_vec()))
}

pub fn encode_query(raw: &str) -> String {
    let mut out = String::with_capacity(raw.len());
    for b in raw.bytes() {
        match b {
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'-' | b'_' | b'.' | b'~' => {
                out.push(b as char);
            }
            _ => out.push_str(&format!("%{b:02X}")),
        }
    }
    out
}

fn connect_tcp_for_ws(host: &str, timeout: Duration) -> Result<std::net::TcpStream> {
    let clean = host
        .strip_prefix("https://")
        .or_else(|| host.strip_prefix("http://"))
        .unwrap_or(host);
    let authority = clean.split('/').next().unwrap_or(clean);
    let addr = if authority.contains(':') {
        authority.to_string()
    } else {
        format!("{authority}:443")
    };
    let mut addrs = std::net::ToSocketAddrs::to_socket_addrs(&addr)?;
    let sock = addrs
        .next()
        .ok_or_else(|| anyhow!("failed to resolve {addr}"))?;
    std::net::TcpStream::connect_timeout(&sock, timeout)
        .with_context(|| format!("TCP connect failed for {addr}"))
}

fn crypto_provider() -> rustls::crypto::CryptoProvider {
    rustls::crypto::aws_lc_rs::default_provider()
}

fn build_ws_connector(verify: bool) -> Result<Connector> {
    if verify {
        let mut roots = RootCertStore::empty();
        for cert in rustls_native_certs::load_native_certs().certs {
            let _ = roots.add(cert);
        }
        let cfg = ClientConfig::builder_with_provider(Arc::new(crypto_provider()))
            .with_safe_default_protocol_versions()
            .context("tls protocol versions")?
            .with_root_certificates(roots)
            .with_no_client_auth();
        Ok(Connector::Rustls(Arc::new(cfg)))
    } else {
        let cfg = ClientConfig::builder_with_provider(Arc::new(crypto_provider()))
            .with_safe_default_protocol_versions()
            .context("tls protocol versions")?
            .dangerous()
            .with_custom_certificate_verifier(Arc::new(InsecureVerifier))
            .with_no_client_auth();
        Ok(Connector::Rustls(Arc::new(cfg)))
    }
}

#[derive(Debug)]
struct InsecureVerifier;

impl ServerCertVerifier for InsecureVerifier {
    fn verify_server_cert(
        &self,
        _end_entity: &CertificateDer<'_>,
        _intermediates: &[CertificateDer<'_>],
        _server_name: &ServerName<'_>,
        _ocsp_response: &[u8],
        _now: UnixTime,
    ) -> std::result::Result<ServerCertVerified, rustls::Error> {
        Ok(ServerCertVerified::assertion())
    }

    fn verify_tls12_signature(
        &self,
        _message: &[u8],
        _cert: &CertificateDer<'_>,
        _dss: &DigitallySignedStruct,
    ) -> std::result::Result<HandshakeSignatureValid, rustls::Error> {
        Ok(HandshakeSignatureValid::assertion())
    }

    fn verify_tls13_signature(
        &self,
        _message: &[u8],
        _cert: &CertificateDer<'_>,
        _dss: &DigitallySignedStruct,
    ) -> std::result::Result<HandshakeSignatureValid, rustls::Error> {
        Ok(HandshakeSignatureValid::assertion())
    }

    fn supported_verify_schemes(&self) -> Vec<SignatureScheme> {
        crypto_provider()
            .signature_verification_algorithms
            .supported_schemes()
    }
}

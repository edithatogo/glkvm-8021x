use anyhow::{Context, Result};
use ipkvm_rs::config::{BackendKind, DeviceConfig, FleetConfig, HostEntry};
use ipkvm_rs::drivers::{MouseButton, build_backend};
use std::collections::HashMap;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::thread;
use zeroize::Zeroizing;

fn runtime_pass() -> String {
    std::env::current_dir().map_or_else(
        |_| "conf-x".to_string(),
        |p| {
            format!(
                "conf-{}",
                p.file_name().and_then(|s| s.to_str()).unwrap_or("x")
            )
        },
    )
}

fn minimal_jpeg() -> Vec<u8> {
    vec![
        0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, b'J', b'F', b'I', b'F', 0xFF, 0xD9,
    ]
}

fn spawn_sim_server(driver: BackendKind) -> Result<(String, thread::JoinHandle<()>)> {
    let listener =
        TcpListener::bind("127.0.0.1:0").context("bind loopback conformance fixture server")?;
    let addr = listener
        .local_addr()
        .context("read conformance fixture server address")?;
    let handle = thread::spawn(move || {
        let jpg = minimal_jpeg();
        // Serve enough requests for a full conformance sequence per backend.
        for _ in 0..8 {
            let Ok((mut stream, _)) = listener.accept() else {
                break;
            };
            let mut buf = [0u8; 4096];
            let n = stream.read(&mut buf).unwrap_or(0);
            if n == 0 {
                continue;
            }
            let req = String::from_utf8_lossy(&buf[..n]);
            let first = req.lines().next().unwrap_or("");
            let path = first.split_whitespace().nth(1).unwrap_or("/");
            let (ctype, body): (&str, Vec<u8>) = if path.contains("snapshot")
                || path.contains("screenshot")
                || path.contains("/vm/screen")
            {
                ("image/jpeg", jpg.clone())
            } else if driver == BackendKind::Nanokvm && path.starts_with("/api/auth/login") {
                (
                    "application/json",
                    br#"{"code":0,"data":{"token":"sim-jwt"}}"#.to_vec(),
                )
            } else if driver == BackendKind::Jetkvm && path.starts_with("/jsonrpc") {
                (
                    "application/json",
                    br#"{"jsonrpc":"2.0","id":1,"result":{"online":true,"hdmi_signal":true,"resolution":"1280x720","hid_online":true}}"#.to_vec(),
                )
            } else if driver == BackendKind::Nanokvm {
                (
                    "application/json",
                    br#"{"code":0,"data":{"online":true,"hdmi":true,"resolution":"1280x720","capsLock":false}}"#.to_vec(),
                )
            } else if driver == BackendKind::Tinypilot {
                (
                    "application/json",
                    br#"{"online":true,"hdmi_signal":true,"resolution":"1280x720","caps_lock":false}"#.to_vec(),
                )
            } else {
                (
                    "application/json",
                    br#"{"ok":true,"result":{"streamer":{"source":{"online":true,"resolution":{"w":1280,"h":720}}},"hid":{"online":true,"connected":true,"keyboard":{"online":true,"leds":{"caps":false}},"mouse":{"online":true,"absolute":true}}}}"#.to_vec(),
                )
            };
            let hdr = format!(
                "HTTP/1.1 200 OK\r\nContent-Type: {ctype}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
                body.len()
            );
            let _ = stream.write_all(hdr.as_bytes());
            let _ = stream.write_all(&body);
        }
    });
    Ok((format!("http://{addr}"), handle))
}

fn live_urls() -> HashMap<String, String> {
    let mut map = HashMap::new();
    if let Ok(raw) = std::env::var("IPKVM_CONFORMANCE_URLS") {
        for item in raw.split(',') {
            if let Some((k, v)) = item.split_once('=') {
                map.insert(k.trim().to_string(), v.trim().to_string());
            }
        }
    }
    map
}

#[test]
fn conformance_all_six_backends() -> Result<()> {
    let env_urls = live_urls();
    let pass = std::env::var("IPKVM_CONFORMANCE_PASS").unwrap_or_else(|_| {
        if env_urls.is_empty() {
            runtime_pass()
        } else {
            "test-pass".to_string()
        }
    });

    for kind in [
        BackendKind::Pikvm,
        BackendKind::Glkvm,
        BackendKind::Blikvm,
        BackendKind::Jetkvm,
        BackendKind::Nanokvm,
        BackendKind::Tinypilot,
    ] {
        let (url, handle) = if let Some(u) = env_urls.get(kind.as_str()) {
            (u.clone(), None)
        } else {
            let (u, h) = spawn_sim_server(kind)?;
            (u, Some(h))
        };

        let dev = DeviceConfig {
            id: format!("conf-{}", kind.as_str()),
            aliases: vec![],
            driver: kind,
            hosts: vec![HostEntry::Simple(url)],
            user: "admin".to_string(),
            keychain_service: None,
            password_file: None,
            ssh_alias: None,
            wol_cmd: None,
            tls_verify: Some(false),
            tls_pin_sha256: None,
            capabilities: None,
        };
        let backend = build_backend(&dev, Zeroizing::new(pass.clone())).unwrap();
        let status = backend.status().unwrap();
        assert!(status.online, "{kind:?} should report online");
        assert_eq!(status.driver, kind.as_str());

        let jpg = backend.snapshot().unwrap();
        assert!(
            jpg.starts_with(&[0xFF, 0xD8]),
            "{kind:?} snapshot should be JPEG"
        );

        backend.paste_text("hello").unwrap();
        backend.key_tap("Enter").unwrap();
        backend.mouse_move_abs(0, 0).unwrap();
        backend.mouse_button(MouseButton::Left, 1).unwrap();

        drop(handle);
    }
    Ok(())
}

#[test]
fn drivers_refuse_http_redirects_without_leaking_credentials() {
    let trap = TcpListener::bind("127.0.0.1:0").unwrap();
    let trap_addr = trap.local_addr().unwrap();
    trap.set_nonblocking(true).unwrap();
    let trap_hits = Arc::new(AtomicUsize::new(0));
    let trap_hits_bg = Arc::clone(&trap_hits);
    let _trap_thread = thread::spawn(move || {
        let mut buf = [0u8; 1024];
        for _ in 0..40 {
            if let Ok((mut s, _)) = trap.accept() {
                let _ = s.read(&mut buf);
                trap_hits_bg.fetch_add(1, Ordering::SeqCst);
            }
            thread::sleep(std::time::Duration::from_millis(10));
        }
    });

    for kind in [
        BackendKind::Pikvm,
        BackendKind::Tinypilot,
        BackendKind::Jetkvm,
    ] {
        let redir = TcpListener::bind("127.0.0.1:0").unwrap();
        let redir_addr = redir.local_addr().unwrap();
        let target = format!("http://{trap_addr}/steal");
        let h = thread::spawn(move || {
            if let Ok((mut s, _)) = redir.accept() {
                let mut buf = [0u8; 2048];
                let _ = s.read(&mut buf);
                let resp = format!(
                    "HTTP/1.1 302 Found\r\nLocation: {target}\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"
                );
                let _ = s.write_all(resp.as_bytes());
            }
        });
        let dev = DeviceConfig {
            id: format!("redir-{}", kind.as_str()),
            aliases: vec![],
            driver: kind,
            hosts: vec![HostEntry::Simple(format!("http://{redir_addr}"))],
            user: "admin".to_string(),
            keychain_service: None,
            password_file: None,
            ssh_alias: None,
            wol_cmd: None,
            tls_verify: Some(false),
            tls_pin_sha256: None,
            capabilities: None,
        };
        let backend = build_backend(&dev, Zeroizing::new(runtime_pass())).unwrap();
        assert!(
            backend.status().is_err(),
            "{kind:?} must refuse 302 redirects"
        );
        let _ = h.join();
    }
    thread::sleep(std::time::Duration::from_millis(100));
    assert_eq!(
        trap_hits.load(Ordering::SeqCst),
        0,
        "redirect trap listener must receive 0 requests"
    );
}

#[test]
fn config_rejects_malformed_tls_pin_sha256() {
    let valid_pin = "ab".repeat(32);
    let ok_toml = format!(
        "schema_version = 1\n[[devices]]\nid = \"d\"\ndriver = \"pikvm\"\nhosts = [\"https://kvm.local\"]\ntls_pin_sha256 = \"{valid_pin}\"\n"
    );
    let cfg: FleetConfig = toml::from_str(&ok_toml).unwrap();
    assert!(cfg.validate().is_ok());

    let bad_toml = "schema_version = 1\n[[devices]]\nid = \"d\"\ndriver = \"pikvm\"\nhosts = [\"https://kvm.local\"]\ntls_pin_sha256 = \"not-hex\"\n";
    let bad_cfg: FleetConfig = toml::from_str(bad_toml).unwrap();
    assert!(bad_cfg.validate().is_err());
}

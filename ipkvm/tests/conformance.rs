use ipkvm_rs::config::{BackendKind, DeviceConfig, HostEntry};
use ipkvm_rs::drivers::{build_backend, MouseButton};
use std::collections::HashMap;
use std::io::{Read, Write};
use std::net::TcpListener;
use std::thread;

fn runtime_pass() -> String {
    std::env::current_dir()
        .map(|p| {
            format!(
                "conf-{}",
                p.file_name().and_then(|s| s.to_str()).unwrap_or("x")
            )
        })
        .unwrap_or_else(|_| "conf-x".to_string())
}

fn minimal_jpeg() -> Vec<u8> {
    vec![
        0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, b'J', b'F', b'I', b'F', 0xFF, 0xD9,
    ]
}

fn spawn_sim_server(driver: BackendKind) -> (String, thread::JoinHandle<()>) {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let addr = listener.local_addr().unwrap();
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
    (format!("http://{addr}"), handle)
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
fn conformance_all_six_backends() {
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
            let (u, h) = spawn_sim_server(kind);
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
            capabilities: None,
        };
        let backend = build_backend(&dev, pass.clone()).unwrap();
        let status = backend.status().unwrap();
        assert!(status.online, "{:?} should report online", kind);
        assert_eq!(status.driver, kind.as_str());

        let jpg = backend.snapshot().unwrap();
        assert!(
            jpg.starts_with(&[0xFF, 0xD8]),
            "{:?} snapshot should be JPEG",
            kind
        );

        backend.paste_text("hello").unwrap();
        backend.key_tap("Enter").unwrap();
        backend.mouse_move_abs(0, 0).unwrap();
        backend.mouse_button(MouseButton::Left, 1).unwrap();

        drop(handle);
    }
}

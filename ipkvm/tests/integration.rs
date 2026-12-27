use image::{DynamicImage, ImageFormat, Rgb, RgbImage};
use ipkvm_rs::config::{BackendKind, Capability, DeviceConfig, FleetConfig};
use ipkvm_rs::coords::{normalized_to_hid, pixel_to_hid};
use ipkvm_rs::creds::read_secret_file;
use ipkvm_rs::drivers::{build_backend, KvmBackend};
use ipkvm_rs::mcp::serve_io;
use ipkvm_rs::policy::{
    append_audit, now_epoch_ms, require_capability, require_confirm, AuditEntry,
};
use ipkvm_rs::vision::{crop_to_png, frame_diff_pct, prune_screenshots, save_screenshot, NormCrop};
use std::io::{BufReader, Read, Write};
use std::net::TcpListener;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;
use std::thread;

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

fn make_jpeg(color: Rgb<u8>) -> Vec<u8> {
    let img = RgbImage::from_pixel(32, 24, color);
    let mut out = Vec::new();
    DynamicImage::ImageRgb8(img)
        .write_to(&mut std::io::Cursor::new(&mut out), ImageFormat::Jpeg)
        .unwrap();
    out
}

fn spawn_mock_kvmd(wake_on_first_snapshot: bool, nullable_hid: bool) -> String {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let addr = listener.local_addr().unwrap();
    let snap_count = Arc::new(AtomicUsize::new(0));
    let jpg = make_jpeg(Rgb([20, 120, 220]));

    thread::spawn(move || {
        for stream in listener.incoming().flatten() {
            let mut stream = stream;
            let mut buf = [0u8; 4096];
            let n = stream.read(&mut buf).unwrap_or(0);
            if n == 0 {
                continue;
            }
            let req = String::from_utf8_lossy(&buf[..n]);
            let path = req
                .lines()
                .next()
                .and_then(|l| l.split_whitespace().nth(1))
                .unwrap_or("/");

            let (status, ctype, body) = if path.starts_with("/api/streamer/snapshot") {
                let c = snap_count.fetch_add(1, Ordering::SeqCst);
                if wake_on_first_snapshot && c == 0 {
                    ("503 Service Unavailable", "text/plain", b"offline".to_vec())
                } else {
                    ("200 OK", "image/jpeg", jpg.clone())
                }
            } else if path.starts_with("/api/streamer") {
                (
                    "200 OK",
                    "application/json",
                    br#"{"ok":true,"result":{"streamer":{"hdmi":{"signal":true,"real_resolution":"1920x1080"},"source":{"resolution":{"width":1920,"height":1080}}}}}"#.to_vec(),
                )
            } else if path.starts_with("/api/hid") {
                let body = if nullable_hid {
                    r#"{"ok":true,"result":{"online":null,"connected":null,"mouse":{"absolute":null}}}"#
                } else {
                    r#"{"ok":true,"result":{"online":true,"connected":true,"mouse":{"absolute":true}}}"#
                };
                ("200 OK", "application/json", body.as_bytes().to_vec())
            } else {
                ("200 OK", "application/json", br#"{"ok":true}"#.to_vec())
            };

            let header = format!(
                "HTTP/1.1 {status}\r\nContent-Type: {ctype}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
                body.len()
            );
            let _ = stream.write_all(header.as_bytes());
            let _ = stream.write_all(&body);
        }
    });

    format!("http://{addr}")
}

#[test]
fn coords_conversion_and_bounds() {
    assert_eq!(normalized_to_hid(0.0, 0.0).unwrap(), (-32768, -32768));
    assert_eq!(normalized_to_hid(1.0, 1.0).unwrap(), (32767, 32767));
    let (mx, my) = pixel_to_hid(960, 540, 1920, 1080).unwrap();
    assert!(mx.abs() <= 1 && my.abs() <= 1);
    assert!(normalized_to_hid(-0.1, 0.5).is_err());
    assert!(normalized_to_hid(0.5, 1.2).is_err());
}

#[test]
fn config_alias_and_tls_defaults() {
    let toml_str = r#"
[[devices]]
id = "lab"
aliases = ["lab-kvm"]
driver = "glkvm"
hosts = ["kvm.example.ts.net", "192.0.2.10"]
capabilities = ["read", "input"]
"#;
    let cfg: FleetConfig = toml::from_str(toml_str).unwrap();
    let dev = cfg
        .resolve_device(None, Some("/usr/local/bin/lab-kvm"))
        .unwrap();
    assert_eq!(dev.id, "lab");
    assert!(dev.verify_tls_for_host("kvm.example.ts.net"));
    assert!(!dev.verify_tls_for_host("192.0.2.10"));
}

#[test]
fn creds_reject_insecure_permissions() {
    let dir = std::env::temp_dir().join(format!("ipkvm-cred-test-{}", now_epoch_ms()));
    std::fs::create_dir_all(&dir).unwrap();
    let pw_file = dir.join("pw");
    std::fs::write(&pw_file, "super-secret\n").unwrap();
    #[cfg(unix)]
    {
        std::fs::set_permissions(&pw_file, std::fs::Permissions::from_mode(0o644)).unwrap();
        assert!(read_secret_file(&pw_file).is_err());
        std::fs::set_permissions(&pw_file, std::fs::Permissions::from_mode(0o600)).unwrap();
        assert_eq!(read_secret_file(&pw_file).unwrap(), "super-secret");
    }
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn policy_and_audit_redaction() {
    let cfg = FleetConfig::default();
    let dev = DeviceConfig {
        id: "ro".into(),
        aliases: vec![],
        driver: BackendKind::Glkvm,
        hosts: vec!["192.0.2.1".into()],
        user: "admin".into(),
        keychain_service: None,
        password_file: None,
        ssh_alias: None,
        wol_cmd: None,
        tls_verify: Some(false),
        capabilities: Some(vec![Capability::Read]),
    };
    assert!(require_capability(&dev, &cfg, Capability::Read).is_ok());
    assert!(require_capability(&dev, &cfg, Capability::Input).is_err());
    assert!(require_capability(&dev, &cfg, Capability::Power).is_err());
    assert!(require_confirm("wol", false).is_err());
    assert!(require_confirm("wol", true).is_ok());

    let dir = std::env::temp_dir().join(format!("ipkvm-audit-test-{}", now_epoch_ms()));
    let audit = dir.join("audit.jsonl");
    append_audit(
        &audit,
        &AuditEntry {
            ts_epoch_ms: 1,
            device: "ro",
            action: "paste",
            ok: true,
            duration_ms: 10,
            detail: None,
            screenshot: None,
        },
    )
    .unwrap();
    let text = std::fs::read_to_string(&audit).unwrap();
    assert!(text.contains("\"action\":\"paste\""));
    #[cfg(unix)]
    {
        let mode = std::fs::metadata(&audit).unwrap().permissions().mode() & 0o777;
        assert_eq!(mode, 0o600);
    }
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn vision_diff_crop_and_prune() {
    let a = make_jpeg(Rgb([10, 10, 10]));
    let b = make_jpeg(Rgb([200, 200, 200]));
    assert!(frame_diff_pct(&a, &a).unwrap() < 0.01);
    assert!(frame_diff_pct(&a, &b).unwrap() > 90.0);

    let cropped = crop_to_png(&a, NormCrop::parse("0.0,0.0,0.5,0.5").unwrap()).unwrap();
    assert!(!cropped.is_empty());

    let dir = std::env::temp_dir().join(format!("ipkvm-prune-test-{}", now_epoch_ms()));
    for i in 0..4u64 {
        let p = save_screenshot(&dir, "d1", &a, 0).unwrap();
        let renamed = p.parent().unwrap().join(format!("{i:04}.jpg"));
        std::fs::rename(&p, &renamed).unwrap();
    }
    prune_screenshots(&dir.join("d1"), 2).unwrap();
    let left = std::fs::read_dir(dir.join("d1")).unwrap().count();
    assert_eq!(left, 2);
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn kvmd_failover_wake_and_nullable_pikvm_hid() {
    let mock_glkvm = spawn_mock_kvmd(true, false);
    let dev = DeviceConfig {
        id: "g1".into(),
        aliases: vec![],
        driver: BackendKind::Glkvm,
        hosts: vec!["http://127.0.0.1:1".into(), mock_glkvm],
        user: "admin".into(),
        keychain_service: None,
        password_file: None,
        ssh_alias: None,
        wol_cmd: None,
        tls_verify: Some(false),
        capabilities: Some(vec![Capability::Read, Capability::Input]),
    };
    let backend: Box<dyn KvmBackend> = build_backend(&dev, "pw".into()).unwrap();
    let status = backend.status().unwrap();
    assert!(status.online);
    assert_eq!(status.hdmi_signal, Some(true));
    assert_eq!(status.resolution.as_deref(), Some("1920x1080"));
    // First snapshot returns 503 -> triggers WS wake attempt -> retries -> 200 JPEG.
    let shot = backend.snapshot().unwrap();
    assert!(shot.starts_with(&[0xFF, 0xD8]));

    let mock_pikvm = spawn_mock_kvmd(false, true);
    let pdev = DeviceConfig {
        id: "p1".into(),
        driver: BackendKind::Pikvm,
        hosts: vec![mock_pikvm],
        ..dev.clone()
    };
    let pstatus = build_backend(&pdev, "pw".into()).unwrap().status().unwrap();
    assert_eq!(pstatus.hid_online, None);
    assert_eq!(pstatus.mouse_absolute, None);

    let reserved = DeviceConfig {
        id: "j1".into(),
        driver: BackendKind::Jetkvm,
        ..dev
    };
    assert!(build_backend(&reserved, "pw".into()).is_err());
}

#[test]
fn mcp_stdio_roundtrip_and_capability_denial() {
    let mock = spawn_mock_kvmd(false, false);
    let cfg: FleetConfig = toml::from_str(&format!(
        r#"
[defaults]
output_dir = "/tmp/ipkvm-mcp-test-shots"
audit_log = "/tmp/ipkvm-mcp-test-audit.jsonl"

[[devices]]
id = "mock"
driver = "glkvm"
hosts = ["{mock}"]
capabilities = ["read"]
"#
    ))
    .unwrap();
    let input = concat!(
        r#"{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}"#,
        "\n",
        r#"{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}"#,
        "\n",
        r#"{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"kvm_list_devices","arguments":{}}}"#,
        "\n",
        r#"{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"kvm_wol","arguments":{"device":"mock","confirm":false}}}"#,
        "\n"
    );
    let mut reader = BufReader::new(input.as_bytes());
    let mut out = Vec::new();
    serve_io(&cfg, &mut reader, &mut out).unwrap();
    let text = String::from_utf8(out).unwrap();
    let lines: Vec<serde_json::Value> = text
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    assert_eq!(lines.len(), 4);
    assert_eq!(lines[0]["result"]["serverInfo"]["name"], "ipkvm-rs");
    assert!(lines[1]["result"]["tools"].as_array().unwrap().len() >= 10);
    assert_eq!(lines[3]["result"]["isError"], true);
    let _ = std::fs::remove_dir_all("/tmp/ipkvm-mcp-test-shots");
    let _ = std::fs::remove_file("/tmp/ipkvm-mcp-test-audit.jsonl");
}

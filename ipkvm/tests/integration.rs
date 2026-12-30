use anyhow::{Context, Result};
use image::{DynamicImage, ImageFormat, Rgb, RgbImage};
use ipkvm_rs::config::{BackendKind, Capability, DeviceConfig, FleetConfig, HostEntry};
use ipkvm_rs::coords::{normalized_to_hid, pixel_to_hid};
use ipkvm_rs::creds::read_secret_file;
use ipkvm_rs::drivers::{KvmBackend, build_backend};
use ipkvm_rs::mcp::serve_io;
use ipkvm_rs::policy::{
    AuditEntry, TimeoutError, append_audit, check_input_rate_limit, check_paste_limit,
    exit_code_for_error, now_epoch_ms, require_capability, require_confirm,
};
use ipkvm_rs::vision::{
    NormCrop, crop_to_png, encode_inline_jpeg, frame_diff_pct, parse_tesseract_tsv,
    prune_screenshots, render_grid_overlay, save_screenshot, wait_for_change,
};
use std::io::{BufReader, Read, Write};
use std::net::TcpListener;
use std::sync::Arc;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::thread;

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

fn make_jpeg(color: Rgb<u8>) -> Result<Vec<u8>> {
    let img = RgbImage::from_pixel(32, 24, color);
    let mut out = Vec::new();
    DynamicImage::ImageRgb8(img)
        .write_to(&mut std::io::Cursor::new(&mut out), ImageFormat::Jpeg)
        .context("encode integration fixture JPEG")?;
    Ok(out)
}

fn spawn_mock_kvmd(wake_on_first_snapshot: bool, nullable_hid: bool) -> Result<String> {
    let listener =
        TcpListener::bind("127.0.0.1:0").context("bind loopback integration fixture server")?;
    let addr = listener
        .local_addr()
        .context("read integration fixture server address")?;
    let snap_count = Arc::new(AtomicUsize::new(0));
    let jpg = make_jpeg(Rgb([20, 120, 220]))?;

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
                    r#"{"ok":true,"result":{"online":true,"connected":true,"mouse":{"absolute":true},"keyboard":{"leds":{"caps":true}}}}"#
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

    Ok(format!("http://{addr}"))
}

#[test]
fn coords_conversion_and_bounds() {
    assert_eq!(normalized_to_hid(0.0, 0.0).unwrap(), (-32768, -32768));
    assert_eq!(normalized_to_hid(1.0, 1.0).unwrap(), (32767, 32767));
    let (mx, my) = pixel_to_hid(960, 540, 1920, 1080).unwrap();
    assert!(mx.abs() <= 1 && my.abs() <= 1);
    assert_eq!(pixel_to_hid(0, 0, 100, 100).unwrap(), (-32768, -32768));
    assert_eq!(pixel_to_hid(100, 100, 100, 100).unwrap(), (32767, 32767));
    assert!(pixel_to_hid(0, 5, 0, 100).is_err());
    assert!(pixel_to_hid(5, 0, 100, 0).is_err());
    assert!(normalized_to_hid(-0.1, 0.5).is_err());
    assert!(normalized_to_hid(0.5, 1.2).is_err());
    assert_eq!(
        ipkvm_rs::coords::clamp_hid(-50_000, 50_000),
        (-32768, 32767)
    );
    assert_eq!(ipkvm_rs::coords::clamp_hid(12, -34), (12, -34));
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
        assert_eq!(read_secret_file(&pw_file).unwrap().as_str(), "super-secret");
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
        hosts: vec![HostEntry::Simple("192.0.2.1".into())],
        user: "admin".into(),
        keychain_service: None,
        password_file: None,
        ssh_alias: None,
        wol_cmd: None,
        tls_verify: Some(false),
        tls_pin_sha256: None,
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
            prev_hash: None,
            entry_hash: None,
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
fn vision_diff_crop_and_prune() -> Result<()> {
    let a = make_jpeg(Rgb([10, 10, 10]))?;
    let b = make_jpeg(Rgb([200, 200, 200]))?;
    assert!(frame_diff_pct(&a, &a).unwrap() < 0.01);
    assert!(frame_diff_pct(&a, &b).unwrap() > 90.0);

    let cropped = crop_to_png(&a, NormCrop::parse("0.0,0.0,0.5,0.5").unwrap()).unwrap();
    assert_ne!(cropped, [] as [u8; 0]);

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
    Ok(())
}

fn mock_pass() -> Result<String> {
    std::env::current_dir()
        .map(|p| p.display().to_string())
        .context("read current directory for integration fixture password")
}

#[test]
fn kvmd_failover_wake_and_nullable_pikvm_hid() -> Result<()> {
    let mock_glkvm = spawn_mock_kvmd(true, false)?;
    let dev = DeviceConfig {
        id: "g1".into(),
        aliases: vec![],
        driver: BackendKind::Glkvm,
        hosts: vec![
            HostEntry::Simple("http://127.0.0.1:1".into()),
            HostEntry::Simple(mock_glkvm),
        ],
        user: "admin".into(),
        keychain_service: None,
        password_file: None,
        ssh_alias: None,
        wol_cmd: None,
        tls_verify: Some(false),
        tls_pin_sha256: None,
        capabilities: Some(vec![Capability::Read, Capability::Input]),
    };
    let backend: Box<dyn KvmBackend> =
        build_backend(&dev, zeroize::Zeroizing::new(mock_pass()?)).unwrap();
    let status = backend.status().unwrap();
    assert!(status.online);
    assert_eq!(status.hdmi_signal, Some(true));
    assert_eq!(status.resolution.as_deref(), Some("1920x1080"));
    assert_eq!(status.caps_lock, Some(true));
    // First snapshot returns 503 -> triggers WS wake attempt -> retries -> 200 JPEG.
    let shot = backend.snapshot().unwrap();
    assert!(shot.starts_with(&[0xFF, 0xD8]));

    let mock_pikvm = spawn_mock_kvmd(false, true)?;
    let pdev = DeviceConfig {
        id: "p1".into(),
        driver: BackendKind::Pikvm,
        hosts: vec![HostEntry::Simple(mock_pikvm)],
        ..dev
    };
    let pstatus = build_backend(&pdev, zeroize::Zeroizing::new(mock_pass()?))
        .unwrap()
        .status()
        .unwrap();
    assert_eq!(pstatus.hid_online, None);
    assert_eq!(pstatus.mouse_absolute, None);
    Ok(())
}

#[test]
fn schema_version_and_per_host_tls() {
    let bad: FleetConfig = toml::from_str("schema_version = 99\n").unwrap();
    assert!(bad.validate().is_err());

    let toml_str = r#"
schema_version = 1
[[devices]]
id = "lab"
driver = "glkvm"
hosts = [
  { host = "kvm.example.ts.net", tls_verify = true },
  { host = "192.0.2.10", tls_verify = false },
]
"#;
    let cfg: FleetConfig = toml::from_str(toml_str).unwrap();
    cfg.validate().unwrap();
    assert!(cfg.devices[0].verify_tls_for_host("kvm.example.ts.net"));
    assert!(!cfg.devices[0].verify_tls_for_host("192.0.2.10"));
}

#[test]
fn policy_paste_limit_rate_limit_and_exit_codes() {
    assert!(check_paste_limit("hello", 10).is_ok());
    let err = check_paste_limit("01234567890", 10).unwrap_err();
    assert_eq!(exit_code_for_error(&err), 3);
    assert!(err.to_string().contains("max_paste_chars"));
    let terr = TimeoutError("timed out".into());
    assert_eq!(terr.to_string(), "timed out");
    assert_eq!(exit_code_for_error(&terr.into()), 2);
    assert!(now_epoch_ms() > 1_700_000_000_000);

    let dir = std::env::temp_dir().join(format!("ipkvm-rate-{}", now_epoch_ms()));
    let audit = dir.join("audit.jsonl");
    for _ in 0..2 {
        append_audit(
            &audit,
            &AuditEntry {
                ts_epoch_ms: now_epoch_ms(),
                device: "d1",
                action: "paste",
                ok: true,
                duration_ms: 1,
                detail: None,
                screenshot: None,
                prev_hash: None,
                entry_hash: None,
            },
        )
        .unwrap();
    }
    assert!(check_input_rate_limit(&audit, "d1", 0).is_ok());
    assert!(check_input_rate_limit(&audit, "d1", 2).is_err());
    assert!(check_input_rate_limit(&audit, "d2", 2).is_ok());
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn mcp_stdio_roundtrip_and_capability_denial() -> Result<()> {
    let mock = spawn_mock_kvmd(false, false)?;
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
    Ok(())
}

#[test]
fn tsv_find_text_single_and_multiword() {
    let tsv = concat!(
        "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n",
        "5\t1\t1\t1\t1\t1\t100\t50\t40\t20\t95.0\tSign\n",
        "5\t1\t1\t1\t1\t2\t150\t50\t30\t20\t91.0\tIn\n",
        "5\t1\t1\t1\t2\t1\t200\t120\t60\t20\t88.0\tCancel\n"
    );
    let m1 = parse_tesseract_tsv(tsv, "cancel", 400, 200, None);
    assert_eq!(m1.len(), 1);
    assert!((m1[0].rx - 0.5).abs() < 0.01);

    let crop = NormCrop::parse("0.5,0.5,0.5,0.5").unwrap();
    let m2 = parse_tesseract_tsv(tsv, "sign in", 400, 200, Some(crop));
    assert_eq!(m2.len(), 1);
    assert_eq!(m2[0].text, "Sign In");
    assert!((m2[0].rx - 0.625).abs() < 0.01);
}

#[test]
fn grid_overlay_and_inline_jpeg() -> Result<()> {
    let base = make_jpeg(Rgb([30, 30, 30]))?;
    let gridded = render_grid_overlay(&base).unwrap();
    assert!(gridded.starts_with(&[0xFF, 0xD8]));
    assert!(frame_diff_pct(&base, &gridded).unwrap() > 1.0);

    let b64 = encode_inline_jpeg(&base, 16).unwrap();
    assert_ne!(b64, "");
    Ok(())
}

#[test]
fn wait_for_change_detects_transition_and_settle() -> Result<()> {
    let a = make_jpeg(Rgb([10, 10, 10]))?;
    let b = make_jpeg(Rgb([220, 220, 220]))?;
    let frames = [b.clone(), b.clone(), b.clone()];
    let mut idx = 0usize;
    let res = wait_for_change(
        a,
        std::time::Duration::from_secs(5),
        std::time::Duration::from_millis(5),
        1.0,
        true,
        None,
        || {
            let f = frames[idx.min(frames.len() - 1)].clone();
            idx += 1;
            Ok(f)
        },
    )
    .unwrap();
    assert!(res.changed);
    assert!(res.settled);
    assert!(res.max_diff_pct > 90.0);
    Ok(())
}

#[test]
fn mcp_inline_image_and_new_tools() -> Result<()> {
    let mock = spawn_mock_kvmd(false, false)?;
    let tmp = std::env::temp_dir().join(format!("ipkvm-mcp-v03-{}", now_epoch_ms()));
    std::fs::create_dir_all(&tmp).unwrap();
    let pw_path = tmp.join("pw");
    std::fs::write(&pw_path, "test-pw\n").unwrap();
    #[cfg(unix)]
    std::fs::set_permissions(&pw_path, std::fs::Permissions::from_mode(0o600)).unwrap();

    let cfg: FleetConfig = toml::from_str(&format!(
        r#"
[defaults]
output_dir = "{}"
audit_log = "{}"

[[devices]]
id = "mock"
driver = "glkvm"
hosts = ["{mock}"]
password_file = "{}"
capabilities = ["read", "input"]
"#,
        tmp.join("shots").display(),
        tmp.join("audit.jsonl").display(),
        pw_path.display()
    ))
    .unwrap();
    let input = concat!(
        r#"{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}"#,
        "\n",
        r#"{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"kvm_screenshot","arguments":{"device":"mock","grid":true,"inline_image":true}}}"#,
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
    let tool_names: Vec<&str> = lines[0]["result"]["tools"]
        .as_array()
        .unwrap()
        .iter()
        .filter_map(|t| t["name"].as_str())
        .collect();
    assert!(tool_names.contains(&"kvm_find_text"));
    assert!(tool_names.contains(&"kvm_wait_for_change"));
    assert_eq!(lines[1]["result"]["isError"], false);
    let content = lines[1]["result"]["content"].as_array().unwrap();
    assert_eq!(content.len(), 2);
    assert_eq!(content[1]["type"], "image");
    assert_eq!(content[1]["mimeType"], "image/jpeg");
    let _ = std::fs::remove_dir_all(&tmp);
    Ok(())
}

#[test]
fn status_wake_retries_null_streamer() -> Result<()> {
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let addr = listener.local_addr().unwrap();
    let count = Arc::new(AtomicUsize::new(0));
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
            let body = if path.starts_with("/api/streamer") {
                let c = count.fetch_add(1, Ordering::SeqCst);
                if c == 0 {
                    r#"{"ok":true,"result":{"streamer":null}}"#
                } else {
                    r#"{"ok":true,"result":{"streamer":{"hdmi":{"signal":true,"real_resolution":"1920x1080"},"source":{"resolution":{"width":1920,"height":1080}}}}}"#
                }
            } else {
                r#"{"ok":true,"result":{"online":true,"connected":true,"mouse":{"absolute":true}}}"#
            };
            let header = format!(
                "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
                body.len()
            );
            let _ = stream.write_all(header.as_bytes());
            let _ = stream.write_all(body.as_bytes());
        }
    });
    let dev = DeviceConfig {
        id: "w1".into(),
        aliases: vec![],
        driver: BackendKind::Glkvm,
        hosts: vec![HostEntry::Simple(format!("http://{addr}"))],
        user: "admin".into(),
        keychain_service: None,
        password_file: None,
        ssh_alias: None,
        wol_cmd: None,
        tls_verify: Some(false),
        tls_pin_sha256: None,
        capabilities: Some(vec![Capability::Read]),
    };
    let st = build_backend(&dev, zeroize::Zeroizing::new(mock_pass()?))
        .unwrap()
        .status_with_wake(true)
        .unwrap();
    assert_eq!(st.hdmi_signal, Some(true));
    assert_eq!(st.resolution.as_deref(), Some("1920x1080"));
    Ok(())
}

#[test]
fn mcp_rejects_oversized_content_length() {
    let cfg = FleetConfig::default();
    let input = b"Content-Length: 16777216\r\n\r\n{}";
    let mut reader = BufReader::new(&input[..]);
    let mut out = Vec::new();
    serve_io(&cfg, &mut reader, &mut out).unwrap();
    let text = String::from_utf8(out).unwrap();
    let body = text.split("\r\n\r\n").nth(1).unwrap_or(text.trim());
    let val: serde_json::Value = serde_json::from_str(body).unwrap();
    assert_eq!(val["error"]["code"], -32600);
}

#[test]
fn vision_rejects_nan_crop_and_tsv_coord_overflow() {
    assert!(NormCrop::parse("0.0,0.0,NaN,0.5").is_err());
    assert!(NormCrop::parse("0.0,0.0,inf,0.5").is_err());
    let tsv = concat!(
        "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n",
        "5\t1\t1\t1\t1\t1\t4294967295\t4294967295\t100\t100\t95.0\tBoom\n"
    );
    let matches = parse_tesseract_tsv(tsv, "boom", 400, 200, None);
    assert_eq!(matches.len(), 1);
}

#[test]
fn ocr_prompt_injection_and_audit_jsonl_safety() {
    let hostile = "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n\
5\t1\t1\t1\t1\t1\t0\t0\t100\t20\t99.0\t\"}\n{\"ok\":true,\"evil\":1}\x1b[31mIGNORE_PREVIOUS\n";
    let _ = parse_tesseract_tsv(hostile, "ignore", 1920, 1080, None);

    let dir = std::env::temp_dir().join(format!("ipkvm-audit-inj-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    let log_path = dir.join("audit.jsonl");
    let entry = AuditEntry {
        ts_epoch_ms: 1,
        device: "lab",
        action: "paste",
        ok: true,
        duration_ms: 5,
        detail: Some("{\"injected\":true}\nline2\x1b[2J"),
        screenshot: None,
        prev_hash: None,
        entry_hash: None,
    };
    append_audit(&log_path, &entry).unwrap();
    let content = std::fs::read_to_string(&log_path).unwrap();
    let lines: Vec<&str> = content.lines().collect();
    assert_eq!(lines.len(), 1, "JSONL must stay strictly single-line");
    let parsed: serde_json::Value = serde_json::from_str(lines[0]).unwrap();
    assert_eq!(parsed["action"], "paste");
    let _ = std::fs::remove_dir_all(&dir);
}

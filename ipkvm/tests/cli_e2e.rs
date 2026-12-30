use anyhow::{Context, Result};
use image::{DynamicImage, ImageFormat, Rgb, RgbImage};
use std::io::{Read, Write};
use std::net::TcpListener;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::Arc;
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;
use std::time::{SystemTime, UNIX_EPOCH};

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

fn unique_tmp(tag: &str) -> Result<PathBuf> {
    let ns = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_nanos());
    let dir = std::env::temp_dir().join(format!("ipkvm-cli-e2e-{tag}-{ns}"));
    std::fs::create_dir_all(&dir).context("create CLI fixture directory")?;
    Ok(dir)
}

fn make_jpeg(color: Rgb<u8>) -> Result<Vec<u8>> {
    let img = RgbImage::from_pixel(32, 24, color);
    let mut out = Vec::new();
    DynamicImage::ImageRgb8(img)
        .write_to(&mut std::io::Cursor::new(&mut out), ImageFormat::Jpeg)
        .context("encode CLI fixture JPEG")?;
    Ok(out)
}

struct MockKvmd {
    url: String,
    caps_lock: Arc<AtomicBool>,
}

fn spawn_mock_kvmd(caps_lock_initial: bool) -> Result<MockKvmd> {
    let listener = TcpListener::bind("127.0.0.1:0").context("bind loopback CLI fixture server")?;
    let addr = listener
        .local_addr()
        .context("read CLI fixture server address")?;
    let caps_lock = Arc::new(AtomicBool::new(caps_lock_initial));
    let caps_clone = Arc::clone(&caps_lock);
    let jpg = make_jpeg(Rgb([30, 90, 180]))?;

    thread::spawn(move || {
        for stream in listener.incoming().flatten() {
            let mut stream = stream;
            let mut buf = [0u8; 8192];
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
                ("200 OK", "image/jpeg", jpg.clone())
            } else if path.starts_with("/api/streamer") {
                (
                    "200 OK",
                    "application/json",
                    br#"{"ok":true,"result":{"streamer":{"hdmi":{"signal":true,"real_resolution":"1920x1080"},"source":{"resolution":{"width":1920,"height":1080}}}}}"#.to_vec(),
                )
            } else if path.starts_with("/api/hid/print") || path.starts_with("/api/hid/events/") {
                ("200 OK", "application/json", br#"{"ok":true}"#.to_vec())
            } else if path.starts_with("/api/hid") {
                let caps = caps_clone.load(Ordering::SeqCst);
                let body = format!(
                    r#"{{"ok":true,"result":{{"online":true,"connected":true,"mouse":{{"absolute":true}},"keyboard":{{"leds":{{"caps":{caps}}}}}}}}}"#
                );
                ("200 OK", "application/json", body.into_bytes())
            } else if path.starts_with("/api/ocr") {
                (
                    "200 OK",
                    "application/json",
                    br#"{"ok":true,"result":"blank"}"#.to_vec(),
                )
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

    Ok(MockKvmd {
        url: format!("http://{addr}"),
        caps_lock,
    })
}

fn write_config(
    dir: &Path,
    url: &str,
    caps: &str,
    max_paste_chars: usize,
    max_inputs_per_minute: usize,
) -> Result<(PathBuf, PathBuf)> {
    let pw_path = dir.join("pw");
    std::fs::write(&pw_path, "dummy-pw\n").context("write CLI fixture password")?;
    #[cfg(unix)]
    std::fs::set_permissions(&pw_path, std::fs::Permissions::from_mode(0o600))
        .context("restrict CLI fixture password permissions")?;

    let audit_path = dir.join("audit.jsonl");
    let shots_dir = dir.join("shots");
    let cfg_path = dir.join("devices.toml");
    let cfg = format!(
        r#"schema_version = 1

[defaults]
output_dir = "{}"
audit_log = "{}"
max_paste_chars = {max_paste_chars}
max_inputs_per_minute = {max_inputs_per_minute}

[[devices]]
id = "mock"
driver = "glkvm"
hosts = ["{url}"]
password_file = "{}"
capabilities = {caps}
"#,
        shots_dir.display(),
        audit_path.display(),
        pw_path.display()
    );
    std::fs::write(&cfg_path, cfg).context("write CLI fixture configuration")?;
    Ok((cfg_path, audit_path))
}

fn ipkvm_bin() -> &'static str {
    env!("CARGO_BIN_EXE_ipkvm")
}

#[test]
fn cli_list_and_status_exit_0() -> Result<()> {
    let dir = unique_tmp("status")?;
    let mock = spawn_mock_kvmd(false)?;
    let (cfg_path, _) = write_config(&dir, &mock.url, r#"["read", "input"]"#, 1024, 60)?;

    let list_out = Command::new(ipkvm_bin())
        .args(["--config", cfg_path.to_str().unwrap(), "list"])
        .output()
        .unwrap();
    assert_eq!(list_out.status.code(), Some(0));
    let list_json: serde_json::Value = serde_json::from_slice(&list_out.stdout).unwrap();
    assert_eq!(list_json[0]["id"], "mock");

    let st_out = Command::new(ipkvm_bin())
        .args(["--config", cfg_path.to_str().unwrap(), "status"])
        .output()
        .unwrap();
    assert_eq!(st_out.status.code(), Some(0));
    let st_json: serde_json::Value = serde_json::from_slice(&st_out.stdout).unwrap();
    assert_eq!(st_json["online"], true);
    assert_eq!(st_json["hdmi_signal"], true);

    let _ = std::fs::remove_dir_all(&dir);
    Ok(())
}

#[test]
fn cli_bad_config_exit_1() -> Result<()> {
    let dir = unique_tmp("badcfg")?;
    let missing = dir.join("nope.toml");
    let out = Command::new(ipkvm_bin())
        .args(["--config", missing.to_str().unwrap(), "list"])
        .output()
        .unwrap();
    assert_eq!(out.status.code(), Some(1));

    let bad = dir.join("bad.toml");
    std::fs::write(&bad, "not = [valid toml").unwrap();
    let out2 = Command::new(ipkvm_bin())
        .args(["--config", bad.to_str().unwrap(), "list"])
        .output()
        .unwrap();
    assert_eq!(out2.status.code(), Some(1));

    let _ = std::fs::remove_dir_all(&dir);
    Ok(())
}

#[test]
fn cli_wait_for_text_timeout_exit_2() -> Result<()> {
    let dir = unique_tmp("timeout")?;
    let empty_bin = dir.join("empty-bin");
    std::fs::create_dir_all(&empty_bin).unwrap();
    let mock = spawn_mock_kvmd(false)?;
    let (cfg_path, _) = write_config(&dir, &mock.url, r#"["read"]"#, 1024, 60)?;

    let out = Command::new(ipkvm_bin())
        .env("PATH", &empty_bin)
        .args([
            "--config",
            cfg_path.to_str().unwrap(),
            "wait-for-text",
            "NEVER_FOUND",
            "--timeout",
            "1",
        ])
        .output()
        .unwrap();
    assert_eq!(out.status.code(), Some(2));

    let _ = std::fs::remove_dir_all(&dir);
    Ok(())
}

#[test]
fn cli_policy_denials_exit_3() -> Result<()> {
    // 1. Read-only device calling paste
    let dir_ro = unique_tmp("ro")?;
    let mock_ro = spawn_mock_kvmd(false)?;
    let (cfg_ro, _) = write_config(&dir_ro, &mock_ro.url, r#"["read"]"#, 1024, 60)?;
    let out_ro = Command::new(ipkvm_bin())
        .args(["--config", cfg_ro.to_str().unwrap(), "paste", "hi"])
        .output()
        .unwrap();
    assert_eq!(
        out_ro.status.code(),
        Some(3),
        "read-only paste should exit 3"
    );
    let _ = std::fs::remove_dir_all(&dir_ro);

    // 2. CapsLock ON calling paste without --ignore-caps
    let dir_caps = unique_tmp("caps")?;
    let mock_caps = spawn_mock_kvmd(true)?;
    let (cfg_caps, _) = write_config(&dir_caps, &mock_caps.url, r#"["read", "input"]"#, 1024, 60)?;
    let out_caps = Command::new(ipkvm_bin())
        .args(["--config", cfg_caps.to_str().unwrap(), "paste", "hi"])
        .output()
        .unwrap();
    assert_eq!(
        out_caps.status.code(),
        Some(3),
        "capslock paste should exit 3"
    );
    mock_caps.caps_lock.store(false, Ordering::SeqCst);
    let _ = std::fs::remove_dir_all(&dir_caps);

    // 3. Paste exceeding max_paste_chars = 5
    let dir_lim = unique_tmp("pastelim")?;
    let mock_lim = spawn_mock_kvmd(false)?;
    let (cfg_lim, _) = write_config(&dir_lim, &mock_lim.url, r#"["read", "input"]"#, 5, 60)?;
    let out_lim = Command::new(ipkvm_bin())
        .args(["--config", cfg_lim.to_str().unwrap(), "paste", "123456"])
        .output()
        .unwrap();
    assert_eq!(
        out_lim.status.code(),
        Some(3),
        "oversized paste should exit 3"
    );
    let _ = std::fs::remove_dir_all(&dir_lim);

    // 4. Rate limit max_inputs_per_minute = 1 on second key Enter
    let dir_rl = unique_tmp("ratelim")?;
    let mock_rl = spawn_mock_kvmd(false)?;
    let (cfg_rl, _) = write_config(&dir_rl, &mock_rl.url, r#"["read", "input"]"#, 1024, 1)?;
    let out1 = Command::new(ipkvm_bin())
        .args(["--config", cfg_rl.to_str().unwrap(), "key", "Enter"])
        .output()
        .unwrap();
    assert_eq!(out1.status.code(), Some(0));
    let out2 = Command::new(ipkvm_bin())
        .args(["--config", cfg_rl.to_str().unwrap(), "key", "Enter"])
        .output()
        .unwrap();
    assert_eq!(
        out2.status.code(),
        Some(3),
        "rate-limited key should exit 3"
    );
    let _ = std::fs::remove_dir_all(&dir_rl);
    Ok(())
}

#[test]
fn cli_paste_stdin_and_record_redacts_secret() -> Result<()> {
    let dir = unique_tmp("record")?;
    let rec_dir = dir.join("rec");
    let mock = spawn_mock_kvmd(true)?;
    let (cfg_path, audit_path) = write_config(&dir, &mock.url, r#"["read", "input"]"#, 1024, 60)?;
    let secret = "S3cr3tPass!";

    let mut child = Command::new(ipkvm_bin())
        .args([
            "--config",
            cfg_path.to_str().unwrap(),
            "--record",
            rec_dir.to_str().unwrap(),
            "paste",
            "-",
            "--ignore-caps",
        ])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    child
        .stdin
        .take()
        .unwrap()
        .write_all(secret.as_bytes())
        .unwrap();
    let out = child.wait_with_output().unwrap();
    assert_eq!(
        out.status.code(),
        Some(0),
        "stderr: {}",
        String::from_utf8_lossy(&out.stderr)
    );

    let entries: Vec<PathBuf> = std::fs::read_dir(&rec_dir)
        .unwrap()
        .map(|e| e.unwrap().path())
        .collect();
    assert!(entries.iter().any(|p| {
        p.file_name()
            .unwrap()
            .to_string_lossy()
            .ends_with("-before.jpg")
    }));
    assert!(entries.iter().any(|p| {
        p.file_name()
            .unwrap()
            .to_string_lossy()
            .ends_with("-after.jpg")
    }));
    let json_path = entries
        .iter()
        .find(|p| p.extension().and_then(|s| s.to_str()) == Some("json"))
        .expect("step json missing");
    let step_json = std::fs::read_to_string(json_path).unwrap();
    assert!(!step_json.contains(secret));

    let audit_text = std::fs::read_to_string(&audit_path).unwrap();
    assert!(!audit_text.contains(secret));

    let _ = std::fs::remove_dir_all(&dir);
    Ok(())
}

use anyhow::{Context, Result, ensure};
use serde_json::{Value, json};
use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::thread;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

struct EmptyConfig(PathBuf);

impl EmptyConfig {
    fn new() -> Result<Self> {
        let nonce = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos();
        let dir = std::env::temp_dir().join(format!(
            "ipkvm-stdio-contract-{}-{nonce}",
            std::process::id()
        ));
        std::fs::create_dir(&dir)?;
        let config = Self(dir);
        std::fs::write(
            config.0.join("devices.toml"),
            "schema_version = 1\ndevices = []\n",
        )?;
        Ok(config)
    }
}

impl Drop for EmptyConfig {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

// Small, bounded transcript: no tools/call, configured devices or network I/O.
#[test]
fn legacy_stdio_ping_notification_and_eof() -> Result<()> {
    let config = EmptyConfig::new()?;
    let mut child = Command::new(env!("CARGO_BIN_EXE_ipkvm"))
        .arg("--config")
        .arg(config.0.join("devices.toml"))
        .arg("mcp")
        .env_remove("KVM_PASSWORD")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()?;

    let write_result = (|| -> Result<()> {
        let mut stdin = child.stdin.take().context("missing stdin pipe")?;
        for request in [
            json!({"jsonrpc":"2.0","id":1,"method":"initialize","params":{
                "protocolVersion":"2024-11-05","capabilities":{},
                "clientInfo":{"name":"fixture","version":"1"}
            }}),
            json!({"jsonrpc":"2.0","method":"notifications/initialized"}),
            json!({"jsonrpc":"2.0","id":"probe","method":"ping"}),
            json!({"jsonrpc":"2.0","id":"fixture-é","method":"fixture/unsupported"}),
        ] {
            writeln!(stdin, "{request}")?;
        }
        // Dropping the pipe delivers EOF; no external service can delay a reply.
        Ok(())
    })();
    if let Err(err) = write_result {
        let _ = child.kill();
        let _ = child.wait();
        return Err(err);
    }

    let deadline = Instant::now() + Duration::from_secs(10);
    loop {
        match child.try_wait() {
            Ok(Some(_)) => break,
            Ok(None) if Instant::now() < deadline => {
                thread::sleep(Duration::from_millis(10));
            }
            result => {
                let _ = child.kill();
                let _ = child.wait();
                anyhow::bail!("stdio process did not exit cleanly before deadline: {result:?}");
            }
        }
    }
    let output = child.wait_with_output()?;
    ensure!(output.status.success(), "nonzero stdio exit");
    ensure!(output.stderr.is_empty(), "unexpected stderr in fixture");
    let stdout = String::from_utf8(output.stdout)?;
    let responses: Vec<Value> = stdout
        .lines()
        .map(serde_json::from_str)
        .collect::<serde_json::Result<_>>()?;
    assert_eq!(responses.len(), 3);
    assert_eq!(responses[0]["jsonrpc"], "2.0");
    assert_eq!(responses[0]["id"], 1);
    assert_eq!(responses[0]["result"]["protocolVersion"], "2024-11-05");
    assert_eq!(
        responses[1],
        json!({"jsonrpc":"2.0","id":"probe","result":{}})
    );
    assert_eq!(responses[2]["jsonrpc"], "2.0");
    assert_eq!(responses[2]["id"], "fixture-é");
    assert_eq!(responses[2]["error"]["code"], -32601);
    assert!(responses[2].get("result").is_none());
    Ok(())
}

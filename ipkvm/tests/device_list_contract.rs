use anyhow::{Context, Result, anyhow, ensure};
use serde_json::{Value, json};
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Output, Stdio};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::thread::{self, JoinHandle};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

const FIXTURE: &str = r#"
schema_version = 1
[defaults]
capabilities = ["observe"]
[[devices]]
id = "fixture-é"
aliases = ["fixture-alias"]
driver = "glkvm"
hosts = ["fixture.invalid"]
user = "fixture-user"
password_file = "absent-credential.fixture"
ssh_alias = "unused-fixture"
wol_cmd = "unused-fixture"
[[devices]]
id = "fixture-two"
driver = "pikvm"
hosts = [{ host = "alternate.invalid", tls_verify = false }, { host = "other.invalid" }]
capabilities = ["read", "input"]
[[devices]]
id = "fixture-empty"
driver = "jetkvm"
hosts = []
capabilities = []
"#;

fn expected_data() -> Value {
    json!({"devices": [
        {"id":"fixture-é", "driver":"glkvm", "aliases":["fixture-alias"],
         "hosts":["fixture.invalid"], "capabilities":["observe"]},
        {"id":"fixture-two", "driver":"pikvm", "aliases":[],
         "hosts":[{"host":"alternate.invalid", "tls_verify":false},
                  {"host":"other.invalid", "tls_verify":null}],
         "capabilities":["read", "input"]},
        {"id":"fixture-empty", "driver":"jetkvm", "aliases":[],
         "hosts":[], "capabilities":[]}
    ]})
}

struct Fixture(PathBuf);

impl Fixture {
    fn new(config: &str) -> Result<Self> {
        static NEXT_ID: AtomicUsize = AtomicUsize::new(0);
        let nonce = SystemTime::now().duration_since(UNIX_EPOCH)?.as_nanos();
        let serial = NEXT_ID.fetch_add(1, Ordering::Relaxed);
        let dir = std::env::temp_dir().join(format!(
            "ipkvm-list-contract-{}-{nonce}-{serial}",
            std::process::id()
        ));
        std::fs::create_dir(&dir)?;
        let fixture = Self(dir);
        std::fs::write(fixture.config(), config)?;
        Ok(fixture)
    }

    fn config(&self) -> PathBuf {
        self.0.join("devices.toml")
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

struct ChildGuard(Child);

impl Drop for ChildGuard {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

fn read_pipe<R: Read + Send + 'static>(mut pipe: R) -> JoinHandle<std::io::Result<Vec<u8>>> {
    thread::spawn(move || {
        let mut bytes = Vec::new();
        pipe.read_to_end(&mut bytes)?;
        Ok(bytes)
    })
}

// Only local configuration metadata is requested. No mock server, device,
// credential file, backend helper or network access is needed.
fn run(config: &Path, args: &[&str], requests: &[Value]) -> Result<Output> {
    let mut child = ChildGuard(
        Command::new(env!("CARGO_BIN_EXE_ipkvm"))
            .arg("--config")
            .arg(config)
            .args(args)
            .current_dir(config.parent().context("configuration has no parent")?)
            .env_remove("KVM_PASSWORD")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()?,
    );
    let stdout = read_pipe(child.0.stdout.take().context("missing stdout pipe")?);
    let stderr = read_pipe(child.0.stderr.take().context("missing stderr pipe")?);
    {
        let mut stdin = child.0.stdin.take().context("missing stdin pipe")?;
        for request in requests {
            writeln!(stdin, "{request}")?;
        }
    }
    let deadline = Instant::now() + Duration::from_secs(10);
    let status = loop {
        if let Some(status) = child.0.try_wait()? {
            break status;
        }
        ensure!(
            Instant::now() < deadline,
            "fixture process exceeded deadline"
        );
        thread::sleep(Duration::from_millis(10));
    };
    Ok(Output {
        status,
        stdout: stdout
            .join()
            .map_err(|_| anyhow!("stdout reader panicked"))??,
        stderr: stderr
            .join()
            .map_err(|_| anyhow!("stderr reader panicked"))??,
    })
}

fn successful_json(output: &Output) -> Result<Value> {
    ensure!(output.status.success(), "fixture command failed");
    ensure!(output.stderr.is_empty(), "unexpected fixture diagnostics");
    Ok(serde_json::from_slice(&output.stdout)?)
}

#[test]
fn default_list_output_is_preserved() -> Result<()> {
    let fixture = Fixture::new(FIXTURE)?;
    let output = run(&fixture.config(), &["list"], &[])?;
    let expected = expected_data()["devices"].clone();
    assert_eq!(successful_json(&output)?, expected);
    assert_eq!(
        String::from_utf8(output.stdout)?,
        format!("{}\n", serde_json::to_string_pretty(&expected)?)
    );
    Ok(())
}

#[test]
fn list_json_has_a_versioned_success_envelope() -> Result<()> {
    for config in [FIXTURE, "schema_version = 1\ndevices = []\n"] {
        let fixture = Fixture::new(config)?;
        let output = run(&fixture.config(), &["list", "--json"], &[])?;
        let data = if config == FIXTURE {
            expected_data()
        } else {
            json!({"devices":[]})
        };
        assert_eq!(
            successful_json(&output)?,
            json!({"schemaVersion":"ipkvm-cli/v1", "operation":"device.list",
                   "outcome":"success", "data":data})
        );
    }
    Ok(())
}

#[test]
fn mcp_list_data_matches_cli_and_has_a_versioned_output_schema() -> Result<()> {
    let fixture = Fixture::new(FIXTURE)?;
    let output = run(
        &fixture.config(),
        &["mcp"],
        &[
            json!({"jsonrpc":"2.0", "id":1, "method":"initialize", "params":{
                "protocolVersion":"2024-11-05", "capabilities":{},
                "clientInfo":{"name":"fixture", "version":"1"}}}),
            json!({"jsonrpc":"2.0", "method":"notifications/initialized"}),
            json!({"jsonrpc":"2.0", "id":2, "method":"tools/list"}),
            json!({"jsonrpc":"2.0", "id":"fixture-é", "method":"tools/call",
                "params":{"name":"kvm_list_devices", "arguments":{}}}),
        ],
    )?;
    ensure!(output.status.success(), "MCP fixture failed");
    ensure!(output.stderr.is_empty(), "unexpected MCP diagnostics");
    let stdout = String::from_utf8(output.stdout)?;
    let responses: Vec<Value> = stdout
        .lines()
        .map(serde_json::from_str)
        .collect::<serde_json::Result<_>>()?;
    assert_eq!(responses.len(), 3);
    assert_eq!(responses[0]["result"]["protocolVersion"], "2024-11-05");
    let tools = responses[1]["result"]["tools"]
        .as_array()
        .context("missing tools")?;
    assert_eq!(tools.len(), 14);
    let tool = tools
        .iter()
        .find(|tool| tool["name"] == "kvm_list_devices")
        .context("missing list tool")?;
    let schema: Value =
        serde_json::from_str(include_str!("../schemas/device-list-result-v1.json"))?;
    assert_eq!(tool["outputSchema"], schema);
    assert_eq!(tool["annotations"]["readOnlyHint"], true);
    assert_eq!(tool["annotations"]["openWorldHint"], false);
    let result = &responses[2]["result"];
    assert_eq!(responses[2]["id"], "fixture-é");
    assert_eq!(result["isError"], false);
    assert_eq!(result["structuredContent"], expected_data());
    let text = result["content"][0]["text"]
        .as_str()
        .context("missing list text")?;
    assert_eq!(serde_json::from_str::<Value>(text)?, expected_data());
    assert_eq!(text, serde_json::to_string_pretty(&expected_data())?);
    let cli = run(&fixture.config(), &["list", "--json"], &[])?;
    assert_eq!(successful_json(&cli)?["data"], result["structuredContent"]);
    Ok(())
}

#[test]
fn list_json_configuration_errors_are_stable_and_redacted() -> Result<()> {
    for config in [
        "",
        "fixture = [not-valid-fixture-value",
        "schema_version = 2",
    ] {
        let fixture = Fixture::new(config)?;
        let path = if config.is_empty() {
            fixture.0.join("missing.toml")
        } else {
            fixture.config()
        };
        let output = run(&path, &["list", "--json"], &[])?;
        assert_eq!(output.status.code(), Some(1));
        assert_eq!(
            serde_json::from_slice::<Value>(&output.stdout)?,
            json!({"schemaVersion":"ipkvm-cli/v1", "operation":"device.list",
                "outcome":"error", "error":{"code":"configuration_error",
                "message":"Could not load or validate the device configuration"}})
        );
        assert_eq!(
            String::from_utf8(output.stderr)?,
            "Error: configuration_error\n"
        );
    }
    Ok(())
}

#[test]
fn list_json_parser_errors_keep_clap_exit_behavior() -> Result<()> {
    let fixture = Fixture::new(FIXTURE)?;
    let output = run(
        &fixture.config(),
        &["list", "--json", "--fixture-unknown"],
        &[],
    )?;
    assert_eq!(output.status.code(), Some(2));
    assert_eq!(output.stdout, [] as [u8; 0]);
    assert_ne!(output.stderr, [] as [u8; 0]);
    Ok(())
}

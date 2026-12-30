use anyhow::{Context, Result, ensure};
use ipkvm_rs::config::FleetConfig;
use ipkvm_rs::mcp::serve_io;
use serde_json::{Value, json};
use std::io::{BufRead, BufReader, Read, Write};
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

fn metadata_responses(requests: &[Value], framed: bool) -> Result<Vec<Value>> {
    let mut input = Vec::new();
    for request in requests {
        let payload = serde_json::to_string(request)?;
        if framed {
            write!(input, "Content-Length: {}\r\n\r\n{payload}", payload.len())?;
        } else {
            writeln!(input, "{payload}")?;
        }
    }
    let mut output = Vec::new();
    serve_io(
        &FleetConfig::default(),
        &mut BufReader::new(input.as_slice()),
        &mut output,
    )?;
    if !framed {
        return std::str::from_utf8(&output)?
            .lines()
            .map(|line| Ok(serde_json::from_str(line)?))
            .collect();
    }

    let mut reader = BufReader::new(output.as_slice());
    let mut responses = Vec::new();
    loop {
        let mut header = String::new();
        if reader.read_line(&mut header)? == 0 {
            break;
        }
        let length: usize = header
            .trim()
            .strip_prefix("Content-Length: ")
            .context("missing response frame length")?
            .parse()?;
        let mut separator = String::new();
        reader.read_line(&mut separator)?;
        ensure!(separator == "\r\n", "invalid response frame separator");
        let mut body = vec![0; length];
        reader.read_exact(&mut body)?;
        responses.push(serde_json::from_slice(&body)?);
    }
    Ok(responses)
}

fn check_tool_call_parameter_contract(framed: bool) -> Result<()> {
    let cases = [
        ("missing-params", None),
        ("null-params", Some(json!(null))),
        ("array-params", Some(json!([]))),
        ("string-params", Some(json!("fixture"))),
        ("number-params", Some(json!(1))),
        ("boolean-params", Some(json!(false))),
        ("missing-name", Some(json!({}))),
        ("null-name", Some(json!({"name": null}))),
        ("array-name", Some(json!({"name": []}))),
        ("object-name", Some(json!({"name": {}}))),
        ("number-name", Some(json!({"name": 1}))),
        ("boolean-name", Some(json!({"name": false}))),
    ];
    let mut cases: Vec<_> = cases.into_iter().collect();
    for (name, arguments) in [
        ("null-arguments", json!(null)),
        ("array-arguments", json!([])),
        ("string-arguments", json!("fixture")),
        ("number-arguments", json!(1)),
        ("boolean-arguments", json!(false)),
    ] {
        cases.push((
            name,
            Some(json!({"name": "kvm_list_devices", "arguments": arguments})),
        ));
    }
    for (case, params) in &cases {
        let id = format!("fixture-é-{case}");
        let mut request = json!({"jsonrpc": "2.0", "id": id, "method": "tools/call"});
        if let Some(params) = params {
            request["params"] = params.clone();
        }
        let responses = metadata_responses(
            &[
                request,
                json!({"jsonrpc": "2.0", "id": "after", "method": "ping"}),
            ],
            framed,
        )?;
        assert_eq!(responses.len(), 2, "{case}, framed={framed}");
        assert_eq!(
            responses[0],
            json!({"jsonrpc": "2.0", "id": id, "error": {
                "code": -32602, "message": "invalid tools/call parameters"
            }}),
            "{case}, framed={framed}"
        );
        assert_eq!(
            responses[1],
            json!({"jsonrpc": "2.0", "id": "after", "result": {}}),
            "{case}, framed={framed}"
        );
    }
    for params in [
        json!({"name": "fixture-unknown-tool"}),
        json!({"name": "fixture-unknown-tool", "arguments": {}}),
        json!({"name": "KVM_LIST_DEVICES", "arguments": {"device": "fixture-missing"}}),
        json!({"name": ""}),
    ] {
        let responses = metadata_responses(
            &[
                json!({"jsonrpc": "2.0", "id": "fixture-é-unknown", "method": "tools/call", "params": params}),
                json!({"jsonrpc": "2.0", "id": "after-unknown", "method": "ping"}),
                json!({"jsonrpc": "2.0", "id": "list-after-unknown", "method": "tools/call", "params": {"name": "kvm_list_devices"}}),
            ],
            framed,
        )?;
        assert_eq!(responses.len(), 3, "{params}, framed={framed}");
        assert_eq!(
            responses[0],
            json!({"jsonrpc": "2.0", "id": "fixture-é-unknown", "error": {
                "code": -32602, "message": "unknown tool"
            }}),
            "{params}, framed={framed}"
        );
        assert_eq!(
            responses[1],
            json!({"jsonrpc": "2.0", "id": "after-unknown", "result": {}}),
            "{params}, framed={framed}"
        );
        assert_eq!(responses[2]["id"], "list-after-unknown");
        assert_eq!(
            responses[2]["result"]["structuredContent"],
            json!({"devices": []})
        );
        assert_eq!(responses[2]["result"]["isError"], false);
        assert!(responses[2].get("error").is_none());
    }
    for params in [
        json!({"name": "kvm_list_devices"}),
        json!({"name": "kvm_list_devices", "arguments": {}}),
        json!({"name": "kvm_list_devices", "arguments": {"fixture": "ignored"}}),
    ] {
        let responses = metadata_responses(
            &[json!({"jsonrpc": "2.0", "id": 0, "method": "tools/call", "params": params})],
            framed,
        )?;
        assert_eq!(
            responses,
            vec![json!({"jsonrpc": "2.0", "id": 0, "result": {
                "content": [{"type": "text", "text": "{\n  \"devices\": []\n}"}],
                "structuredContent": {"devices": []}, "isError": false
            }})],
            "framed={framed}"
        );
    }
    Ok(())
}

#[test]
fn newline_tool_call_parameter_contract() -> Result<()> {
    check_tool_call_parameter_contract(false)
}

#[test]
fn content_length_tool_call_parameter_contract() -> Result<()> {
    check_tool_call_parameter_contract(true)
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

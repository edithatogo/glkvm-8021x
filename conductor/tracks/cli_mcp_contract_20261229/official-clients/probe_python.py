"""Official Python SDK probe limited to legacy metadata and an empty device list."""

import asyncio
import hashlib
import importlib.metadata
import inspect
import json
import logging
import os
import platform
import re
import subprocess
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

NAMES = {
    "kvm_list_devices",
    "kvm_status",
    "kvm_screenshot",
    "kvm_ocr",
    "kvm_find_text",
    "kvm_wait_for_text",
    "kvm_wait_for_change",
    "kvm_paste",
    "kvm_keystroke",
    "kvm_key_hold",
    "kvm_key_release",
    "kvm_mouse",
    "kvm_wol",
    "kvm_msd",
}
EMPTY = {"devices": []}


class ProbeError(Exception):
    """Only fixed categories may cross the diagnostic boundary."""


def require(condition, category="contract"):
    if not condition:
        raise ProbeError(category)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


async def observe(binary, config, schema):
    from jsonschema import Draft202012Validator
    from mcp import ClientSession, StdioServerParameters, types
    from mcp.client.stdio import stdio_client

    parameters = StdioServerParameters(
        command=str(binary), args=["--config", str(config), "mcp"], cwd=config.parent, env={}
    )
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as stderr:
        async with (
            asyncio.timeout(15),
            stdio_client(parameters, errlog=stderr) as (read, write),
            ClientSession(read, write, read_timeout_seconds=timedelta(seconds=3)) as session,
        ):
            initialized = await session.initialize()
            require(initialized.protocolVersion == "2024-11-05")
            require(initialized.serverInfo.name == "ipkvm-rs")
            ping = await session.send_ping()
            require(ping.model_dump(exclude_none=True) == {})
            first = await session.list_tools()
            require(first.nextCursor is None)
            second = await session.list_tools()
            require(second.nextCursor is None)
            require(first.model_dump() == second.model_dump())
            require(len(first.tools) == 14 and {tool.name for tool in first.tools} == NAMES)
            for tool in first.tools:
                Draft202012Validator.check_schema(tool.inputSchema)
                if tool.outputSchema is not None:
                    Draft202012Validator.check_schema(tool.outputSchema)
            definition = next(tool for tool in first.tools if tool.name == "kvm_list_devices")
            require(definition.outputSchema == schema)
            result = await session.call_tool("kvm_list_devices", arguments={})
            require(result.isError is False)
            Draft202012Validator(schema).validate(result.structuredContent)
            require(result.structuredContent == EMPTY)
            require(len(result.content) == 1 and result.content[0].type == "text")
            require(json.loads(result.content[0].text) == EMPTY)
        stderr.seek(0)
        require(not stderr.read(1), "stderr")
    sources = {}
    for module in (ClientSession, stdio_client, types):
        path = Path(inspect.getfile(inspect.unwrap(module)))
        sources[str(path).split("site-packages/", 1)[-1]] = digest(path)
    return {
        "preferred_protocol": types.LATEST_PROTOCOL_VERSION,
        "negotiated_protocol": initialized.protocolVersion,
        "sdk_selected_source_files_sha256": sources,
    }


def main():
    require(not sys.flags.optimize, "optimization")
    require(len(sys.argv) == 4, "arguments")
    binary = Path(sys.argv[1]).resolve(strict=True)
    expected = sys.argv[2]
    require(re.fullmatch(r"[0-9a-f]{64}", expected) is not None, "integrity")
    require(binary.is_file() and digest(binary) == expected, "integrity")
    schema_path = Path(sys.argv[3]).resolve(strict=True)
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    require(importlib.metadata.version("mcp") == "1.30.0", "dependency")
    # SDK env={} merges its default allowlist. Clearing this process removes that inheritance.
    os.environ.clear()
    os.environ["LC_ALL"] = "C"
    logging.disable(logging.CRITICAL)
    with tempfile.TemporaryDirectory(prefix="q07-metadata-") as directory:
        config = Path(directory) / "empty.toml"
        config.write_text("schema_version = 1\ndevices = []\n", encoding="utf-8")
        cli = subprocess.run(  # noqa: S603 -- digest-checked explicit binary; fixed metadata argv
            [str(binary), "--config", str(config), "list", "--json"],
            cwd=directory,
            env={},
            capture_output=True,
            timeout=5,
            check=False,
        )
        require(cli.returncode == 0 and not cli.stderr)
        require(
            json.loads(cli.stdout)
            == {
                "schemaVersion": "ipkvm-cli/v1",
                "operation": "device.list",
                "outcome": "success",
                "data": EMPTY,
            }
        )
        observation = asyncio.run(observe(binary, config, schema))
    require(digest(binary) == expected, "integrity")
    receipt = {
        "schema_version": 1,
        "sdk": "mcp",
        "sdk_version": "1.30.0",
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
        "binary_sha256": expected,
        "schema_sha256": digest(schema_path),
        "probe_sha256": digest(Path(__file__)),
        **observation,
        "tool_count": 14,
        "stable_tool_list": True,
        "catalogue_requests": 2,
        "schema_scope": "Draft 2020-12 advertised schema checks and empty result validation",
        "cli_mcp_data_equal": True,
        "stderr_empty": True,
        "device_operations": False,
        "modern_mcp_qualified": False,
        "operational_interoperability_qualified": False,
        "request_timeout_seconds": 3,
        "sequence_deadline_seconds": 15,
        "execution_class": "caller_must_bind_source_environment_and_hosted_or_local_receipt",
    }
    sys.stdout.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001 -- redact SDK/child details at the final output boundary
        category = str(error) if isinstance(error, ProbeError) else "contract"
        sys.stderr.write(f"metadata probe failed: {category}\n")
        raise SystemExit(1) from None

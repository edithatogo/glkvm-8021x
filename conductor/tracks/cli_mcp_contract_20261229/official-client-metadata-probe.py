"""Bounded official-client probe of an identified binary and empty configuration."""

import asyncio
import hashlib
import importlib.metadata
import inspect
import json
import platform
import subprocess
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

from jsonschema import Draft202012Validator
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client

BINARY = Path(sys.argv[1]).resolve()
EXPECTED = sys.argv[2]
SCHEMA_PATH = Path(sys.argv[3])


async def observe(config):
    params = StdioServerParameters(
        command=str(BINARY), args=["--config", str(config), "mcp"],
        cwd=config.parent, env={},
    )
    async with asyncio.timeout(15):
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=3)) as session:
                initialized = await session.initialize()
                ping = await session.send_ping()
                first = await session.list_tools()
                second = await session.list_tools()
                result = await session.call_tool("kvm_list_devices", arguments={})
                assert initialized.protocolVersion == "2024-11-05"
                assert first.model_dump() == second.model_dump()
                assert len({tool.name for tool in first.tools}) == len(first.tools) == 14
                for tool in first.tools:
                    Draft202012Validator.check_schema(tool.inputSchema)
                    if tool.outputSchema is not None:
                        Draft202012Validator.check_schema(tool.outputSchema)
                declared = next(tool for tool in first.tools if tool.name == "kvm_list_devices")
                assert declared.outputSchema == json.loads(SCHEMA_PATH.read_text())
                Draft202012Validator.check_schema(declared.outputSchema)
                Draft202012Validator(declared.outputSchema).validate(result.structuredContent)
                assert result.isError is False
                assert result.structuredContent == {"devices": []}
                assert json.loads(result.content[0].text) == result.structuredContent
                return {
                    "preferred_protocol": types.LATEST_PROTOCOL_VERSION,
                    "negotiated_protocol": initialized.protocolVersion,
                    "server_info": initialized.serverInfo.model_dump(exclude_none=True),
                    "ping": ping.model_dump(exclude_none=True),
                    "tool_count": len(first.tools), "stable_tool_list": True,
                    "all_advertised_schemas_valid": True,
                    "tool_names": [tool.name for tool in first.tools],
                    "output_schema_matches": True, "output_schema_valid": True,
                    "result": result.model_dump(exclude_none=True),
                }


def main():
    if not __debug__:
        raise SystemExit("Run without Python optimization: assertions are acceptance checks.")
    assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == EXPECTED
    assert importlib.metadata.version("mcp") == "1.29.0"
    with tempfile.TemporaryDirectory(prefix="q07-metadata-") as directory:
        config = Path(directory) / "empty.toml"
        config.write_text("schema_version = 1\ndevices = []\n")
        cli = subprocess.run(
            [str(BINARY), "--config", str(config), "list", "--json"],
            cwd=directory, env={}, capture_output=True, timeout=5, check=True,
        )
        assert not cli.stderr
        assert json.loads(cli.stdout) == {
            "schemaVersion": "ipkvm-cli/v1", "operation": "device.list",
            "outcome": "success", "data": {"devices": []},
        }
        observed = asyncio.run(observe(config))
    module_files = {}
    for obj in (ClientSession, stdio_client, types):
        source = Path(inspect.getfile(inspect.unwrap(obj)))
        module_files[str(source).split("site-packages/", 1)[-1]] = hashlib.sha256(source.read_bytes()).hexdigest()
    receipt = {
        "schema_version": 1, "observed_on": "2026-12-29", "execution_class": "local_linux_x64",
        "binary_sha256": EXPECTED, "fixture": "explicit_empty_configuration",
        "sdk": {"distribution": "mcp", "version": "1.29.0", "license": "MIT", "source_files_sha256": module_files},
        "python": platform.python_version(), "system": platform.system(), "machine": platform.machine(),
        "dependencies": {name: importlib.metadata.version(name) for name in ("pydantic", "anyio", "jsonschema")},
        "observations": observed, "cli_mcp_data_equal": True,
        "scope": "Legacy negotiation, ping, deterministic discovery and empty device-list metadata only",
        "device_operations": False, "modern_mcp_qualified": False,
        "operational_interoperability_qualified": False, "hosted_execution": False,
        "dependency_resolution_reproduced": False,
    }
    print(json.dumps(receipt, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

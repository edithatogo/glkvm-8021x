"""Inert stdio/CLI responder used only by the maintained-client regression tests."""

import atexit
import json
import os
import signal
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent
CASE = json.loads((ROOT / "case.json").read_text())
SCHEMA = json.loads((ROOT / "schema.json").read_text())
NAMES = [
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
]


def record(event, **fields):
    with (ROOT / "events.jsonl").open("a") as stream:
        stream.write(json.dumps({"event": event, **fields}, sort_keys=True) + "\n")


def expired(_signal, _frame):
    record("fixture_lifetime_expired")
    os._exit(70)


def main():
    # This safeguard belongs to this inert fixture; expiry never counts as cleanup success.
    signal.signal(signal.SIGALRM, expired)
    signal.alarm(25)
    args = sys.argv[1:]
    if len(args) < 3 or args[0] != "--config":
        raise SystemExit(2)
    config_empty = Path(args[1]).read_text() == "schema_version = 1\ndevices = []\n"
    inherited = sorted(set(os.environ) - {"LC_ALL", "LC_CTYPE"})
    record(
        "start",
        mode=args[2],
        pid=os.getpid(),
        empty_config=config_empty,
        unexpected_environment_names=inherited,
    )
    atexit.register(record, "exit", mode=args[2])
    if args[2:] == ["list", "--json"]:
        data = {"devices": []} if CASE["scenario"] != "bad_cli" else {"devices": [{}]}
        sys.stdout.write(
            json.dumps(
                {
                    "schemaVersion": "ipkvm-cli/v1",
                    "operation": "device.list",
                    "outcome": "success",
                    "data": data,
                }
            )
            + "\n"
        )
        return
    if args[2:] != ["mcp"]:
        raise SystemExit(2)
    listed = 0
    for line in sys.stdin:
        request = json.loads(line)
        method = request["method"]
        record("request", method=method, params=request.get("params", {}))
        if "id" not in request:
            continue
        if method == "initialize":
            result = {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "ipkvm-rs", "version": "1.1.0"},
            }
        elif method == "ping":
            if CASE["scenario"] == "timeout":
                time.sleep(10)
            result = {}
        elif method == "tools/list":
            listed += 1
            tools = [
                {
                    "name": name,
                    "description": "inert metadata fixture",
                    "inputSchema": {"type": "object", "properties": {}},
                }
                for name in NAMES
            ]
            tools[0]["outputSchema"] = SCHEMA
            if CASE["scenario"] == "changed_catalogue" and listed == 2:
                tools[-1]["description"] = "changed metadata"
            if CASE["scenario"] == "invalid_schema":
                tools[-1]["inputSchema"] = {"type": "invalid-schema-type"}
            result = {"tools": tools}
            if CASE["scenario"] == "pagination":
                result = {"tools": tools[:7], "nextCursor": "inert-next-page"}
        elif method == "tools/call":
            if request.get("params") != {"name": "kvm_list_devices", "arguments": {}}:
                record("prohibited_fixture_call")
                raise SystemExit(3)
            data = {"devices": []}
            if CASE["scenario"] == "bad_result":
                data = {"devices": [{"private_fixture_detail": "PRIVATE-FIXTURE-DETAIL"}]}
            result = {
                "content": [{"type": "text", "text": json.dumps(data)}],
                "structuredContent": data,
                "isError": False,
            }
        else:
            record("unexpected_fixture_method", method=method)
            raise SystemExit(4)
        sys.stdout.write(
            json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": result}) + "\n"
        )
        sys.stdout.flush()


if __name__ == "__main__":
    main()

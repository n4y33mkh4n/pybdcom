"""Capture real CLI output from a BDCOM switch and save as TextFSM fixtures.

Read-only — runs only `show` commands. Useful for validating / extending the
bundled templates against your actual hardware.

Usage:
    python scripts/capture_fixtures.py --host 172.31.31.2 --user readonly

Output:
    Writes raw command output to tests/fixtures/<command-with-underscores>.txt
"""

from __future__ import annotations

import argparse
import getpass
import os
from pathlib import Path

from netmiko import ConnectHandler

import pybdcom  # noqa: F401  — registers `bdcom_os` device_type


COMMANDS = [
    "show version",
    "show interface brief",
    "show vlan",
    "show mac address-table",
    "show lldp neighbor",
    "show ip arp",
    "show running-config",
]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--host", required=True)
    p.add_argument("--user", required=True)
    p.add_argument("--port", type=int, default=22)
    p.add_argument("--out", default="tests/fixtures", help="output directory")
    args = p.parse_args()

    password = os.environ.get("BDCOM_PASSWORD") or getpass.getpass("Password: ")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    conn = ConnectHandler(
        device_type="bdcom_os",
        host=args.host,
        username=args.user,
        password=password,
        port=args.port,
    )

    try:
        for cmd in COMMANDS:
            print(f"==> {cmd}")
            try:
                output = conn.send_command(cmd, read_timeout=30)
            except Exception as e:
                print(f"   skipped: {e}")
                continue
            fname = cmd.replace(" ", "_").replace("-", "_") + ".txt"
            (out_dir / fname).write_text(output + "\n")
            print(f"   saved {fname} ({len(output)} bytes)")
    finally:
        conn.disconnect()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

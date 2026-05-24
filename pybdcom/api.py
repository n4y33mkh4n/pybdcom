"""High-level NAPALM-shaped API for BDCOM switches.

Wraps the Netmiko driver and provides structured getters:
    get_facts(), get_interfaces(), get_vlans()

More to come: get_mac_address_table(), get_lldp_neighbors(), get_arp_table().
"""

from __future__ import annotations

from typing import Any

from netmiko import ConnectHandler

from pybdcom.parsers import parse


class BDCOM:
    """Friendly wrapper around the Netmiko `bdcom_os` driver."""

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = 22,
        secret: str = "",
        timeout: int = 30,
    ) -> None:
        self._params = {
            "device_type": "bdcom_os",
            "host": host,
            "username": username,
            "password": password,
            "port": port,
            "secret": secret,
            "timeout": timeout,
        }
        self._conn = None

    def __enter__(self) -> "BDCOM":
        self.open()
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def open(self) -> None:
        if self._conn is None:
            self._conn = ConnectHandler(**self._params)

    def close(self) -> None:
        if self._conn is not None:
            self._conn.disconnect()
            self._conn = None

    def send(self, command: str) -> str:
        if self._conn is None:
            self.open()
        assert self._conn is not None
        return self._conn.send_command(command)

    # -- structured getters -------------------------------------------------

    def get_facts(self) -> dict[str, Any]:
        out = self.send("show version")
        rows = parse("bdcom_show_version", out)
        row = rows[0] if rows else {}
        return {
            "vendor": "BDCOM",
            "model": row.get("MODEL", ""),
            "os_version": (
                f"{row.get('VERSION', '')} Build {row.get('BUILD', '')}".strip()
                if row.get("VERSION")
                else ""
            ),
            "serial_number": row.get("SERIAL", ""),
            "hostname": "",   # BDCOM hostname comes from `show running-config` / `hostname` line
            "mac_address": row.get("MAC", ""),
            "uptime": row.get("UPTIME", ""),
            "hardware_version": row.get("HW_VERSION", ""),
            "raw": out,
        }

    def get_interfaces(self) -> list[dict[str, Any]]:
        out = self.send("show interface brief")
        rows = parse("bdcom_show_interface_brief", out)
        return [
            {
                "name": r.get("INTERFACE", ""),
                "status": r.get("STATUS", ""),
                "protocol": r.get("PROTOCOL", ""),
                "description": r.get("DESCRIPTION", ""),
                "ip_address": r.get("IP_ADDRESS", ""),
            }
            for r in rows
        ]

    def get_vlans(self) -> list[dict[str, Any]]:
        out = self.send("show vlan")
        rows = parse("bdcom_show_vlan", out)
        return [
            {
                "vlan_id": int(r["VLAN_ID"]) if r.get("VLAN_ID", "").isdigit() else r.get("VLAN_ID", ""),
                "name": r.get("NAME", ""),
                "status": r.get("STATUS", ""),
                "ports": [p.strip() for p in (r.get("PORTS", "") or "").split(",") if p.strip()],
            }
            for r in rows
        ]

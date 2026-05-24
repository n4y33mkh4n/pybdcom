# pybdcom

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

Python driver for **BDCOM** L2/L3 Ethernet switches — S29xx, S2912E, S5612 family — based on [Netmiko](https://github.com/ktbyers/netmiko) with [TextFSM](https://github.com/google/textfsm) templates for structured output.

BDCOM switches are common in South-Asian and SEA ISP networks. The CLI is Cisco-IOS-flavored but doesn't quite match any upstream Netmiko driver, and there are no community TextFSM templates. This library fills that gap.

## Install

```bash
pip install pybdcom
# or, for development:
git clone https://github.com/<you>/pybdcom.git
cd pybdcom && pip install -e .[dev]
```

## Quick start

```python
from pybdcom import BDCOM

with BDCOM(host="172.31.31.2", username="admin", password="...") as sw:
    print(sw.get_facts())
    # {'vendor': 'BDCOM', 'model': 'S2928C', 'os_version': '2.9.0B',
    #  'serial_number': 'BD...', 'hostname': 'housing_pop_sw',
    #  'uptime': '4w 1d 14h', 'mac_address': '...'}

    for iface in sw.get_interfaces():
        print(iface["name"], iface["status"], iface["description"])
```

Or use Netmiko directly — `pybdcom` registers itself with Netmiko on import as `device_type="bdcom_os"`:

```python
import pybdcom    # registers the platform
from netmiko import ConnectHandler

conn = ConnectHandler(device_type="bdcom_os", host="...", username="...", password="...")
print(conn.send_command("show version", use_textfsm=True))
```

## Supported commands

| Command | Returns | Status |
|---|---|---|
| `show version` | vendor, model, os_version, serial, mac, uptime | ✅ |
| `show interface brief` / `show ip interface brief` | per-interface name, status, description | ✅ |
| `show vlan` | vlan_id, name, ports | ✅ |
| `show mac address-table` | mac, vlan, port, type | 🟡 stub |
| `show lldp neighbor` | local_port, remote_chassis, remote_port | 🟡 stub |
| `show ip arp` | ip, mac, interface, age | 🟡 stub |

The 🟡 stubs are placeholders — templates need real output to validate.

## Capturing fixtures from a real device

Templates are best-effort guesses against documented BDCOM output. Validate them against YOUR actual gear before relying on parsed values:

```bash
python scripts/capture_fixtures.py --host 172.31.31.2 --user readonly
```

This runs the read-only `show` commands and saves output to `tests/fixtures/` so you can extend or fix the TextFSM templates.

## Running tests

```bash
pip install -e .[dev]
pytest
```

Tests parse each `tests/fixtures/<cmd>.txt` with the matching template and assert the structured output matches expectations.

## Contributing

PRs welcome — especially TextFSM template improvements that handle more BDCOM software versions (2.2.x / 2.9.x and beyond). Please include a fixture file under `tests/fixtures/` showing the raw output your template parses.

## License

MIT

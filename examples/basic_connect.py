"""Minimal example: connect to a BDCOM switch and print its facts."""

from __future__ import annotations

import os
import sys

from pybdcom import BDCOM


def main() -> int:
    host = os.environ.get("BDCOM_HOST")
    user = os.environ.get("BDCOM_USER")
    password = os.environ.get("BDCOM_PASSWORD")
    if not (host and user and password):
        print("Set BDCOM_HOST, BDCOM_USER, BDCOM_PASSWORD env vars", file=sys.stderr)
        return 1

    with BDCOM(host=host, username=user, password=password) as sw:
        facts = sw.get_facts()
        print("Facts:", facts)

        ifaces = sw.get_interfaces()
        print(f"\nInterfaces ({len(ifaces)}):")
        for i in ifaces[:10]:
            print(f"  {i['name']:25} {i['status']:6} {i['description']}")

        vlans = sw.get_vlans()
        print(f"\nVLANs ({len(vlans)}):")
        for v in vlans:
            print(f"  {v['vlan_id']:>5}  {v['name']:25}  {len(v['ports'])} ports")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

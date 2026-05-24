"""pybdcom — Python driver for BDCOM L2/L3 switches."""

from pybdcom.api import BDCOM
from pybdcom.driver import BDCOMSwitchSSH
from pybdcom.exceptions import BDCOMError, BDCOMParseError

# Register the device type with Netmiko on import.
try:
    from netmiko.ssh_dispatcher import CLASS_MAPPER, CLASS_MAPPER_BASE, platforms

    CLASS_MAPPER["bdcom_os"] = BDCOMSwitchSSH
    CLASS_MAPPER_BASE["bdcom_os"] = BDCOMSwitchSSH
    if "bdcom_os" not in platforms:
        platforms.append("bdcom_os")
except ImportError:
    pass  # netmiko isn't installed; that's fine for static-analysis-only uses

__version__ = "0.1.0"
__all__ = ["BDCOM", "BDCOMSwitchSSH", "BDCOMError", "BDCOMParseError"]

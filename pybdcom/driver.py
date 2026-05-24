"""Netmiko driver for BDCOM L2/L3 switches.

BDCOM CLI is Cisco-IOS-flavored: privileged mode via `enable`, config mode via
`configure terminal`, paging disabled with `terminal length 0`. We subclass
CiscoBaseConnection and override the few BDCOM-specific differences.
"""

from __future__ import annotations

from netmiko.cisco_base_connection import CiscoBaseConnection


class BDCOMSwitchSSH(CiscoBaseConnection):
    """Netmiko driver for BDCOM(tm) Software-based switches (S29xx, S2912E, S5612)."""

    prompt_pattern = r"[>#]"

    def session_preparation(self) -> None:
        """Prepare the session after login."""
        self._test_channel_read(pattern=r"[>#]")
        self.set_base_prompt()
        self.enable()
        self.disable_paging(command="terminal length 0")
        # BDCOM accepts up to 511 columns; some firmware variants ignore this.
        try:
            self.set_terminal_width(command="terminal width 511")
        except Exception:
            pass
        self.clear_buffer()

    def check_enable_mode(self, check_string: str = "#") -> bool:
        return super().check_enable_mode(check_string=check_string)

    def enable(
        self,
        cmd: str = "enable",
        pattern: str = r"(?:[Pp]assword|#)",
        enable_pattern: str | None = None,
        check_state: bool = True,
        re_flags: int = 0,
    ) -> str:
        return super().enable(
            cmd=cmd,
            pattern=pattern,
            enable_pattern=enable_pattern,
            check_state=check_state,
            re_flags=re_flags,
        )

    def config_mode(
        self,
        config_command: str = "configure terminal",
        pattern: str = r"\(config\)#",
        re_flags: int = 0,
    ) -> str:
        return super().config_mode(
            config_command=config_command, pattern=pattern, re_flags=re_flags
        )

    def exit_config_mode(self, exit_config: str = "end", pattern: str = r"#") -> str:
        return super().exit_config_mode(exit_config=exit_config, pattern=pattern)

    def save_config(
        self,
        cmd: str = "write memory",
        confirm: bool = False,
        confirm_response: str = "",
    ) -> str:
        return super().save_config(
            cmd=cmd, confirm=confirm, confirm_response=confirm_response
        )

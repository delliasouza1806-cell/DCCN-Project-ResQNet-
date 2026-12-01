"""Command safety classification and validation."""

from __future__ import annotations

from enum import Enum


class CommandClassification(str, Enum):
    READ_ONLY = "READ_ONLY"
    NON_DISRUPTIVE = "NON_DISRUPTIVE"
    DISRUPTIVE = "DISRUPTIVE"
    FORBIDDEN = "FORBIDDEN"


class SafetyValidator:
    """Classifies and validates CLI commands before they reach a device."""

    READ_ONLY_COMMANDS: list[str] = [
        "show running-config",
        "show ip route",
        "show ip ospf neighbor",
        "show ip interface brief",
        "show vlan brief",
        "show ip ospf",
        "show access-lists",
        "show ip ospf database",
        "show cdp neighbors",
        "show interfaces status",
        "ping",
    ]

    NON_DISRUPTIVE_COMMANDS: list[str] = [
        "traceroute",
    ]

    DISRUPTIVE_COMMANDS: list[str] = [
        "shutdown",
        "no shutdown",
        "router ospf",
        "no router ospf",
        "ip route",
    ]

    FORBIDDEN_PATTERNS: list[str] = [
        "reload",
        "erase",
        "delete",
        "format",
        "write erase",
        "copy running startup",
    ]

    # ── public API ───────────────────────────────────────────────────────

    def classify_command(self, cmd: str) -> CommandClassification:
        """Return the safety classification of *cmd*."""
        normalised = cmd.strip().lower()

        # Forbidden takes highest priority
        for pattern in self.FORBIDDEN_PATTERNS:
            if pattern in normalised:
                return CommandClassification.FORBIDDEN

        # Read-only
        for prefix in self.READ_ONLY_COMMANDS:
            if normalised.startswith(prefix):
                return CommandClassification.READ_ONLY

        # Non-disruptive
        for prefix in self.NON_DISRUPTIVE_COMMANDS:
            if normalised.startswith(prefix):
                return CommandClassification.NON_DISRUPTIVE

        # Disruptive
        for prefix in self.DISRUPTIVE_COMMANDS:
            if normalised.startswith(prefix):
                return CommandClassification.DISRUPTIVE

        # Default: treat unknown commands as disruptive to be safe
        return CommandClassification.DISRUPTIVE

    def validate_command(self, cmd: str) -> tuple[bool, str]:
        """Return *(allowed, reason)* for *cmd*."""
        classification = self.classify_command(cmd)

        if classification == CommandClassification.FORBIDDEN:
            return False, f"Command is FORBIDDEN: '{cmd}' matches a forbidden pattern."

        if classification == CommandClassification.READ_ONLY:
            return True, "Command is read-only and safe to execute."

        if classification == CommandClassification.NON_DISRUPTIVE:
            return True, "Command is non-disruptive and safe to execute."

        if classification == CommandClassification.DISRUPTIVE:
            return True, (
                "Command is classified as DISRUPTIVE. "
                "Execution is allowed but requires confirmation."
            )

        return False, "Unknown classification."

    def requires_confirmation(self, cmd: str) -> bool:
        """Return *True* if the command requires explicit user confirmation."""
        classification = self.classify_command(cmd)
        return classification == CommandClassification.DISRUPTIVE

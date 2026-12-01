"""Unit tests for the SafetyValidator command allowlist."""

from app.safety.validator import CommandClassification, SafetyValidator


def test_read_only_commands_allowed():
    validator = SafetyValidator()
    for cmd in ("show ip route", "show ip ospf neighbor", "ping 10.10.0.66"):
        allowed, _ = validator.validate_command(cmd)
        assert allowed is True
        assert validator.classify_command(cmd) == CommandClassification.READ_ONLY
        assert validator.requires_confirmation(cmd) is False


def test_disruptive_commands_require_confirmation():
    validator = SafetyValidator()
    allowed, _ = validator.validate_command("shutdown")
    assert allowed is True
    assert validator.classify_command("shutdown") == CommandClassification.DISRUPTIVE
    assert validator.requires_confirmation("shutdown") is True


def test_forbidden_commands_blocked():
    validator = SafetyValidator()
    for cmd in ("reload", "write erase", "delete flash:vlan.dat"):
        allowed, _ = validator.validate_command(cmd)
        assert allowed is False
        assert validator.classify_command(cmd) == CommandClassification.FORBIDDEN


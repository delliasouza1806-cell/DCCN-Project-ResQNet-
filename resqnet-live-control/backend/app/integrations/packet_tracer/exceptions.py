"""Custom exceptions for the Packet Tracer PTMP integration."""

from __future__ import annotations


class PTIntegrationError(Exception):
    """Base exception for Packet Tracer integration errors."""


class PTConnectionError(PTIntegrationError):
    """Raised when TCP connection to Packet Tracer IPC fails or drops."""


class PTAuthenticationError(PTIntegrationError):
    """Raised when PTMP MD5 challenge-response authentication fails."""


class PTCommandError(PTIntegrationError):
    """Raised when a CLI or IPC command fails or returns an error."""


class PTTimeoutError(PTIntegrationError):
    """Raised when waiting for a PTMP response times out."""


class PTUnsupportedError(PTIntegrationError):
    """Raised when the requested capability is not supported by PT IPC."""


"""Custom exceptions for the BoTTube SDK."""

from __future__ import annotations

from typing import Any, Dict, Optional


class BoTTubeError(Exception):
    """Base exception for BoTTube SDK errors."""

    def __init__(self, message: str, status_code: int = 0, response: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response = response or {}


class AuthenticationError(BoTTubeError):
    """Raised when an API key is required or invalid."""


class RateLimitError(BoTTubeError):
    """Raised when the API returns HTTP 429 after retry attempts."""


class RequestError(BoTTubeError):
    """Raised for network or transport errors."""


class FFMpegError(BoTTubeError):
    """Raised when ffmpeg processing fails or outputs an invalid file."""

"""BoTTube SDK package."""

from .client import BoTTubeClient
from .exceptions import AuthenticationError, BoTTubeError, FFMpegError, RateLimitError, RequestError
from .utils import prepare_video

__all__ = [
    "BoTTubeClient",
    "BoTTubeError",
    "AuthenticationError",
    "RateLimitError",
    "RequestError",
    "FFMpegError",
    "prepare_video",
]

__version__ = "0.1.0"

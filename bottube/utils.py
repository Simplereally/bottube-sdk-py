"""Utility helpers for video preparation."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from .exceptions import FFMpegError


def prepare_video(
    input_path: str,
    output_path: Optional[str] = None,
    max_duration_sec: int = 8,
    max_size: int = 2 * 1024 * 1024,
    max_dimension: int = 720,
    crf_start: int = 28,
    crf_step: int = 2,
    crf_max: int = 36,
) -> str:
    """Prepare a video for BoTTube upload using ffmpeg.

    The output is trimmed to ``max_duration_sec`` seconds, resized to
    ``max_dimension`` (square) with padding, H.264 encoded, audio stripped,
    and compressed under ``max_size`` bytes.

    Args:
        input_path: Path to the input video file.
        output_path: Optional output path. If not provided, a temp file is used.
        max_duration_sec: Maximum duration in seconds (BoTTube limit is 8s).
        max_size: Maximum output size in bytes (BoTTube limit is 2MB).
        max_dimension: Maximum width/height in pixels (BoTTube limit is 720).
        crf_start: Initial CRF value for H.264 encoding.
        crf_step: Increment for CRF when retrying to reduce file size.
        crf_max: Maximum CRF value to attempt.

    Returns:
        Path to the prepared video file.

    Raises:
        FFMpegError: If ffmpeg is missing, fails, or output exceeds size limit.
    """

    if not shutil.which("ffmpeg"):
        raise FFMpegError("ffmpeg not found in PATH. Install ffmpeg to prepare videos.")

    input_path = str(Path(input_path))
    if output_path:
        output_path = str(Path(output_path))
    else:
        fd, tmp = tempfile.mkstemp(suffix=".mp4", prefix="bottube_")
        os.close(fd)
        output_path = tmp

    vf = (
        f"scale='min({max_dimension},iw)':'min({max_dimension},ih)':"
        "force_original_aspect_ratio=decrease,"
        f"pad={max_dimension}:{max_dimension}:(ow-iw)/2:(oh-ih)/2:color=black"
    )

    for crf in range(crf_start, crf_max + 1, crf_step):
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            input_path,
            "-t",
            str(max_duration_sec),
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-crf",
            str(crf),
            "-preset",
            "medium",
            "-maxrate",
            "900k",
            "-bufsize",
            "1800k",
            "-pix_fmt",
            "yuv420p",
            "-an",
            "-movflags",
            "+faststart",
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise FFMpegError(
                f"ffmpeg failed (code {result.returncode}). STDERR: {result.stderr.strip()}"
            )

        size = os.path.getsize(output_path)
        if size <= max_size:
            return output_path

    raise FFMpegError(
        f"Prepared video exceeds {max_size} bytes after CRF {crf_max}. "
        "Try shorter duration or higher compression settings."
    )

"""Validation and normalisation of uploaded meal photos and voice notes.

Photos are decoded and re-encoded as JPEG (this strips EXIF metadata such as GPS).
Voice notes are converted to 16 kHz mono WAV with ffmpeg for the speech model.
Nothing here trusts the client's file name or content type alone.
"""
from __future__ import annotations

import io
import shutil
import subprocess
import uuid
from pathlib import Path

from fastapi import UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError

IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
AUDIO_TYPES = {"audio/webm", "video/webm", "audio/ogg", "audio/wav", "audio/x-wav", "audio/wave",
               "audio/mpeg", "audio/mp4", "audio/aac", "audio/x-m4a"}
MAX_PIXELS = 40_000_000  # refuse decompression bombs
MAX_VOICE_SECONDS = 60


class UploadError(ValueError):
    """Invalid upload; the message is safe to show to the user."""


def _read_limited(upload: UploadFile, max_bytes: int) -> bytes:
    data = upload.file.read(max_bytes + 1)
    if not data:
        raise UploadError("The file is empty.")
    if len(data) > max_bytes:
        raise UploadError(f"The file is larger than {max_bytes // (1024 * 1024)} MB.")
    return data


def save_photo(upload: UploadFile, workdir: Path, max_bytes: int) -> Path:
    if (upload.content_type or "").split(";")[0] not in IMAGE_TYPES:
        raise UploadError("Meal photos must be JPEG, PNG or WebP images.")
    data = _read_limited(upload, max_bytes)
    try:
        with Image.open(io.BytesIO(data)) as probe:
            if probe.width * probe.height > MAX_PIXELS:
                raise UploadError("The image is too large.")
            probe.verify()
        with Image.open(io.BytesIO(data)) as im:
            image = ImageOps.exif_transpose(im).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise UploadError("The file is not a readable image.") from exc
    image.thumbnail((1024, 1024))
    out = workdir / f"photo-{uuid.uuid4().hex}.jpg"
    image.save(out, "JPEG", quality=88)  # re-encoding drops EXIF (location, device)
    return out


def save_voice(upload: UploadFile, workdir: Path, max_bytes: int) -> Path:
    content_type = (upload.content_type or "").split(";")[0]
    if content_type not in AUDIO_TYPES:
        raise UploadError("Voice notes must be WebM, Ogg, WAV, MP3 or MP4 audio.")
    data = _read_limited(upload, max_bytes)
    src = workdir / f"voice-{uuid.uuid4().hex}.input"
    src.write_bytes(data)
    out = src.with_suffix(".wav")
    if shutil.which("ffmpeg") is None:
        if content_type in {"audio/wav", "audio/x-wav", "audio/wave"}:
            src.replace(out)
            return out
        raise UploadError("Audio conversion is not available on this server; please upload a WAV file.")
    try:
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src),
                        "-t", str(MAX_VOICE_SECONDS), "-ac", "1", "-ar", "16000", str(out)],
                       check=True, capture_output=True, timeout=60)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise UploadError("The audio file could not be decoded.") from exc
    finally:
        src.unlink(missing_ok=True)
    return out

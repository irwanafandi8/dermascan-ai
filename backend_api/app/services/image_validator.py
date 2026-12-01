"""Stateless in-memory image validation (G-03: zero disk writes, magic-byte check)."""

from __future__ import annotations

import io

from PIL import Image, UnidentifiedImageError

from app.core.config import MAX_IMAGE_BYTES
from app.core.errors import ApiError

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def validate_image_bytes(raw: bytes) -> Image.Image:
    """Validate uploaded image bytes in memory and return an RGB PIL Image.

    Raises:
        ApiError(413, IMAGE_TOO_LARGE): if byte size exceeds 5 MB.
        ApiError(400, INVALID_IMAGE_FORMAT): if empty, magic bytes don't match JPEG/PNG,
            or image payload is corrupted.
    """
    if len(raw) > MAX_IMAGE_BYTES:
        raise ApiError(
            status_code=413,
            error_code="IMAGE_TOO_LARGE",
            message="Ukuran foto melebihi 5 MB. Silakan ambil ulang atau pilih foto lain.",
        )

    if not raw or not (raw.startswith(JPEG_MAGIC) or raw.startswith(PNG_MAGIC)):
        raise ApiError(
            status_code=400,
            error_code="INVALID_IMAGE_FORMAT",
            message="Format gambar tidak didukung. Harap gunakan file JPG atau PNG.",
        )

    try:
        with Image.open(io.BytesIO(raw)) as verified:
            verified.verify()
        with Image.open(io.BytesIO(raw)) as opened:
            fmt = opened.format
            if fmt not in ("JPEG", "PNG"):
                raise ApiError(
                    status_code=400,
                    error_code="INVALID_IMAGE_FORMAT",
                    message="Format gambar tidak didukung. Harap gunakan file JPG atau PNG.",
                )
            rgb_image = opened.convert("RGB")
            rgb_image.load()
            return rgb_image
    except ApiError:
        raise
    except (UnidentifiedImageError, OSError, ValueError):
        raise ApiError(
            status_code=400,
            error_code="INVALID_IMAGE_FORMAT",
            message="Format gambar tidak didukung. Harap gunakan file JPG atau PNG.",
        ) from None

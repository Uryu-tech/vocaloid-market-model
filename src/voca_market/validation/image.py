from __future__ import annotations

from pathlib import Path

from PIL import Image, UnidentifiedImageError


def inspect_jpeg(path: Path) -> tuple[dict[str, object], list[tuple[str, str]]]:
    result: dict[str, object] = {"thumbnail_format": "", "thumbnail_width": "",
                                 "thumbnail_height": "", "thumbnail_decode_status": "FAILED"}
    issues: list[tuple[str, str]] = []
    if path.suffix.lower() not in {".jpg", ".jpeg"}:
        issues.append(("INVALID_JPEG_EXTENSION", "Thumbnail extension must be .jpg or .jpeg"))
    try:
        with Image.open(path) as image:
            result.update(thumbnail_format=image.format or "", thumbnail_width=image.width,
                          thumbnail_height=image.height)
            if image.format != "JPEG":
                issues.append(("INVALID_JPEG_FORMAT", f"Pillow detected {image.format!r}, not JPEG"))
            if image.width <= 0 or image.height <= 0:
                issues.append(("INVALID_IMAGE_DIMENSIONS", "Image width and height must be positive"))
            image.verify()
        with Image.open(path) as image:
            image.load()
        result["thumbnail_decode_status"] = "OK"
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        issues.append(("JPEG_DECODE_FAILED", f"JPEG verification/decode failed: {exc}"))
    return result, issues

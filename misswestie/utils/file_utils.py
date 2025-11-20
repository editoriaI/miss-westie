"""File handling helpers."""
import os
from pathlib import Path
from typing import Dict

import discord

from misswestie import config
from misswestie.utils.logging_utils import setup_logging

logger = setup_logging()


class FileValidationError(Exception):
    """Raised when an upload is not vibe-checked."""


def _validate_category(category: str) -> None:
    if category not in config.ALLOWED_FILE_TYPES:
        raise FileValidationError("That folder isn't on the guest list, babe.")


def _validate_size(attachment: discord.Attachment) -> None:
    max_bytes = config.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if attachment.size > max_bytes:
        raise FileValidationError("Whoa, that file is thicc. Keep it under 75 MB, darling.")


def _validate_extension(filename: str, category: str) -> None:
    allowed = config.ALLOWED_FILE_TYPES.get(category, set())
    ext = Path(filename).suffix.lower()
    if allowed and ext not in allowed:
        raise FileValidationError(f"Nahhh, {ext} isn't welcome in {category}. Keep it cute.")


async def save_upload(attachment: discord.Attachment, category: str) -> Dict[str, str]:
    """Save an uploaded file to disk with validation and return metadata."""
    _validate_category(category)
    _validate_size(attachment)
    _validate_extension(attachment.filename, category)

    dest_dir = config.DATA_DIR / "uploads" / category
    dest_dir.mkdir(parents=True, exist_ok=True)

    file = await attachment.to_file()
    local_path = dest_dir / attachment.filename
    await attachment.save(local_path)

    logger.info("Saved upload %s to %s", attachment.filename, local_path)
    return {
        "path": str(local_path),
        "filename": attachment.filename,
        "size": attachment.size,
        "url": str(local_path),
    }

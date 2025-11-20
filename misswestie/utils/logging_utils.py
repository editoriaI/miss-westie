"""Logging utilities with diva flair."""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from misswestie.config import LOG_FILE


class DivaFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:  # noqa: D401
        record.emote = "💅"
        record.tagline = "Miss Westie whisper" if record.levelno < logging.ERROR else "Miss Westie shriek"
        return super().format(record)


def setup_logging(log_path: Optional[Path] = None) -> logging.Logger:
    """Configure rotating logs with some Westie attitude."""
    log_file = Path(log_path) if log_path else Path(LOG_FILE)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("miss_westie")
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(log_file, maxBytes=5 * 1024 * 1024, backupCount=3)
    formatter = DivaFormatter("%(emote)s [%(asctime)s] %(levelname)s :: %(tagline)s :: %(message)s", "%Y-%m-%d %H:%M:%S")
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    stream = logging.StreamHandler()
    stream.setFormatter(formatter)
    logger.addHandler(stream)

    logger.info("Logging glam is on. Ready to spill the tea.")
    return logger

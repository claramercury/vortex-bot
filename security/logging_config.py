"""
Structured logging with file rotation for Vortex Bot.
Logs go to: C:/lattix/vortex_bot/logs/
"""

import os
import logging
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
LOG_FILE = os.path.join(LOG_DIR, "vortex.log")
SECURITY_LOG_FILE = os.path.join(LOG_DIR, "security.log")

MAX_BYTES = 5 * 1024 * 1024  # 5 MB per file
BACKUP_COUNT = 5  # Keep 5 rotated files

LOG_FORMAT = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging():
    os.makedirs(LOG_DIR, exist_ok=True)

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # Root vortex logger -> vortex.log
    vortex_logger = logging.getLogger("vortex")
    vortex_logger.setLevel(logging.INFO)

    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    vortex_logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    vortex_logger.addHandler(console_handler)

    # Security logger -> security.log (separate for forensics)
    sec_logger = logging.getLogger("vortex.security")
    sec_handler = RotatingFileHandler(
        SECURITY_LOG_FILE, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding="utf-8"
    )
    sec_handler.setFormatter(formatter)
    sec_logger.addHandler(sec_handler)


"""
VOID//STRIKE
Central Logging System
"""

import logging
from pathlib import Path


def get_logger(name="VOIDSTRIKE"):

    # Locate the project root directory
    project_root = Path(__file__).resolve().parent.parent

    # Create logs directory automatically
    log_directory = project_root / "logs"
    log_directory.mkdir(exist_ok=True)

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers
    if not logger.handlers:

        # Log format
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)

        # File handler
        file_handler = logging.FileHandler(
            log_directory / "voidstrike.log",
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger

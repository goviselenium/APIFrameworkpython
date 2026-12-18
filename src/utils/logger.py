"""Centralised logging setup for the framework.

One console handler + one rotating file handler under `logs/`. Test-framework
loggers use the `framework.` namespace; third-party noise is turned down.
Sensitive values must never reach a logger raw — always route payloads and
headers through `src.utils.masking.mask_headers` / `mask_body` first.
"""
from __future__ import annotations

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def get_logger(name: str = "framework") -> logging.Logger:
    """Return a configured logger; safe to call repeatedly."""
    logger = logging.getLogger(name)
    if logger.handlers:  # already configured
        return logger

    logger.setLevel(logging.DEBUG)
    os.makedirs(LOG_DIR, exist_ok=True)

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(LOG_FORMAT))

    file_handler = RotatingFileHandler(
        os.path.join(LOG_DIR, "api_tests.log"), maxBytes=5_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))

    logger.addHandler(console)
    logger.addHandler(file_handler)
    logger.propagate = False

    logging.getLogger("urllib3").setLevel(logging.WARNING)
    return logger

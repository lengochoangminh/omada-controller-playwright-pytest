import logging
import os
from datetime import datetime
from pathlib import Path

_logger = None
_log_file_path = None

LOGS_DIR = Path(__file__).parent.parent / "logs"


def get_logger() -> logging.Logger:
    global _logger, _log_file_path
    if _logger is not None:
        return _logger

    LOGS_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    _log_file_path = LOGS_DIR / f"test_{timestamp}.log"

    _logger = logging.getLogger("omada")
    _logger.setLevel(logging.INFO)

    fmt = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s", datefmt="%H:%M:%S")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)

    file_handler = logging.FileHandler(_log_file_path, encoding="utf-8")
    file_handler.setFormatter(fmt)

    _logger.addHandler(console_handler)
    _logger.addHandler(file_handler)

    _logger.info(f"Log file: {_log_file_path}")
    return _logger

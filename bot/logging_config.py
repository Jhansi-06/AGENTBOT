import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging(log_file: str = None, level: int = logging.INFO) -> logging.Logger:
    """Configures the logging system to output to both console and a log file.
    
    Creates the target log directory if it does not exist, and suppresses
    verbose logs from third-party libraries.
    """
    if log_file is None:
        project_root = Path(__file__).resolve().parent.parent
        log_dir = project_root / "logs"
        log_file = str(log_dir / "trading_bot.log")
    else:
        log_file_path = Path(log_file)
        log_dir = log_file_path.parent
        log_file = str(log_file_path)

    # Automatically create the logs directory if it doesn't exist
    if log_dir and not log_dir.exists():
        log_dir.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()
    
    # Avoid adding multiple handlers if setup is called multiple times
    if not root_logger.handlers:
        root_logger.setLevel(level)

        # Format matches: 2026-06-12 12:00:00 | INFO | client | Sending MARKET BUY order
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(module)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        # File Handler (UTF-8 encoding to prevent Windows errors with special characters)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(level)
        root_logger.addHandler(file_handler)

        # Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        console_handler.setLevel(level)
        root_logger.addHandler(console_handler)

        # Suppress verbose third-party logs
        logging.getLogger("urllib3").setLevel(logging.WARNING)
        logging.getLogger("requests").setLevel(logging.WARNING)
        logging.getLogger("binance").setLevel(logging.WARNING)

    return root_logger

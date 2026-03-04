import logging
import sys
from logging.handlers import RotatingFileHandler

def setup_logging(level: int = logging.INFO) -> None:
    log_format = "%(asctime)s | %(levelname)-8s | %(name)s — %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    handlers = [
        logging.StreamHandler(sys.stdout),  # keep terminal output
        RotatingFileHandler(
            "logs/address_book.log",
            maxBytes=5 * 1024 * 1024,  # 5 MB per file
            backupCount=3,              # keep last 3 rotated files
            encoding="utf-8",
        ),
    ]

    logging.basicConfig(level=level, format=log_format, datefmt=date_format, handlers=handlers)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
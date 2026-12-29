
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from app.core.request_context import request_id_context

class RequestContextFilter(logging.Filter):
    def filter(self, record):
        record.request_id = request_id_context.get()
        return True
    
# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Log directory and file
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "app.log"

APP_LOGGER_NAME = "banktest_ai"


def get_logger(name=APP_LOGGER_NAME):

    app_logger = logging.getLogger(APP_LOGGER_NAME)

    # Configure handlers only once
    if not app_logger.handlers:

        app_logger.setLevel(logging.INFO)
        app_logger.propagate = False

        formatter = logging.Formatter(
            "request_id=%(request_id)s | %(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.addFilter(RequestContextFilter())
        console_handler.setFormatter(formatter)

        # Rotating file handler
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,
            backupCount=3,
            encoding="utf-8"
        )
        file_handler.addFilter(RequestContextFilter())
        file_handler.setFormatter(formatter)

        app_logger.addHandler(console_handler)
        app_logger.addHandler(file_handler)

    if name == APP_LOGGER_NAME:
        return app_logger

    return app_logger.getChild(name)

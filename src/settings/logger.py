
import logging
import sys

from src.settings import settings


class ColoredFormatter(logging.Formatter):
    COLORS = {  # noqa: RUF012
        logging.DEBUG: "\033[36m",
        logging.INFO: "\033[32m",
        logging.WARNING: "\033[33m",
        logging.ERROR: "\033[31;1m",
        logging.CRITICAL: "\033[41;97m",
    }

    RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        original_levelname = record.levelname
        color = self.COLORS.get(record.levelno, "")

        record.levelname = f"{color}{original_levelname}{self.RESET}"

        try:
            return super().format(record)
        finally:
            record.levelname = original_levelname

def setup_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)

    handler.setFormatter(
        ColoredFormatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%H:%M:%S",
        )
    )

    logging.basicConfig(
        level=settings.LOG_LEVEL.upper(),
        handlers=[handler],
        force=True,
    )

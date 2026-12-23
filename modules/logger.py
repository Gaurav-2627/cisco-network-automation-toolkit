
import logging
from pathlib import Path
from config import LOG_DIR


def setup_logger():

    Path(LOG_DIR).mkdir(
        parents=True,
        exist_ok=True
    )

    log_file = Path(LOG_DIR) / "toolkit.log"

    logger = logging.getLogger("CiscoToolkit")
    logger.setLevel(logging.INFO)

    # Avoid adding duplicate handlers if called more than once.
    if not logger.handlers:

        file_handler = logging.FileHandler(
            log_file,
            encoding="utf-8"
        )

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )

        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)

    return logger


def log_operation(logger, operation, function):

    logger.info("STARTED: %s", operation)

    print(f"\n[LOG] Starting: {operation}")

    try:

        result = function()

        if result:

            logger.info("SUCCESS: %s", operation)
            print(f"[LOG] Completed: {operation}")

        else:

            logger.error("FAILED: %s", operation)
            print(f"[LOG] Failed: {operation}")

        return result

    except Exception:

        logger.exception("ERROR during: %s", operation)
        print(f"[LOG] Unexpected error during: {operation}")

        return False

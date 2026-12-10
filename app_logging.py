import logging
import sys
import threading
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOGGER_NAME = "odb_paster"
LOG_FILE_NAME = "error.log"


def get_app_directory():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def configure_app_logging():
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger

    log_path = get_app_directory() / LOG_FILE_NAME
    handler = RotatingFileHandler(
        log_path,
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s %(levelname)s [%(threadName)s] %(message)s"
        )
    )
    logger.addHandler(handler)
    logger.setLevel(logging.ERROR)
    logger.propagate = False

    def handle_uncaught_exception(exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        logger.critical(
            "Uncaught exception",
            exc_info=(exc_type, exc_value, exc_traceback),
        )

    def handle_uncaught_thread_exception(args):
        logger.critical(
            "Uncaught exception in thread %s",
            args.thread.name if args.thread else "unknown",
            exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
        )

    sys.excepthook = handle_uncaught_exception
    threading.excepthook = handle_uncaught_thread_exception
    return logger

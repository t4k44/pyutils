import logging
import sys

from rich.logging import RichHandler

from .utils import is_debug

def setup_logger(name: str):
    """
    呼び出し元の名前を受け取ってロガーを構成する。
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = RichHandler(rich_tracebacks=True, show_path=False, log_time_format="%H:%M:%S")

        logger.addHandler(handler)
        logger.propagate = False

        if is_debug():
            logger.setLevel(logging.DEBUG)
            formatter = logging.Formatter("[%(funcName)s: %(lineno)d] %(message)s")
        else:
            logger.setLevel(logging.INFO)
            formatter = logging.Formatter("%(message)s")

        handler.setFormatter(formatter)

    return logger

logger = setup_logger("default")

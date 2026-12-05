import logging

from rich.console import Console
from rich.logging import RichHandler

from .utils import is_debug


def setup_logger(name: str):
    """
    呼び出し元の名前を受け取ってロガーを構成する。
    同名で再度呼ばれた場合は、現在の DEBUG 環境変数に合わせてレベルを更新する。
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        # ログは stderr へ(CLI の stdout を汚さない)
        handler = RichHandler(console=Console(stderr=True), rich_tracebacks=True,
                              show_path=False, log_time_format="%H:%M:%S")
        logger.addHandler(handler)
        logger.propagate = False

    if is_debug():
        logger.setLevel(logging.DEBUG)
        formatter = logging.Formatter("[%(name)s.%(funcName)s: %(lineno)d] %(message)s")
    else:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter("%(message)s")
    for handler in logger.handlers:
        handler.setFormatter(formatter)

    return logger

logger = setup_logger("default")

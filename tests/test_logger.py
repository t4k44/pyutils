import logging

from pyutils.logger import setup_logger


def test_setup_logger_basic():
    logger = setup_logger("test_logger")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_logger"
    # デフォルトは INFO (DEBUG=0)
    assert logger.level == logging.INFO

def test_setup_logger_debug(monkeypatch):
    monkeypatch.setenv("DEBUG", "1")
    # ロガーはキャッシュされる可能性があるため、ユニークな名前を使用
    logger = setup_logger("debug_logger")
    assert logger.level == logging.DEBUG

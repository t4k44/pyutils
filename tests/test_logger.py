import logging

from pyutils.logger import setup_logger


def test_setup_logger_basic(monkeypatch):
    monkeypatch.delenv("DEBUG", raising=False)
    logger = setup_logger("test_logger")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test_logger"
    # デフォルトは INFO (DEBUG未設定)
    assert logger.level == logging.INFO

def test_setup_logger_level_updates(monkeypatch):
    monkeypatch.delenv("DEBUG", raising=False)
    assert setup_logger("toggle_logger").level == logging.INFO
    monkeypatch.setenv("DEBUG", "1")
    # 同名でも現在の DEBUG に合わせて更新される
    assert setup_logger("toggle_logger").level == logging.DEBUG

def test_setup_logger_debug(monkeypatch):
    monkeypatch.setenv("DEBUG", "1")
    # ロガーはキャッシュされる可能性があるため、ユニークな名前を使用
    logger = setup_logger("debug_logger")
    assert logger.level == logging.DEBUG

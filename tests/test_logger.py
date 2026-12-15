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


def test_setup_logger_handler_configuration(monkeypatch):
    import uuid

    from rich.logging import RichHandler

    monkeypatch.delenv("DEBUG", raising=False)
    name = f"handler_logger_{uuid.uuid4().hex}"
    logger = setup_logger(name)
    try:
        # handler は1つだけ、stderr 向け RichHandler
        assert len(logger.handlers) == 1
        handler = logger.handlers[0]
        assert isinstance(handler, RichHandler)
        assert handler.console.stderr is True
        assert handler.rich_tracebacks is True
        assert handler._log_render.show_path is False
        assert handler._log_render.time_format == "%H:%M:%S"
        assert logger.propagate is False

        record = logging.LogRecord(
            name, logging.INFO, __file__, 12, "hello", (), None)
        record.funcName = "some_func"
        # 非DEBUG時はメッセージのみ
        assert handler.formatter.format(record) == "hello"

        # 同名で再度呼んでも handler は増えず、DEBUG用フォーマッタに切り替わる
        monkeypatch.setenv("DEBUG", "1")
        logger2 = setup_logger(name)
        assert logger2 is logger
        assert len(logger.handlers) == 1
        assert handler.formatter.format(record) == \
            f"[{name}.some_func: 12] hello"
    finally:
        for handler in list(logger.handlers):
            logger.removeHandler(handler)

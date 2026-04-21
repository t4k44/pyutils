import os
from pyutils.utils import is_debug

def test_is_debug_true(monkeypatch):
    monkeypatch.setenv("DEBUG", "1")
    assert is_debug() is True

def test_is_debug_false(monkeypatch):
    monkeypatch.setenv("DEBUG", "0")
    assert is_debug() is False

def test_is_debug_default(monkeypatch):
    monkeypatch.delenv("DEBUG", raising=False)
    assert is_debug() is False

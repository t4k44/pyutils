from contextlib import contextmanager


def is_debug() -> bool:
    import os
    return os.getenv("DEBUG", "0") == "1"

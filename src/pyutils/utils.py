import os


def is_debug() -> bool:
    return os.getenv("DEBUG", "0") == "1"

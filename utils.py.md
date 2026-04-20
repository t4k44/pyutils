This file is a merged representation of a subset of the codebase, containing specifically included files, combined into a single document by Repomix.

# File Summary

## Purpose
This file contains a packed representation of a subset of the repository's contents that is considered the most important context.
It is designed to be easily consumable by AI systems for analysis, code review,
or other automated processes.

## File Format
The content is organized as follows:
1. This summary section
2. Repository information
3. Directory structure
4. Repository files (if enabled)
5. Multiple file entries, each consisting of:
  a. A header with the file path (## File: path/to/file)
  b. The full contents of the file in a code block

## Usage Guidelines
- This file should be treated as read-only. Any changes should be made to the
  original repository files, not this packed version.
- When processing this file, use the file path to distinguish
  between different files in the repository.
- Be aware that this file may contain sensitive information. Handle it with
  the same level of security as you would the original repository.

## Notes
- Some files may have been excluded based on .gitignore rules and Repomix's configuration
- Binary files are not included in this packed representation. Please refer to the Repository Structure section for a complete list of file paths, including binary files
- Only files matching these patterns are included: pyproject.toml, src/**/*.py
- Files matching patterns in .gitignore are excluded
- Files matching default ignore patterns are excluded
- Files are sorted by Git change count (files with more changes are at the bottom)

# Directory Structure
```
src/
  pyutils/
    __init__.py
    config.py
    db.py
    format.py
    logger.py
    utils.py
pyproject.toml
```

# Files

## File: src/pyutils/format.py
```python
from datetime import datetime
import re

def to_datetime(v_str: str) -> datetime:
    dt = datetime.now()
    if re.match(r"^\d{4}-\d{2}-\d{2}$", v_str):
        dt = datetime.strptime(v_str, "%Y-%m-%d")
    if re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$", v_str):
        dt = datetime.strptime(v_str, "%Y-%m-%d %H:%M")
    if re.match(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$", v_str):
        dt = datetime.strptime(v_str, "%Y-%m-%d %H:%M:%S")
    if m := re.match(r"^(\d{2}):(\d{2})(?::(\d{2}))?$", v_str):
        hh, mm, ss = map(int, [x if x is not None else "0" for x in m.groups()])
        dt = dt.replace(hour=hh, minute=mm, second=ss, microsecond=0)

    return dt

def normalize_time(v_str: str) -> str:
    return to_datetime(v_str).strftime("%F %T")
```

## File: src/pyutils/__init__.py
```python
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("pyutils")
except PackageNotFoundError:
    __version__ = "0.0.0"
```

## File: src/pyutils/logger.py
```python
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
```

## File: src/pyutils/utils.py
```python
from contextlib import contextmanager


def is_debug() -> bool:
    import os
    return os.getenv("DEBUG", "0") == "1"
```

## File: pyproject.toml
```toml
[project]
name = "pyutils"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
authors = [
    { name = "t4k44", email = "95964+t4k44@users.noreply.github.com" }
]
requires-python = ">=3.13"
dependencies = [
    "rich>=15.0.0",
]

[build-system]
requires = ["uv_build>=0.9.21,<0.10.0"]
build-backend = "uv_build"
```

## File: src/pyutils/config.py
```python
import os
from pathlib import Path
from pydantic import BaseModel

def load_config(app_name: str, default_config: dict):
    """ ~/.config/narou/config.toml から設定を読み込む

    usage:
        DEFAULTS = {
            "db_path": "~/.config/mine/llogs.db",
        }
        CONFIG = load_config("lifelog", DEFAULTS)

        def get_db():
            path = Path(CONFIG["DB_PATH"]).expanduser()
    """
    config_dir = Path(os.getenv("XDG_CONFIG_HOME", Path.home() / ".config")) / app_name
    config_path = config_dir / "config.toml"

    conf = default_config.copy()

    if config_path.exists():
        with open(config_path, "rb") as f:
            user_data = tomllib.load(f)
            for s in section_names:
                conf.update(user_data.get(s, {}))

    # パスっぽければ展開、そうでなければそのまま
    return {
        k.upper(): Path(v).expanduser() if isinstance(v, str) and ("/" in v or "~" in v) else v 
        for k, v in conf.items()
    }
```

## File: src/pyutils/db.py
```python
from contextlib import contextmanager
from sqlite_utils import Database
from typing import Any, Dict, Optional

@contextmanager
def get_db(path):
    """ sqlite_utils connection取得

    usage:
        with get_db(DB_PATH) as db:
            db["table_name"].insert(data)
    """
    db = Database(path)
    try:
        yield db
    finally:
        if db.conn:
            db.conn.close()


def upsert_data(
    db: Database, 
    table_name: str, 
    data: Dict[str, Any], 
    pk: str = "id"
) -> Optional[Any]:
    """
    sqlite-utilsのupsertをラップ。
    - pkがdataに含まれ、かつ有効な値がある場合は更新(UPDATE)
    - そうでない場合は新規登録(INSERT)として振る舞うよう調整

    usage:
        new_id = upsert_data(db, "lifelog", data)
        print(f"Saved! ID: {new_id}")
    """
    record = data.copy()

    if pk in record and not record[pk]:
        del record[pk]

    try:
        if pk in record and record[pk] is not None:
            table = db[table_name].upsert(record, pk=pk)
        else:
            table = db[table_name].insert(record)

        return table.last_pk

    except Exception as e:
        # 5. エラーハンドリングの統一
        # logger.error(f"Failed to upsert to {table_name}: {e}")
        raise e
```

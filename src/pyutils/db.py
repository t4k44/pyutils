from contextlib import contextmanager
from pathlib import Path
from typing import Any

from sqlite_utils import Database

from .logger import setup_logger

logger = setup_logger(__name__)

@contextmanager
def get_db(path):
    """ sqlite_utils connection取得

    usage:
        with get_db(DB_PATH) as db:
            db["table_name"].insert(data)
    """
    if str(path) != ":memory:":
        Path(path).expanduser().parent.mkdir(parents=True, exist_ok=True)
    db = Database(path)
    logger.debug(f"db path: {path}")
    try:
        yield db
    finally:
        if db.conn:
            db.conn.close()


def upsert_data(
    db: Database,
    table_name: str,
    data: dict[str, Any],
    pk: str = "id"
) -> Any | None:
    """
    sqlite-utilsのupsertをラップ。
    - pkがdataに含まれ、かつ有効な値がある場合は更新(UPDATE)
    - そうでない場合は新規登録(INSERT)として振る舞うよう調整

    usage:
        new_id = upsert_data(db, "lifelog", data)
        print(f"Saved! ID: {new_id}")
    """
    record = data.copy()

    # pk=0 は有効なIDとして扱い、None と空文字だけを未指定とみなす
    if pk in record and record[pk] in (None, ""):
        del record[pk]

    try:
        if pk in record and record[pk] is not None:
            logger.debug(f"upsert: {table_name}")
            table = db[table_name].upsert(record, pk=pk)
        else:
            logger.debug(f"insert: {table_name}")
            table = db[table_name].insert(record, pk=pk)

        return table.last_pk

    except Exception as e:
        # 5. エラーハンドリングの統一
        logger.error(f"Failed to upsert to {table_name}: {e}")
        raise

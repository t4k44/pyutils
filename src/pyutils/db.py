from contextlib import contextmanager
from sqlite_utils import Database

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

from contextlib import contextmanager
from sqlite_utils import Database

@contextmanager
def get_db(path):
    from sqlite_utils import Database
    from .core import DB_PATH

    db = Database(path)
    try:
        yield db
    finally:
        if db.conn:
            db.conn.close()

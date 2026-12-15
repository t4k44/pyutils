from sqlite_utils import Database

from pyutils.db import get_db, upsert_data


def test_get_db(tmp_path):
    db_path = tmp_path / "test.db"
    with get_db(db_path) as db:
        assert isinstance(db, Database)
        db["test"].insert({"id": 1, "name": "foo"})

    # 閉じた後にデータがあるか再確認
    with get_db(db_path) as db:
        rows = list(db["test"].rows)
        assert len(rows) == 1
        assert rows[0]["name"] == "foo"

def test_upsert_data_insert(tmp_path):
    db_path = tmp_path / "test.db"
    with get_db(db_path) as db:
        data = {"name": "new item", "value": 10}
        pk = upsert_data(db, "items", data)

        assert pk is not None
        assert db["items"].count == 1
        row = db["items"].get(pk)
        assert row["name"] == "new item"

def test_upsert_data_update(tmp_path):
    db_path = tmp_path / "test.db"
    with get_db(db_path) as db:
        # 初期データ
        pk = upsert_data(db, "items", {"name": "old", "value": 5})

        # 更新
        data = {"id": pk, "name": "updated", "value": 20}
        new_pk = upsert_data(db, "items", data)

        assert new_pk == pk
        assert db["items"].count == 1
        row = db["items"].get(pk)
        assert row["name"] == "updated"
        assert row["value"] == 20

def test_upsert_data_with_empty_pk(tmp_path):
    db_path = tmp_path / "test.db"
    with get_db(db_path) as db:
        # pk が None や空文字の場合は新規登録として扱われることを確認
        data = {"id": None, "name": "no-pk", "value": 1}
        pk = upsert_data(db, "items", data)
        assert pk is not None
        assert db["items"].count == 1


def test_get_db_creates_parent_dir(tmp_path):
    db_path = tmp_path / "nested" / "dir" / "test.db"
    with get_db(db_path) as db:
        db["test"].insert({"id": 1})
    assert db_path.exists()

def test_upsert_data_with_zero_pk(tmp_path):
    # pk=0 は未指定ではなく、有効なIDとして扱う
    with get_db(tmp_path / "test.db") as db:
        pk = upsert_data(db, "items", {"id": 0, "name": "zero"})
        assert pk == 0
        assert db["items"].get(0)["name"] == "zero"


def test_upsert_data_with_empty_string_pk(tmp_path):
    # pk="" も未指定として新規登録になる
    with get_db(tmp_path / "test.db") as db:
        pk = upsert_data(db, "items", {"id": "", "name": "empty-pk"})
        assert pk not in (None, "")
        assert db["items"].get(pk)["name"] == "empty-pk"


def test_upsert_data_error_is_logged_and_reraised(tmp_path, capsys):
    import sqlite3

    import pytest
    with get_db(tmp_path / "test.db") as db:
        db["items"].create({"id": int, "name": str}, pk="id", not_null={"name"})
        db["items"].insert({"id": 1, "name": "x"})
        with pytest.raises(sqlite3.IntegrityError):
            upsert_data(db, "items", {"id": 1, "name": None})
    assert "Failed to upsert to items" in capsys.readouterr().err

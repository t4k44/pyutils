# pyutils

個人用の Python ユーティリティ集です。自分の CLI ツールや小さいアプリで繰り返し書いていた処理をまとめています。

- Python 3.13 以上
- 依存: [rich](https://github.com/Textualize/rich)、[sqlite-utils](https://sqlite-utils.datasette.io/)

## インストール

タグを指定して git から入れます。

```toml
# pyproject.toml
dependencies = [
    "pyutils @ git+https://github.com/t4k44/pyutils.git@0.2.0",
]
```

```sh
uv add "pyutils @ git+https://github.com/t4k44/pyutils.git@0.2.0"
```

## モジュール

### pyutils.config — 設定ファイルの読み込み

`~/.config/<app_name>/config.toml`（`XDG_CONFIG_HOME` が絶対パスで設定されていればそちら）を読み、既定値とマージして返します。戻り値のキーは大文字化されます。ファイルが無ければ既定値そのままです。

```python
from pyutils.config import load_config

DEFAULTS = {
    "db_path": "~/.local/share/myapp/data.db",
    "editor": "nvim",
}

# セクションなしの config.toml
CONFIG = load_config("myapp", DEFAULTS, path_keys=["db_path"])
# CONFIG["DB_PATH"] は Path、CONFIG["EDITOR"] は str のまま

# [paths] [apps] のようなセクション形式
CONFIG = load_config("myapp", DEFAULTS, ["paths", "apps"], path_keys=["db_path"])
```

- `path_keys` に指定したキーだけ `Path` に変換します（推奨）。指定しない場合は従来互換で、`/` か `~` を含む文字列をすべて `Path` 化します。コマンド文字列などに `/` が含まれると誤変換するので、新規コードでは `path_keys` を指定してください。
- 既定値に無いキーやセクションが config.toml にあると、警告ログを出します（値は保持されます）。古い設定が残っていることに気づくためのものです。
- キーの大文字小文字のゆれは既定値側の表記に寄せます。
- TOML が壊れている場合や、セクションがテーブルでない場合は `ValueError` を送出します。

### pyutils.logger — ロガー

stderr へ出す RichHandler 付きロガーを返します。CLI の stdout を汚しません。

```python
from pyutils.logger import setup_logger

logger = setup_logger(__name__)
logger.info("started")
logger.debug("details")  # DEBUG=1 のときだけ出る
```

- 環境変数 `DEBUG=1` で DEBUG レベルになり、モジュール名・関数名・行番号付きのフォーマットになります。それ以外は INFO レベルでメッセージのみです。
- 同名で再度呼ぶと、その時点の `DEBUG` に合わせてレベルとフォーマットを更新します（handler は増えません）。

### pyutils.db — SQLite

sqlite-utils の薄いラッパーです。

```python
from pyutils.db import get_db, upsert_data

with get_db(CONFIG["DB_PATH"]) as db:
    new_id = upsert_data(db, "items", {"title": "hello"})
    upsert_data(db, "items", {"id": new_id, "title": "hello!"})  # 更新
```

- `get_db(path)` はコンテキストマネージャで、親ディレクトリが無ければ作り、終了時に接続を閉じます。`":memory:"` も使えます。
- `upsert_data(db, table, data, pk="id")` は、`data` に有効な主キーがあれば更新、無ければ新規登録し、主キーを返します。主キーが `None` や空文字の場合は未指定として扱います（`0` は有効な ID です）。エラー時はログを出して再送出します。

### pyutils.format — 日時文字列の解析

```python
from pyutils.format import normalize_time, to_datetime, to_datetime_or_now

to_datetime("2026-12-15")            # datetime(2026, 12, 15, 0, 0)
to_datetime("09:30")                 # 今日の 09:30
to_datetime("2026-12-15 09:30:05")   # 秒は省略可
normalize_time("09:30")              # "2026-12-15 09:30:00" 形式の文字列
```

- 対応形式は `YYYY-MM-DD` / `HH:MM[:SS]`（今日）/ `YYYY-MM-DD HH:MM[:SS]` です。
- 解釈できない文字列や範囲外の値（`25:00` など）は `ValueError` を送出します。入力をそのまま渡す箇所では例外処理をしてください。
- 従来の「解釈できなければ現在時刻」という挙動が要る場合は `to_datetime_or_now` を使います。

### pyutils.utils

- `is_debug()`: 環境変数 `DEBUG` が `"1"` のときだけ `True`。

## 開発

```sh
uv run --group dev pytest
```

mutmut によるミューテーションテストも回しています（209 mutants 中 killed 197、残りは等価ミュータント）。

## ライセンス

MIT(`LICENSE.md`)

import copy
import os
import tomllib
from pathlib import Path

from .logger import setup_logger

logger = setup_logger(__name__)


def _config_dir(app_name: str) -> Path:
    xdg = os.getenv("XDG_CONFIG_HOME", "")
    base = Path(xdg) if xdg and Path(xdg).is_absolute() else Path.home() / ".config"
    return base / app_name


def load_config(app_name: str, default_config: dict, section_names: list | None = None,
                path_keys: list | None = None):
    """ ~/.config/<app_name>/config.toml から設定を読み込む

    usage:
        DEFAULTS = { "db_path": "~/.config/mine/llogs.db", }
        CONFIG = load_config("lifelog", DEFAULTS)   # セクションがないシンプルな config.toml に対応。
        CONFIG = load_config("lifelog", DEFAULTS, ["paths", "apps"])    # 構造化された config.toml に対応。

    path_keys を指定すると、そのキーだけを Path に変換する(推奨)。
    指定しない場合は従来通り、"/" か "~" を含む文字列を全て Path 化する。
    戻り値のキーは大文字化される。
    """
    config_path = _config_dir(app_name) / "config.toml"
    logger.debug(f"config_path: {config_path}")

    conf = copy.deepcopy(default_config)
    # ユーザー側キーの大文字小文字ゆれを既定キーの表記に寄せる
    key_by_lower = {k.lower(): k for k in conf}

    def merge(user_values: dict, where: str):
        for key, value in user_values.items():
            canonical = key_by_lower.get(key.lower())
            if canonical is None:
                logger.warning(f"unknown config key: {where}{key}")
                conf[key] = value
            else:
                conf[canonical] = value

    if config_path.exists():
        try:
            with open(config_path, "rb") as f:
                user_data = tomllib.load(f)
        except tomllib.TOMLDecodeError as e:
            raise ValueError(f"config file is invalid: {config_path}: {e}") from e

        if section_names:
            for section in user_data:
                if section not in section_names:
                    logger.warning(f"unknown config section: [{section}]")
            # 特定のセクション [paths] [apps] 等を順にマージ
            for s in section_names:
                values = user_data.get(s, {})
                if not isinstance(values, dict):
                    raise ValueError(
                        f"config section [{s}] must be a table: {config_path}")
                logger.debug(f"section_name: {s}")
                merge(values, f"[{s}] ")
        else:
            # セクション指定がない場合はルート直下をマージ
            merge(user_data, "")

    logger.debug(f"config: {conf}")

    if path_keys is not None:
        wanted = {k.lower() for k in path_keys}
        return {
            k.upper(): Path(v).expanduser()
            if k.lower() in wanted and isinstance(v, str) else v
            for k, v in conf.items()
        }

    # 従来互換: パスっぽければ展開、そうでなければそのまま
    return {
        k.upper(): Path(v).expanduser() if isinstance(v, str) and ("/" in v or "~" in v) else v
        for k, v in conf.items()
    }

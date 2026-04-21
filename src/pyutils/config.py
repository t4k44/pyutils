import os
import tomllib
from pathlib import Path
from typing import Optional

from .logger import setup_logger

logger = setup_logger(__name__)

def load_config(app_name: str, default_config: dict, section_names: Optional[list]=None):
    """ ~/.config/narou/config.toml から設定を読み込む

    usage:
        DEFAULTS = { "db_path": "~/.config/mine/llogs.db", }
        CONFIG = load_config("lifelog", DEFAULTS)   # セクションがないシンプルな config.toml に対応。
        CONFIG = load_config("lifelog", DEFAULTS, ["paths", "apps"])    # 構造化された config.toml に対応。

        def get_db():
            path = Path(CONFIG["DB_PATH"]).expanduser()
    """
    config_dir = Path(os.getenv("XDG_CONFIG_HOME", Path.home() / ".config")) / app_name
    config_path = config_dir / "config.toml"
    logger.debug(f"config_path: {config_path}")

    conf = default_config.copy()

    if config_path.exists():
        with open(config_path, "rb") as f:
            user_data = tomllib.load(f)

            if section_names:
                # 特定のセクション [paths] [apps] 等を順にマージ
                for s in section_names:
                    logger.debug(f"section_name: {s}")
                    conf.update(user_data.get(s, {}))
            else:
                # セクション指定がない場合はルート直下をマージ
                conf.update(user_data)

    logger.debug(f"config: {conf}")

    # パスっぽければ展開、そうでなければそのまま
    return {
        k.upper(): Path(v).expanduser() if isinstance(v, str) and ("/" in v or "~" in v) else v
        for k, v in conf.items()
    }

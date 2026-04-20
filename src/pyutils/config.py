import os
import tomllib
from pathlib import Path


def load_config(app_name: str, default_config: dict, section_names=["paths", "apps"]):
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

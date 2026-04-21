import os
import tomllib
from pathlib import Path
from pyutils.config import load_config

def test_load_config_default(tmp_path, monkeypatch):
    # XDG_CONFIG_HOME を一時ディレクトリに設定
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    
    app_name = "testapp"
    defaults = {"db_path": "~/test.db", "debug": False}
    
    # ファイルが存在しない場合はデフォルトが返る
    config = load_config(app_name, defaults)
    
    assert config["DB_PATH"] == Path("~/test.db").expanduser()
    assert config["DEBUG"] is False

def test_load_config_with_file(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    
    app_name = "testapp"
    config_dir = tmp_path / app_name
    config_dir.mkdir()
    config_file = config_dir / "config.toml"
    
    with open(config_file, "w") as f:
        f.write('db_path = "/tmp/data.db"\ndebug = true\n')
        
    defaults = {"db_path": "~/test.db", "debug": False}
    config = load_config(app_name, defaults)
    
    assert config["DB_PATH"] == Path("/tmp/data.db")
    assert config["DEBUG"] is True

def test_load_config_with_sections(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    
    app_name = "testapp"
    config_dir = tmp_path / app_name
    config_dir.mkdir()
    config_file = config_dir / "config.toml"
    
    with open(config_file, "w") as f:
        f.write('[paths]\ndb_path = "/custom/path.db"\n[settings]\nverbose = true\n')
        
    defaults = {"db_path": "~/test.db", "verbose": False}
    # 特定のセクションのみをマージ
    config = load_config(app_name, defaults, section_names=["paths", "settings"])
    
    assert config["DB_PATH"] == Path("/custom/path.db")
    assert config["VERBOSE"] is True

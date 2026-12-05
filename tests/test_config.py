from pathlib import Path

import pytest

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


def test_load_config_path_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    defaults = {"db_path": "~/test.db", "copy_cmd": "/usr/bin/copyq copy"}
    config = load_config("testapp", defaults, path_keys=["db_path"])
    assert config["DB_PATH"] == Path("~/test.db").expanduser()
    # path_keys 外は "/" を含んでいても文字列のまま
    assert config["COPY_CMD"] == "/usr/bin/copyq copy"

def test_load_config_defaults_not_shared(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    defaults = {"cmd": ["copyq", "copy"]}
    config = load_config("testapp", defaults)
    config["CMD"].append("extra")
    assert defaults["cmd"] == ["copyq", "copy"]

def test_load_config_invalid_toml(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text("this is = = invalid\n")
    with pytest.raises(ValueError, match="config file is invalid"):
        load_config("testapp", {"a": 1})

def test_load_config_section_must_be_table(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text('paths = "oops"\n')
    with pytest.raises(ValueError, match="must be a table"):
        load_config("testapp", {"a": 1}, section_names=["paths"])

def test_load_config_unknown_key_warns(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text("typo_key = 1\n")
    load_config("testapp", {"a": 1})
    assert "unknown config key" in capsys.readouterr().err

def test_load_config_empty_xdg_falls_back(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", "")
    monkeypatch.setenv("HOME", str(tmp_path))
    config = load_config("testapp", {"db_path": "~/test.db"})
    assert config["DB_PATH"] == tmp_path / "test.db"

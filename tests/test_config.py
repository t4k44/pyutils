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


def _write_home_config(tmp_path, text):
    config_dir = tmp_path / ".config" / "testapp"
    config_dir.mkdir(parents=True)
    (config_dir / "config.toml").write_text(text)


def test_load_config_xdg_unset_uses_home_config(tmp_path, monkeypatch):
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    _write_home_config(tmp_path, 'db_path = "/from/home.db"\n')
    config = load_config("testapp", {"db_path": "~/test.db"})
    assert config["DB_PATH"] == Path("/from/home.db")


def test_load_config_relative_xdg_falls_back_to_home(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", "relative/path")
    monkeypatch.setenv("HOME", str(tmp_path))
    _write_home_config(tmp_path, 'db_path = "/from/home.db"\n')
    config = load_config("testapp", {"db_path": "~/test.db"})
    assert config["DB_PATH"] == Path("/from/home.db")


def test_load_config_empty_xdg_uses_home_config(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", "")
    monkeypatch.setenv("HOME", str(tmp_path))
    _write_home_config(tmp_path, 'db_path = "/from/home.db"\n')
    config = load_config("testapp", {"db_path": "~/test.db"})
    assert config["DB_PATH"] == Path("/from/home.db")


def test_load_config_key_case_variant_is_known(tmp_path, monkeypatch, capsys):
    # 既定キーと大文字小文字だけ違うキーは未知キー警告にならない
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text('DB_Path = "/custom.db"\n')
    config = load_config("testapp", {"db_path": "~/test.db"})
    assert config["DB_PATH"] == Path("/custom.db")
    assert "unknown config key" not in capsys.readouterr().err


def test_load_config_unknown_key_value_is_kept(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text("typo_key = 123\n")
    config = load_config("testapp", {"a": 1})
    assert config["TYPO_KEY"] == 123


def test_load_config_unknown_section_warns(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text(
        '[paths]\ndb_path = "/custom.db"\n[bogus]\nx = 1\n')
    load_config("testapp", {"db_path": "~/test.db"}, section_names=["paths"])
    err = capsys.readouterr().err
    assert "unknown config section: [bogus]" in err
    assert "unknown config section: [paths]" not in err


def test_load_config_missing_section_is_ok(tmp_path, monkeypatch):
    # section_names にあってもファイルに無いセクションは既定値のまま
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text('[paths]\ndb_path = "/custom.db"\n')
    config = load_config(
        "testapp", {"db_path": "~/test.db", "verbose": False},
        section_names=["paths", "settings"])
    assert config["DB_PATH"] == Path("/custom.db")
    assert config["VERBOSE"] is False


def test_load_config_unknown_key_warning_shows_section(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text("[paths]\ntypo_key = 1\n")
    load_config("testapp", {"a": 1}, section_names=["paths"])
    assert "unknown config key: [paths] typo_key" in capsys.readouterr().err


def test_load_config_unknown_key_warning_root_has_no_prefix(
        tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config_dir = tmp_path / "testapp"
    config_dir.mkdir()
    (config_dir / "config.toml").write_text("typo_key = 1\n")
    load_config("testapp", {"a": 1})
    assert "unknown config key: typo_key" in capsys.readouterr().err


def test_load_config_legacy_path_heuristic(tmp_path, monkeypatch):
    # path_keys 未指定の従来互換: "/" か "~" を含む文字列だけ Path 化
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    config = load_config("testapp", {
        "plain": "just-a-word",
        "tilde": "~",
        "slash": "a/b",
    })
    assert config["PLAIN"] == "just-a-word"
    assert isinstance(config["TILDE"], Path)
    assert isinstance(config["SLASH"], Path)

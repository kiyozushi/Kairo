from src.kairo.config import appearance, backup


def test_preview_window_gaps():
    """Check that Kairo correctly updates window gaps."""
    original = "layout {\n    gaps 16\n}"

    result = appearance.preview_window_gaps(original, 32)

    assert "gaps 32" in result
    assert "gaps 16" not in result
    assert "gaps 16" in original

def test_insert_window_gaps():
    """Check that Kairo inserts a missing gaps entry."""
    original = "layout {\n    focus-ring {\n        off\n    }\n}"

    result = appearance.preview_window_gaps(original, 32)

    assert "gaps 32" in result
    assert "focus-ring" in result
    assert "off" in result
    assert "gaps 32" not in original

def test_write_config_safely(tmp_path):
    """Check that Kairo safely replaces configuration contents."""
    config = tmp_path / "custom.kdl"
    config.write_text("gaps 16", encoding="utf-8")

    appearance.write_config_safely(config, "gaps 32")

    assert config.read_text(encoding="utf-8") == "gaps 32"
    assert len(list(tmp_path.iterdir())) == 1

def test_apply_window_gaps(tmp_path, monkeypatch):
    """Check that Kairo applies changes and creates a backup."""
    original = "layout {\n    gaps 16\n}"
    config = tmp_path / "custom.kdl"
    config.write_text(original, encoding="utf-8")

    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    monkeypatch.setattr(
        appearance, "get_custom_config_path", lambda: config
    )

    monkeypatch.setattr(
        backup, "get_backup_directory", lambda: backup_dir
    )

    monkeypatch.setattr(
        appearance, "validate_preview",
        lambda content: {"success": True, "message": "Valid"}
    )

    monkeypatch.setattr(
        appearance, "validate_config",
        lambda: (True, "Configuration is valid")
    )

    result = appearance.apply_window_gaps(original, 32)

    assert result["success"] is True
    assert "gaps 32" in config.read_text(encoding="utf-8")

    backups = list(backup_dir.iterdir())

    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == original


def test_window_gaps_rollback(tmp_path, monkeypatch):
    """Check that Kairo restores the original configuration on failure."""
    original = "layout {\n    gaps 16\n}"
    config = tmp_path / "custom.kdl"
    config.write_text(original, encoding="utf-8")

    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    monkeypatch.setattr(
        appearance, "get_custom_config_path", lambda: config
    )

    monkeypatch.setattr(
        backup, "get_backup_directory", lambda: backup_dir
    )

    monkeypatch.setattr(
        appearance, "validate_preview",
        lambda content: {"success": True, "message": "Valid"}
    )

    monkeypatch.setattr(
        appearance, "validate_config",
        lambda: (False, "Invalid configuration")
    )

    result = appearance.apply_window_gaps(original, 32)

    assert result["success"] is False
    assert "rolled back" in result["message"]
    assert config.read_text(encoding="utf-8") == original

    backups = list(backup_dir.iterdir())

    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == original

def test_external_config_change(tmp_path, monkeypatch):
    """Check that Kairo protects externally modified configurations."""
    original = "layout {\n    gaps 16\n}"
    modified = "layout {\n    gaps 24\n}"

    config = tmp_path / "custom.kdl"
    config.write_text(modified, encoding="utf-8")

    monkeypatch.setattr(
        appearance, "get_custom_config_path", lambda: config
    )

    result = appearance.apply_window_gaps(original, 32)

    assert result["success"] is False
    assert "changed externally" in result["message"]
    assert config.read_text(encoding="utf-8") == modified
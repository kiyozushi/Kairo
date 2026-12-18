from src.kairo.config import backup


def test_create_backup(tmp_path, monkeypatch):
    """Check that Kairo creates an identical configuration backup."""
    config = tmp_path / "settings.kdl"
    config.write_text("layout { gaps 16; }", encoding="utf-8")

    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()

    monkeypatch.setattr(
        backup,
        "get_backup_directory",
        lambda: backup_dir
    )

    result = backup.create_backup(config)

    assert result.is_file()
    assert result.parent == backup_dir
    assert result.read_bytes() == config.read_bytes()

def test_missing_backup_source(tmp_path):
    """Check that Kairo detects a missing backup source"""
    config = tmp_path / "non-existent.kdl"

    result = backup.safe_create_backup(config)

    assert result["success"] is False
    assert result["message"] == "Configuration file not found"


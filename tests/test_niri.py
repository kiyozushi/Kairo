import subprocess
from unittest.mock import patch
from src.kairo.config import niri


def test_regular_file(tmp_path, monkeypatch):
    """Check that Kairo recognises a regular file."""
    config = tmp_path / "config.kdl"
    config.touch()

    monkeypatch.setattr(niri, "get_config_path", lambda: config)

    assert niri.get_config_status() == "Regular File"


def test_missing_config(tmp_path, monkeypatch):
    """Check that Kairo recognises a missing configuration."""
    config = tmp_path / "config.kdl"

    monkeypatch.setattr(niri, "get_config_path", lambda: config)

    assert niri.get_config_status() == "Missing"

def test_valid_symlink(tmp_path, monkeypatch):
    """Check that Kairo can check for a valid symlink"""
    target = tmp_path / "original.kdl"
    config = tmp_path / "config.kdl"
    target.touch()
    config.symlink_to(target)

    monkeypatch.setattr(niri, "get_config_path", lambda: config)

    assert niri.get_config_status() == "Symlink"

def test_symlink_loop(tmp_path, monkeypatch):
    """Check that kairo can check for a broken symlink"""
    config = tmp_path / "config.kdl"
    config.symlink_to(config)

    monkeypatch.setattr(niri, "get_config_path", lambda: config)

    assert niri.get_config_status() == "Self Referencing Symlink"

def test_broken_symlink(tmp_path, monkeypatch):
    """Check that Kairo detects a missing symlink target."""
    target = tmp_path / "original.kdl"
    config = tmp_path / "config.kdl"

    config.symlink_to(target)

    monkeypatch.setattr(niri, "get_config_path", lambda: config)

    assert niri.get_config_status() == "Broken Symlink"

def test_validation_success():
    """Check that successful validation returns the correct result"""
    with patch.object(niri.subprocess, "run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["niri", "validate"],
            returncode=0,
            stdout="",
            stderr=""
        )

        valid, message = niri.validate_config()

        assert valid is True
        assert message == "Configuration is valid"

def test_validation_failure():
    """Displays an error message if there is an unsuccessful validation"""
    with patch.object(niri.subprocess, "run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["niri", "validate"],
            returncode=1,
            stdout="",
            stderr="Invalid configuration"
        )

        valid, message = niri.validate_config()

        assert valid is False
        assert message == "Invalid configuration"

def test_validation_custom_path(tmp_path):
    """Check that Kairo validates a supplied configuration path."""
    config = tmp_path / "custom.kdl"
    config.touch()

    with patch.object(niri.subprocess, "run") as mock_run:
        mock_run.return_value = subprocess.CompletedProcess(
            args=["niri", "validate", "-c", str(config)],
            returncode=0,
            stdout="",
            stderr=""
        )

        niri.validate_config(config)

        mock_run.assert_called_once_with(
            ["niri", "validate", "-c", str(config)],
            capture_output=True,
            text=True,
            timeout=10,
        )
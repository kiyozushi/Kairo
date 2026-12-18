import shutil
from datetime import datetime
from pathlib import Path

def get_backup_directory() -> Path:
    """Return Kairo's backup directory, creating it if necessary."""
    backup_dir = Path.home() / ".local" / "share" / "kairo" / "backups"

    backup_dir.mkdir(mode=0o700, parents=True, exist_ok=True)

    return backup_dir

def create_backup(config_path: Path) -> Path:
    """Create a timestamped backup of a configuration file."""
    source = config_path.resolve(strict=True)

    if not source.is_file():
        raise ValueError("Configuration path is not a regular file")

    backup_dir = get_backup_directory()

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

    backup_name = f"{config_path.stem}_{timestamp}{config_path.suffix}"

    backup_path = backup_dir / backup_name

    shutil.copy2(source, backup_path)

    return backup_path

def safe_create_backup(config_path: Path) -> dict[str, bool | str]:
    """Attempt to create a backup and report the result."""
    try:
        backup_path = create_backup(config_path)
        return {
            "success": True,
            "message": f"Backup created: {backup_path}"
        }

    except FileNotFoundError:
        return {
            "success": False,
            "message": "Configuration file not found"
        }

    except PermissionError:
        return {
            "success": False,
            "message": "Insufficient permissions to create backup"
        }

    except OSError as error:
        return {
            "success": False,
            "message": f"Backup failed: {error}"
        }

    except ValueError as error:
        return {
            "success": False,
            "message": f"Backup failed: {error}"
        }

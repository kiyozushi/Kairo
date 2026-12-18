import re
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from .niri import get_config_path, validate_config
from tempfile import NamedTemporaryFile
from .backup import create_backup
from . import backup

def get_settings_path() -> Path:
    """Return the default HakuSpace Niri settings path."""
    return Path.home() / ".config" / "niri" / "settings.kdl"

def get_window_gaps() -> int | None:
    """Read custom window gaps, falling back to default settings."""
    for path in (get_custom_config_path(), get_settings_path()):
        try:
            content = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            continue
        except (OSError, UnicodeError):
            return None

        match = re.search(
            r"^[ \t]*gaps[ \t]+(\d+)[ \t]*(?://.*)?$",
            content,
            re.MULTILINE
        )

        if match:
            return int(match.group(1))

    return None

def get_custom_config_path() -> Path:
    """Return the HakuSpace user configuration path."""
    return Path.home() / "hakucfg" / "wm" / "niri-custom.kdl"

def preview_window_gaps(content: str, new_gaps: int) -> str:
    """Generate a configuration preview with updated window gaps."""
    if not 0 <= new_gaps <= 64:
        raise ValueError("Window gaps must be between 0 and 64")

    pattern = r"^([ \t]*gaps[ \t]+)\d+([ \t]*(?://.*)?)$"

    matches = list(re.finditer(pattern, content, re.MULTILINE))

    if len(matches) > 1:
        raise ValueError("Multiple window gaps settings found")

    if len(matches) == 0:
        layout_pattern = r"^([ \t]*)layout[ \t]*\{[ \t]*$"

        layouts = list(re.finditer(
            layout_pattern, content, re.MULTILINE
        ))

        if len(layouts) != 1:
            raise ValueError("Expected exactly one layout block")

        return re.sub(
            layout_pattern,
            rf"\g<0>\n\g<1>    gaps {new_gaps}",
            content,
            count=1,
            flags=re.MULTILINE
        )

    return re.sub(
        pattern,
        rf"\g<1>{new_gaps}\g<2>",
        content,
        flags=re.MULTILINE
    )

def validate_preview(content: str) -> dict[str, bool | str]:
    """Validate proposed changes using a temporary configuration."""
    try:
        with TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            custom = temp_path / "niri-custom.kdl"
            custom.write_text(content, encoding="utf-8")

            original = get_config_path()
            main_content = original.read_text(encoding="utf-8")

            include = 'include optional=true "~/hakucfg/wm/niri-custom.kdl"'

            if main_content.splitlines().count(include) != 1:
                return {
                    "success": False,
                    "message": "Could not identify the custom configuration include"
                }

            for file in original.parent.glob("*.kdl"):
                if file.name not in ("config.kdl", "niri-custom.kdl"):
                    (temp_path / file.name).symlink_to(file)

            updated = "\n".join(
                f'include "{custom}"' if line == include else line
                for line in main_content.splitlines()
            )

            temporary_config = temp_path / "config.kdl"
            temporary_config.write_text(updated, encoding="utf-8")

            result = validate_config(temporary_config)

            return {
                "success": result[0],
                "message": result[1]
            }

    except (OSError, UnicodeError) as error:
        return {
            "success": False,
            "message": f"Preview validation failed: {error}"
        }

def write_config_safely(path: Path, content: str) -> None:
    """Replace configuration contents using an atomic write."""
    target = path.resolve(strict=True)
    permissions = target.stat().st_mode & 0o777

    with NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=target.parent,
        delete=False
    ) as temp_file:
        temporary_path = Path(temp_file.name)

        try:
            temp_file.write(content)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise

    try:
        temporary_path.chmod(permissions)
        os.replace(temporary_path, target)
    finally:
        temporary_path.unlink(missing_ok=True)

def apply_window_gaps(
    original: str,
    new_gaps: int
) -> dict[str, bool | str]:
    """Apply window gaps with validation, backup and rollback."""
    path = get_custom_config_path()

    try:
        target = path.resolve(strict=True)
        current = target.read_text(encoding="utf-8")

        if current != original:
            return {
                "success": False,
                "message": "Configuration changed externally. Reload Kairo."
            }

        updated = preview_window_gaps(original, new_gaps)

        validation = validate_preview(updated)

        if not validation["success"]:
            return validation

        backup_path = create_backup(target)

        if target.read_text(encoding="utf-8") != original:
            return {
                "success": False,
                "message": "Configuration changed during validation."
            }

        write_config_safely(target, updated)

    except (OSError, ValueError, UnicodeError) as error:
        return {
            "success": False,
            "message": f"Unable to apply changes: {error}"
        }

    try:
        validation = validate_config()

        if validation[0]:
            return {
                "success": True,
                "message": "Window gaps applied successfully."
            }

        error_message = validation[1]

    except (OSError, UnicodeError) as error:
        error_message = str(error)

    try:
        if target.read_text(encoding="utf-8") != updated:
            return {
                "success": False,
                "message": f"File changed externally. Backup: {backup_path}"
            }

        previous = backup_path.read_text(encoding="utf-8")
        write_config_safely(target, previous)

        return {
            "success": False,
            "message": f"Changes rolled back: {error_message}"
        }

    except OSError as error:
        return {
            "success": False,
            "message": f"Rollback failed: {error}. Backup: {backup_path}"
        }

if __name__ == "__main__":
    print(f"Settings path: {get_settings_path()}")
    print(f"Window gaps: {get_window_gaps()}")

    original = get_custom_config_path().read_text(encoding="utf-8")

    preview = preview_window_gaps(original, 32)

    result = validate_preview(preview)

    print(f"Valid: {result['success']}")
    print(f"Message: {result['message']}")
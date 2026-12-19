"""Apply one custom shortcut edit using Kairo's existing Niri helpers."""

import kdl

from .appearance import get_custom_config_path, validate_preview, write_config_safely
from .backup import create_backup
from .keybindings import Binding, parse_bindings, preview_keybinding_change, shortcut_in_use
from .niri import get_config_path, validate_config


def failure(message: str) -> dict[str, bool | str]:
    return {"success": False, "message": message}


def apply_keybinding_change(
    original: str, selected: Binding, new_shortcut: str
) -> dict[str, bool | str]:
    """Use the exact custom file text captured when the editor opened."""
    if selected.source != "Custom":
        return failure("Default shortcuts are read-only.")

    try:
        custom = get_custom_config_path()
        target = custom.resolve(strict=True)
        main = get_config_path()
        defaults = main.with_name("keybinds.kdl")
        if not target.is_file() or target.samefile(main) or target.samefile(defaults):
            return failure("Unsafe custom configuration path.")

        # Compare bytes so even newline changes are detected.
        before = original.encode("utf-8")
        if target.read_bytes() != before:
            return failure("Custom configuration changed. Refresh and try again.")

        bindings = parse_bindings(original, "Custom")
        if selected not in bindings:
            return failure("Selected shortcut changed. Refresh and try again.")

        updated = preview_keybinding_change(original, selected.shortcut, new_shortcut)
        default_bytes = defaults.read_bytes()
        bindings.extend(parse_bindings(default_bytes.decode("utf-8"), "Default"))
        if shortcut_in_use(bindings, new_shortcut):
            return failure(f"{new_shortcut} is already assigned.")

        result = validate_preview(updated)
        if not result["success"]:
            return result

        backup = create_backup(target)
        if backup.read_bytes() != before:
            return failure("Backup differs from the original. No changes saved.")

        # Validation and backup can take time. Check again before replacing.
        if (defaults.read_bytes() != default_bytes
                or custom.resolve(strict=True) != target
                or target.read_bytes() != before):
            return failure("Configuration changed during editing. Refresh and try again.")

        write_config_safely(target, updated)
    except (OSError, ValueError, RuntimeError, kdl.ParseError) as error:
        return failure(f"Could not apply shortcut change. {error}")

    try:
        valid, message = validate_config()
    except Exception as error:
        # Once we have written, a validator exception also needs recovery.
        valid, message = False, str(error)

    try:
        if custom.resolve(strict=True) != target or target.read_bytes() != updated.encode("utf-8"):
            return failure(f"File changed externally. Left it untouched. Backup: {backup}")
        if valid:
            return {"success": True, "message": f"Shortcut updated. Backup: {backup}"}

        # Restore the snapshot that we verified against the backup.
        write_config_safely(target, original)
        return failure(f"Changes rolled back. {message}")
    except (OSError, ValueError, RuntimeError) as error:
        return failure(f"Could not verify or restore the file. {error}. Backup: {backup}")

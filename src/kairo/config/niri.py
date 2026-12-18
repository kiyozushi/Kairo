import subprocess
from pathlib import Path

def get_config_path() -> Path:
    """Gets Niri's default configuration path"""
    return Path.home() / ".config" / "niri" / "config.kdl"

def config_exists() -> bool:
    """Confirms the config does exist"""
    return get_config_path().is_file()

def config_is_symlink() -> bool:
    """Checks whether the config is a symbolic link"""
    return get_config_path().is_symlink()

def get_resolved_config_path() -> Path:
    """Returns the config path after resolving the symlink"""
    return get_config_path().resolve()

def config_is_self_referencing() -> bool:
    """Check whether the configuration symlink points to itself."""
    config = get_config_path()

    if not config.is_symlink():
        return False

    target = config.parent / config.readlink()

    return target == config

def get_config_status() -> str:
    """Distinguish between configuration states."""
    if not config_exists() and not config_is_symlink():
        return "Missing"
    elif config_is_self_referencing():
        return "Self Referencing Symlink"
    elif config_is_symlink() and not config_exists():
        return "Broken Symlink"
    elif config_is_symlink() and config_exists():
        return "Symlink"
    else:
        return "Regular File"

def validate_config(config_path: Path | None = None) -> tuple[bool, str]:
    """Validate the Niri configuration and return the result."""
    if config_path is None:
        config_path = get_config_path()
    try:
        result = subprocess.run(
            ["niri", "validate", "-c", str(config_path)],
            capture_output=True,
            text=True,
            timeout=10,
        )

        if result.returncode == 0:
            return True, "Configuration is valid"

        return False, result.stderr.strip() or "Validation failed"

    except FileNotFoundError:
        return False, "Niri is not installed"

    except subprocess.TimeoutExpired:
        return False, "Configuration validation timed out"

if __name__ == "__main__":
    print(f"Config path: {get_config_path()}")
    print(f"Config exists: {config_exists()}")
    print(f"Symlink exists: {config_is_symlink()}")
    print(f"Post resolving: {get_resolved_config_path()}")
    print(f"Config state: {get_config_status()}")

    valid, message = validate_config()

    print(f"Valid: {valid}")
    print(f"Message: {message}")
from src.kairo.config.keybindings import (
    Binding,
    parse_bindings,
    find_conflicts,
)

from src.kairo.config import keybindings


def test_parse_simple_binding():
    """Check that a basic keybinding is parsed correctly."""
    content = """
    binds {
        Mod+C { close-window; }
    }
    """

    bindings = parse_bindings(content, "Default")

    assert len(bindings) == 1
    assert bindings[0].shortcut == "Mod+C"
    assert bindings[0].action == "close-window"
    assert bindings[0].title == ""
    assert bindings[0].source == "Default"

def test_parse_titled_binding():
    """Check that a multiline keybinding retains its title."""
    content = """
    binds {
        Mod+Grave repeat=false hotkey-overlay-title="Toggle GD Recording" {
            spawn "fish" "-c" "gd-record";
        }
    }
    """

    bindings = parse_bindings(content, "Custom")

    assert len(bindings) == 1
    assert bindings[0].shortcut == "Mod+Grave"
    assert bindings[0].title == "Toggle GD Recording"
    assert "gd-record" in bindings[0].action
    assert bindings[0].source == "Custom"

def test_ignore_unrelated_blocks():
    """Check that non-keybinding configuration is ignored."""
    content = """
    layout {
        gaps 16
    }

    binds {
        Alt+Tab { toggle-overview; }
    }
    """

    bindings = parse_bindings(content, "Custom")

    assert len(bindings) == 1
    assert bindings[0].shortcut == "Alt+Tab"
    assert bindings[0].action == "toggle-overview"

def test_load_bindings(tmp_path, monkeypatch):
    """Check that default and custom bindings are loaded."""
    config = tmp_path / "config.kdl"
    default = tmp_path / "keybinds.kdl"
    custom = tmp_path / "custom.kdl"

    default.write_text(
        "binds {\n    Mod+C { close-window; }\n}",
        encoding="utf-8"
    )

    custom.write_text(
        "binds {\n    Alt+Tab { toggle-overview; }\n}",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        keybindings, "get_config_path", lambda: config
    )

    monkeypatch.setattr(
        keybindings, "get_custom_config_path", lambda: custom
    )

    bindings, warnings = keybindings.load_bindings()

    assert len(bindings) == 2
    assert bindings[0].source == "Default"
    assert bindings[1].source == "Custom"
    assert bindings[0].shortcut == "Mod+C"
    assert bindings[1].shortcut == "Alt+Tab"
    assert warnings == []

def test_missing_custom_bindings(tmp_path, monkeypatch):
    """Check that missing custom bindings preserve defaults."""
    config = tmp_path / "config.kdl"
    default = tmp_path / "keybinds.kdl"
    custom = tmp_path / "missing.kdl"

    default.write_text(
        "binds {\n    Mod+C { close-window; }\n}",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        keybindings, "get_config_path", lambda: config
    )

    monkeypatch.setattr(
        keybindings, "get_custom_config_path", lambda: custom
    )

    bindings, warnings = keybindings.load_bindings()

    assert len(bindings) == 1
    assert bindings[0].shortcut == "Mod+C"
    assert len(warnings) == 1
    assert "missing.kdl" in warnings[0]

def test_invalid_custom_bindings(tmp_path, monkeypatch):
    """Check that invalid custom KDL preserves defaults."""
    config = tmp_path / "config.kdl"
    default = tmp_path / "keybinds.kdl"
    custom = tmp_path / "custom.kdl"

    default.write_text(
        "binds {\n    Mod+C { close-window; }\n}",
        encoding="utf-8"
    )

    custom.write_text(
        "binds {",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        keybindings, "get_config_path", lambda: config
    )

    monkeypatch.setattr(
        keybindings, "get_custom_config_path", lambda: custom
    )

    bindings, warnings = keybindings.load_bindings()

    assert len(bindings) == 1
    assert bindings[0].shortcut == "Mod+C"
    assert len(warnings) == 1
    assert "custom.kdl" in warnings[0]
    
def test_invalid_custom_bindings(tmp_path, monkeypatch):
    """Check that invalid custom KDL preserves defaults."""
    config = tmp_path / "config.kdl"
    default = tmp_path / "keybinds.kdl"
    custom = tmp_path / "custom.kdl"

    default.write_text(
        "binds {\n    Mod+C { close-window; }\n}",
        encoding="utf-8"
    )

    custom.write_text(
        "binds {",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        keybindings, "get_config_path", lambda: config
    )

    monkeypatch.setattr(
        keybindings, "get_custom_config_path", lambda: custom
    )

    bindings, warnings = keybindings.load_bindings()

    assert len(bindings) == 1
    assert bindings[0].shortcut == "Mod+C"
    assert len(warnings) == 1
    assert "custom.kdl" in warnings[0]

def test_duplicate_shortcuts():
    """Checks that duplicate shortcuts are detected"""
    bindings = [
        Binding("Mod+Grave", "navigation", "", "Default"),
        Binding("Mod+Grave", "record", "", "Custom")
    ]

    conflicts = find_conflicts(bindings)

    assert conflicts == {"mod+grave"}

def test_no_conflicts():
    """Checks that unique sortcuts produce no conflicts"""
    bindings = [
        Binding("Mod+C", "close-window", "", "Default"),
        Binding("Mod+R", "launcher", "", "Custom")
    ]

    conflicts = find_conflicts(bindings)

    assert conflicts == set()

def test_case_insensitive_conflicts():
    """Checks that capitilisation doesn't hide conflicts"""
    bindings = [
        Binding("Mod+R", "launcher", "", "Default"),
        Binding("mod+r", "browser", "", "Custom")
    ]

    conflicts = find_conflicts(bindings)

    assert conflicts == {"mod+r"}

def test_repeated_conflicts():
    """Checks that repeated conflicts are counted once"""
    bindings = [
        Binding("Mod+R", "launcher", "", "Default"),
        Binding("Mod+R", "browser", "", "Custom"),
        Binding("Mod+R", "terminal", "", "Custom"),
    ]

    conflicts = find_conflicts(bindings)

    assert len(conflicts) == 1
    assert "mod+r" in conflicts
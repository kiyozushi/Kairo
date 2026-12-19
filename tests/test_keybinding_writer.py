import pytest

from src.kairo.config import keybinding_writer as writer


@pytest.fixture
def setup_files(tmp_path, monkeypatch):
    # All configuration paths and backups live in this temporary home.
    monkeypatch.setenv("HOME", str(tmp_path))
    main = writer.get_config_path()
    custom = writer.get_custom_config_path()
    main.parent.mkdir(parents=True)
    custom.parent.mkdir(parents=True)
    main.write_text('include optional=true "~/hakucfg/wm/niri-custom.kdl"\n')
    defaults = main.with_name("keybinds.kdl")
    defaults.write_text('binds {\n Mod+R { quit; }\n Mod+Shift+A { close-window; }\n}\n')
    original = '// Mod+R\r\nbinds {\r\n Mod+R repeat=false { spawn "kitty"; }\r\n}\r\n'
    custom.write_bytes(original.encode())
    selected = writer.parse_bindings(original, "Custom")[0]
    monkeypatch.setattr(writer, "validate_preview", lambda text: {"success": True, "message": "OK"})
    monkeypatch.setattr(writer, "validate_config", lambda: (True, "OK"))
    return custom, defaults, original, selected


def test_edit_existing_conflict_and_keep_backup(setup_files, tmp_path):
    custom, defaults, original, selected = setup_files
    initial = defaults.read_bytes()
    real = custom.rename(custom.with_name("actual.kdl"))
    custom.symlink_to(real)
    result = writer.apply_keybinding_change(original, selected, "Mod+X")
    assert result["success"], result
    assert custom.is_symlink()
    assert real.read_bytes() == original.replace("Mod+R repeat", "Mod+X repeat").encode()
    assert defaults.read_bytes() == initial
    backup, = (tmp_path / ".local/share/kairo/backups").glob("*.kdl")
    assert backup.read_bytes() == original.encode()


@pytest.mark.parametrize("case", ["default", "occupied", "stale", "broken", "alias"])
def test_reject_before_writing(setup_files, case):
    custom, defaults, original, selected = setup_files
    new = "Mod+X"
    if case == "default":
        selected = writer.parse_bindings(defaults.read_text(), "Default")[0]
    elif case == "occupied":
        new = "Shift+Mod+A"
    elif case == "stale":
        custom.write_text("// newer content")
    elif case == "broken":
        defaults.write_text("binds {")
    elif case == "alias":
        defaults.write_bytes(original.encode())
        custom.unlink()
        custom.symlink_to(defaults)
    before = custom.read_bytes()
    assert not writer.apply_keybinding_change(original, selected, new)["success"]
    assert custom.read_bytes() == before


@pytest.mark.parametrize("case", ["preview", "backup", "external"])
def test_abort_before_replacement(setup_files, monkeypatch, case):
    custom, _, original, selected = setup_files

    def preview(text):
        if case == "external":
            custom.write_text("// edited elsewhere")
        return {"success": case != "preview", "message": "Test"}

    def fail_backup(path):
        raise PermissionError("Backup denied")

    monkeypatch.setattr(writer, "validate_preview", preview)
    if case == "backup":
        monkeypatch.setattr(writer, "create_backup", fail_backup)
    monkeypatch.setattr(writer, "write_config_safely", lambda *args: pytest.fail("Unexpected write"))
    assert not writer.apply_keybinding_change(original, selected, "Mod+X")["success"]
    assert custom.read_bytes() == (b"// edited elsewhere" if case == "external" else original.encode())


@pytest.mark.parametrize("case", ["invalid", "exception", "external"])
def test_failed_validation(setup_files, monkeypatch, case):
    custom, _, original, selected = setup_files
    seen = []

    def validate():
        seen.append(custom.read_bytes())
        if case == "external":
            custom.write_text("// newer edit")
        if case == "exception":
            raise OSError("Validation interrupted")
        return False, "Invalid"

    monkeypatch.setattr(writer, "validate_config", validate)
    result = writer.apply_keybinding_change(original, selected, "Mod+X")
    assert not result["success"]
    assert seen == [original.replace("Mod+R repeat", "Mod+X repeat").encode()]
    assert custom.read_bytes() == (b"// newer edit" if case == "external" else original.encode())


def test_preview_uses_temporary_include(setup_files, monkeypatch):
    from src.kairo.config import appearance

    custom, defaults, original, selected = setup_files
    expected = original.replace("Mod+R repeat", "Mod+X repeat").encode()
    inspected = []

    def inspect_preview(path):
        temp = path.parent / "niri-custom.kdl"
        inspected.append((path.read_text(), temp.read_bytes()))
        assert path != writer.get_config_path()
        assert path.read_text() == f'include "{temp}"'
        assert (path.parent / defaults.name).samefile(defaults)
        assert custom.read_bytes() == original.encode()
        return True, "OK"

    monkeypatch.setattr(writer, "validate_preview", appearance.validate_preview)
    monkeypatch.setattr(appearance, "validate_config", inspect_preview)
    result = writer.apply_keybinding_change(original, selected, "Mod+X")
    assert result["success"], result
    assert len(inspected) == 1
    assert inspected[0][1] == expected
    assert custom.read_bytes() == expected


def test_real_niri_in_temporary_home(tmp_path, monkeypatch):
    """Use the installed Niri validator without touching the live Niri files."""
    import shutil
    if not shutil.which("niri"):
        pytest.skip("Niri executable unavailable")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / ".config"))
    monkeypatch.delenv("NIRI_SOCKET", raising=False)
    main = writer.get_config_path()
    custom = writer.get_custom_config_path()
    main.parent.mkdir(parents=True)
    custom.parent.mkdir(parents=True)
    main.write_text('include "keybinds.kdl"\ninclude optional=true "~/hakucfg/wm/niri-custom.kdl"\n')
    main.with_name("keybinds.kdl").write_text('binds {\n Mod+C { close-window; }\n}\n')
    original = 'binds {\n Mod+R { spawn "kitty"; }\n}\n'
    custom.write_text(original)
    selected = writer.parse_bindings(original, "Custom")[0]
    invalid = writer.apply_keybinding_change(original, selected, "Mod+NoSuchKairoKey123")
    assert not invalid["success"]
    assert custom.read_text() == original
    result = writer.apply_keybinding_change(original, selected, "Mod+X")
    assert result["success"], result["message"]
    assert custom.read_text() == original.replace("Mod+R", "Mod+X")

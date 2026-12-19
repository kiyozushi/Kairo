from dataclasses import dataclass

import kdl
import re

from .appearance import get_custom_config_path
from .niri import get_config_path


@dataclass(frozen=True)
class Binding:
    """Represent a single Niri keybinding"""

    shortcut: str
    action: str
    title: str
    source: str

def parse_bindings(content: str, source: str) -> list[Binding]:
    """Extract keybindings from Niri configuration content"""
    bindings = []

    for block in kdl.parse(content).nodes:
        if block.name != "binds":
            continue

        for node in block.nodes:
            action = "; ".join(
                str(child).strip() for child in node.nodes
            )

            title = node.props.get("hotkey-overlay-title")

            bindings.append(
                Binding(
                    shortcut=node.name,
                    action=action,
                    title=str(title or ""),
                    source=source,
                )
            )

    return bindings

def load_bindings() -> tuple[list[Binding], list[str]:]:
    """Loads the default and custom Niri keybindings"""
    paths = {
        "Default": get_config_path().with_name("keybinds.kdl"),
        "Custom": get_custom_config_path(),
    }

    bindings = []
    warnings = []

    for source, path in paths.items():
        try:
            content = path.read_text(encoding="utf-8")
            bindings.extend(parse_bindings(content, source))

        except (OSError, UnicodeError, kdl.ParseError) as error:
            warnings.append(f"{path.name} - {error}")

    return bindings, warnings

def normalise_shortcut(shortcut: str) -> str:
    """Normalise modifier order and capitalisation."""
    parts = shortcut.casefold().split("+")

    modifiers = sorted(parts[:-1])
    key = parts[-1]

    return "+".join(modifiers + [key])

def find_conflicts(bindings: list[Binding]) -> set[str]:
    """Identify shortcuts that appear more than once"""
    seen = set()
    conflicts = set()

    for binding in bindings:
        shortcut = normalise_shortcut(binding.shortcut)

        if shortcut in seen:
            conflicts.add(shortcut)

        seen.add(shortcut)

    return conflicts

def preview_keybinding_change(
    content: str,
    old_shortcut: str,
    new_shortcut: str,
) -> str:
    """Preview a shortcut change without modifying any files."""

    if not old_shortcut.strip() or not re.fullmatch(
        r"[A-Za-z0-9_]+(?:\+[A-Za-z0-9_]+)*",
        new_shortcut,
    ):
        raise ValueError("Invalid shortcut format")

    expected = kdl.parse(content)
    matches = []

    for block in expected.nodes:
        if block.name == "binds":
            for node in block.nodes:
                if node.name.casefold() == old_shortcut.casefold():
                    matches.append(node)

    if len(matches) != 1:
        raise ValueError("Expected exactly one matching binding")

    target = matches[0]
    original = target.name

    if normalise_shortcut(original) == normalise_shortcut(new_shortcut):
        raise ValueError("Shortcut is unchanged")

    target.name = new_shortcut

    for match in re.finditer(re.escape(original), content):
        preview = (
            content[:match.start()]
            + new_shortcut
            + content[match.end():]
        )

        try:
            if kdl.parse(preview).nodes == expected.nodes:
                return preview
        except kdl.ParseError:
            continue

    raise ValueError("Could not safely locate the shortcut")

def shortcut_in_use(
    bindings: list[Binding],
    new_shortcut: str,
) -> bool:
    """Check whether a shortcut is already assigned."""
    target = normalise_shortcut(new_shortcut)

    for binding in bindings:
        if normalise_shortcut(binding.shortcut) == target:
            return True

    return False

if __name__ == "__main__":
    bindings, warnings = load_bindings()

    for binding in bindings:
        print(f"[{binding.source} {binding.shortcut} → {binding.action}]")

    print(f"\nTotal bindings: {len(bindings)}")

    conflicts = find_conflicts(bindings)

    print(f"\nPotential conflicts: {len(conflicts)}")

    for shortcut in sorted(conflicts):
        print(f"Conflict: {shortcut}")

    for warning in warnings:
        print(f"Warnings: {warning}")

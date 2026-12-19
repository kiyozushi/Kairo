from dataclasses import dataclass

import kdl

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

def find_conflicts(bindings: list[Binding]) -> set[str]:
    """Identify shortcuts that appear more than once"""
    seen = set()
    conflicts = set()

    for binding in bindings:
        shortcut = binding.shortcut.casefold()

        if shortcut in seen:
            conflicts.add(shortcut)

        seen.add(shortcut)

    return conflicts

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
# Kairo
[![Kairo Tests](https://github.com/kiyozushi/Kairo/actions/workflows/tests.yml/badge.svg)](https://github.com/kiyozushi/Kairo/actions/workflows/tests.yml)

[![Discord](https://img.shields.io/badge/Discord-Join%20Kairo-CBA6F7?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/Qm77hy325p)

A Linux desktop configuration manager built with Python and PySide6, initially targeting the Niri Wayland compositor.

## Community

Join the official Kairo Discord community to:

- Follow development updates and releases
- Get help and report bugs
- Suggest new features
- Share your Linux desktop setups
- Connect with other Linux enthusiasts

[Join the Kairo Discord](https://discord.gg/Qm77hy325p)
## About

I started developing Kairo after spending hours manually configuring
my own Linux desktop through configuration files and terminal commands.

My goal is to create a graphical application that makes desktop
customisation more accessible while retaining the flexibility of
manual configuration.

Kairo is currently in early development.

## Keybindings in v0.6.0

Open **Keybindings** to search by shortcut, title or action. Use **Conflicts Only** to find potential duplicates. Select a custom row, choose **Edit Shortcut**, enter the new combination and review the diff before clicking **Apply Changes**.

Editing targets the HakuSpace Niri layout. Default shortcuts in `~/.config/niri/keybinds.kdl` are read-only. Kairo edits `~/hakucfg/wm/niri-custom.kdl` and expects this line in `~/.config/niri/config.kdl`:

```kdl
include optional=true "~/hakucfg/wm/niri-custom.kdl"
```

Kairo uses `niri validate` before and after saving. It backs up the custom file in `~/.local/share/kairo/backups/` and attempts rollback if the final check fails. If another program has changed the file, inspect the backup before restoring it.

## Current Features

- Custom Midnight Purple interface
- Sidebar navigation
- Dynamic page switching
- Active navigation highlighting
- External QSS stylesheet support

## Roadmap
V
- [x] Core application interface
- [x] Functional navigation
- [x] System information dashboard
- [x] Niri configuration detection
- [x] Configuration validation
- [x] Window gaps configuration
- [x] Automatic backups and rollback
- [ ] Additional appearance controls
- [x] Keybinding editor
- [ ] Input and display management
- [ ] Desktop configuration profiles
- [ ] **v1.0.0** — Selectable Kairo themes with optional matching desktop wallpapers
- [ ] AI-assisted configuration

## Technologies

| Technology | Purpose |
|------------|---------|
| Python | Application logic |
| PySide6 | Graphical user interface |
| kdl-py | Niri configuration parsing |
| QSS | Interface styling |
| Git | Version control |

## Installation

Clone the repository:

```bash
git clone https://github.com/kiyozushi/Kairo.git
cd Kairo
```

Create a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

Launch Kairo:

```bash
.venv/bin/python src/kairo/main.py
```

## Development Environment

- EndeavourOS
- Niri (Wayland)
- Python 3.14
- PySide6 6.12.1
- Visual Studio Code

## Future AI Integration

I plan to explore natural language configuration using local language
models, allowing users to describe desktop changes in plain English.

Proposed changes would be validated and presented for approval before
modifying configuration files.

## Author

[kiyozushi](https://github.com/kiyozushi)

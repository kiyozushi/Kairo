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

## Current Features

- Custom Midnight Purple interface
- Sidebar navigation
- Dynamic page switching
- Active navigation highlighting
- External QSS stylesheet support

## Roadmap

- [x] Core application interface
- [x] Functional navigation
- [x] System information dashboard
- [x] Niri configuration detection
- [x] Configuration validation
- [x] Window gaps configuration
- [x] Automatic backups and rollback
- [ ] Additional appearance controls
- [ ] Keybinding editor
- [ ] Input and display management
- [ ] Desktop configuration profiles
- [ ] **v1.0.0** — Selectable Kairo themes with optional matching desktop wallpapers
- [ ] AI-assisted configuration

## Technologies

| Technology | Purpose |
|------------|---------|
| Python | Application logic |
| PySide6 | Graphical user interface |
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

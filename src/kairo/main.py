import sys

from pathlib import Path
from PySide6.QtCore import QThread, Signal


from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QStackedWidget,
    QGridLayout,
    QScrollArea,
)

from core.system_info import (
    get_username,
    get_hostname,
    get_kernel_version,
    get_architecture,
    get_os_name,
    get_wm,
    get_session_type,
    get_python_version,
)

from config.niri import (
    get_config_path,
    get_config_status,
    get_resolved_config_path,
    validate_config,
)

class ValidationWorker(QThread):
    """Run configuration validation in a background thread."""

    result = Signal(bool, str)

    def run(self):
        try:
            valid, message = validate_config()
            self.result.emit(valid, message)
        except Exception as error:
            self.result.emit(False, str(error))

class KairoWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Kairo")
        self.resize(1100, 700)
        self.setMinimumSize(800, 500)
        
        self.load_theme()

        self.setup_ui()

    def load_theme(self):
        theme_path = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "themes"
            / "midnight.qss"
            )

        self.setStyleSheet(theme_path.read_text(encoding="utf-8"))

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 24, 16, 24)
        sidebar_layout.setSpacing(6)
        
        logo = QLabel("Kairo")
        logo.setObjectName("logo")
        sidebar_layout.addWidget(logo)
        sidebar_layout.addSpacing(20)
#

        self.pages = QStackedWidget()

        navigation_items = [
            "Dashboard",
            "Appearance",
            "Keybindings",
            "Input",
            "Displays",
            "Animations",
            "Settings",
        ]

        for index, item in enumerate(navigation_items):
            button = QPushButton(item)
            button.setCheckable(True)
            button.setAutoExclusive(True)

            if index == 0:
                button.setChecked(True)

            button.clicked.connect(
                lambda checked, i=index: self.pages.setCurrentIndex(i)
            )

            sidebar_layout.addWidget(button)

            page = QWidget()
            page_layout = QVBoxLayout(page)
            page_layout.setContentsMargins(32, 32, 32, 32)

            title = QLabel(item)
            title.setObjectName("page_title")

            page_layout.addWidget(title)

            if item == "Dashboard":
                self.setup_dashboard(page_layout)

            page_layout.addStretch()

            if item == "Dashboard":
                scroll_area = QScrollArea()
                scroll_area.setWidgetResizable(True)
                scroll_area.setObjectName("dashboard_scroll")
                scroll_area.setWidget(page)

                self.pages.addWidget(scroll_area)
            else:
                self.pages.addWidget(page)

        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages)

    def setup_dashboard(self, layout):
        """Place the system information on the dashboard"""
        welcome = QLabel(f"Welcome back, {get_username()}!")
        welcome.setObjectName("welcome")

        layout.addWidget(welcome)

        system_info = {
            "Hostname": get_hostname(),
            "Operating System": get_os_name(),
            "Kernel": get_kernel_version(),
            "Architecture": get_architecture(),
            "Window Manager": f"{get_wm()} ({get_session_type()})",
            "Python": f"{get_python_version()}"
        }

        grid = QGridLayout()
        grid.setSpacing(16)

        for index, (name, value) in enumerate(system_info.items()):
            card = self.create_info_card(name, value)

            row = index // 2
            column = index % 2

            grid.addWidget(card, row, column)

        layout.addLayout(grid)
        self.setup_config_section(layout)

    def create_info_card(self, name, value):
        """Creates a reusable system info card"""
        card = QFrame()
        card.setObjectName("info_card")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(8)

        title = QLabel(name)
        title.setObjectName("card_name")

        content = QLabel(value)
        content.setObjectName("card_value")
        content.setWordWrap(True)

        card_layout.addWidget(title)
        card_layout.addWidget(content)

        return card

    def setup_config_section(self, layout):
        """Displays the current Niri config info"""
        config_status = get_config_status()

        heading = QLabel("Configuration")
        heading.setObjectName("section_title")

        layout.addSpacing(24)
        layout.addWidget(heading)

        status = self.create_info_card(
            "Configuration Status",
            config_status
        )
        status.setProperty("configStatus", config_status)

        config_path = self.create_info_card(
            "Configuration Path",
            str(get_config_path())
        )

        layout.addWidget(status)
        layout.addWidget(config_path)

        if config_status in ("Symlink", "Regular File"):
            resolved_path = self.create_info_card(
                "Resolved Path",
                str(get_resolved_config_path())
            )
            layout.addWidget(resolved_path)

        self.validate_button = QPushButton("Validate Configuration")
        self.validate_button.setObjectName("validate_button")
        self.validate_button.clicked.connect(self.run_validation)

        self.validation_result = QLabel("Awaiting validation")
        self.validation_result.setWordWrap(True)

        layout.addSpacing(16)
        layout.addWidget(self.validate_button)
        layout.addWidget(self.validation_result)

    def run_validation(self):
        """Start configuration validation."""
        self.validate_button.setEnabled(False)
        self.validation_result.setText("Validating...")

        self.worker = ValidationWorker(self)
        self.worker.result.connect(self.display_validation_result)
        self.worker.finished.connect(self.validation_finished)
        self.worker.start()

    def display_validation_result(self, valid, message):
        """Display the configuration validation result."""
        self.validation_result.setText(message)

        if valid:
            self.validation_result.setStyleSheet("color: #4ADE80;")
        else:
            self.validation_result.setStyleSheet("color: #F87171;")

    def validation_finished(self):
        """Re-enable validation after the worker finishes."""
        self.validate_button.setEnabled(True)
        self.worker.deleteLater()
        self.worker = None

    def closeEvent(self, event):
        """Prevent closing while validation is running."""
        if getattr(self, "worker", None) is not None:
            event.ignore()
            return

        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)

    main_window = KairoWindow()
    main_window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()

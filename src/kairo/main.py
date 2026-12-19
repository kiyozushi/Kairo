import sys

from pathlib import Path
from PySide6.QtCore import QThread, Signal, Qt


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
    QSlider,
    QPlainTextEdit,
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

from config.appearance import (
    get_window_gaps,
    get_custom_config_path,
    preview_window_gaps,
    apply_window_gaps,
)

from keybindings_page import KeybindingsPage

class ValidationWorker(QThread):
    """Run configuration validation in a background thread."""

    result = Signal(bool, str)

    def run(self):
        try:
            valid, message = validate_config()
            self.result.emit(valid, message)
        except Exception as error:
            self.result.emit(False, str(error))

class ApplyWorker(QThread):
    """Apply appearance changes in a background thread."""

    result = Signal(bool, str)

    def __init__(self, original, gaps):
        super().__init__()
        self.original = original
        self.gaps = gaps

    def run(self):
        try:
            outcome = apply_window_gaps(self.original, self.gaps)

            self.result.emit(
                outcome["success"],
                outcome["message"]
            )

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
            elif item == "Appearance":
                self.setup_appearance(page_layout)
            elif item == "Keybindings":
                page_layout.addWidget(KeybindingsPage(), 1)

            if item != "Keybindings":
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

    def setup_appearance(self, layout):
        """Create the desktop appearance controls."""
        current_gaps = get_window_gaps()
        self.original_gaps = current_gaps
        heading = QLabel("Window Layout")
        heading.setObjectName("section_title")

        layout.addWidget(heading)

        gaps_card = QFrame()
        gaps_card.setObjectName("info_card")

        gaps_layout = QVBoxLayout(gaps_card)
        gaps_layout.setContentsMargins(20, 20, 20, 20)
        gaps_layout.setSpacing(12)

        self.gaps_label = QLabel()
        self.gaps_label.setObjectName("card_value")

        self.gaps_slider = QSlider(Qt.Orientation.Horizontal)
        self.gaps_slider.setRange(0, 64)

        if current_gaps is not None:
            self.gaps_slider.setMaximum(max(64, current_gaps))
            self.gaps_slider.setValue(current_gaps)
            self.update_gaps_label(current_gaps)
        else:
            self.gaps_label.setText("Window Gaps: Unknown")
            self.gaps_slider.setEnabled(False)

        self.gaps_slider.valueChanged.connect(self.update_gaps_label)

        gaps_layout.addWidget(self.gaps_label)
        gaps_layout.addWidget(self.gaps_slider)

        layout.addWidget(gaps_card)

        preview_heading = QLabel("Configuration Preview")
        preview_heading.setObjectName("section_title")

        self.config_preview = QPlainTextEdit()
        self.config_preview.setReadOnly(True)
        self.config_preview.setObjectName("config_preview")
        self.config_preview.setMaximumHeight(180)

        layout.addSpacing(16)
        layout.addWidget(preview_heading)
        layout.addWidget(self.config_preview)

        self.apply_button = QPushButton("Apply Changes")
        self.apply_button.setObjectName("apply_button")
        self.apply_button.setEnabled(False)
        self.apply_button.clicked.connect(self.run_apply)
        layout.addWidget(self.apply_button)

        self.apply_status = QLabel()
        self.apply_status.setWordWrap(True)
        layout.addWidget(self.apply_status)

        self.apply_worker = None

        layout.addWidget(self.apply_button)

        try:
            self.original_config = get_custom_config_path().read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            self.original_config = None
            self.config_preview.setPlainText(
                "Unable to read configuration."
            )
            self.gaps_slider.setEnabled(False)
            return

        self.gaps_slider.valueChanged.connect(self.update_preview)

        if current_gaps is not None:
            self.update_preview(current_gaps)

    def run_apply(self):
        """Start applying appearance changes."""
        if self.apply_worker is not None:
            return

        if self.original_config is None:
            return
        self.apply_button.setEnabled(False)
        self.gaps_slider.setEnabled(False)
        self.apply_status.setText("Applying changes...")

        self.apply_worker = ApplyWorker(
            self.original_config,
            self.gaps_slider.value()
        )

        self.apply_worker.result.connect(self.display_apply_result)
        self.apply_worker.finished.connect(self.apply_finished)
        self.apply_worker.start()

    def display_apply_result(self, success, message):
        """Display the result of applying changes."""
        self.apply_status.setText(message)

        if success:
            self.apply_status.setStyleSheet("color: #a6e3a1;")
            self.original_gaps = self.gaps_slider.value()
            self.original_config = self.config_preview.toPlainText()
        else:
            self.apply_status.setStyleSheet("color: #f38ba8;")

    def apply_finished(self):
        """Restore controls after applying changes."""
        self.gaps_slider.setEnabled(True)

        self.apply_button.setEnabled(
            self.gaps_slider.value() != self.original_gaps
        )

        self.apply_worker.deleteLater()
        self.apply_worker = None

    def update_gaps_label(self, value: int) -> None:
        """Update the displayed window gap value"""
        self.gaps_label.setText(f"Window Gaps: {value}px")

    def update_preview(self, value: int) -> None:
        """Generate a preview of the proposed configuration"""
        if self.original_config is None:
            return

        try:
            updated_config = preview_window_gaps(
                self.original_config,
                value
            )

            self.config_preview.setPlainText(updated_config)
            self.apply_button.setEnabled(value != self.original_gaps)

        except ValueError as error:
            self.config_preview.setPlainText(str(error))
            self.apply_button.setEnabled(False)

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

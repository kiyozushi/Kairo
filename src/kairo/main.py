import sys
from pathlib import Path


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
        sidebar_layout.setSpacing(0)

        logo = QLabel("Kairo")
        logo.setObjectName("logo")
        sidebar_layout.addWidget(logo)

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

def main():
    app = QApplication(sys.argv)

    main_window = KairoWindow()
    main_window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()

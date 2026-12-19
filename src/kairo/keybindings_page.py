from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QBrush
from shortcut_editor import install_editor

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QComboBox,
    QPushButton,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)

from config.keybindings import (
    load_bindings,
    find_conflicts,
    normalise_shortcut,
)

class KeybindingsPage(QWidget):
    """Display and search Niri keybinds"""

    def __init__(self):
        super().__init__()

        self.setObjectName("bindings")

        self.bindings = []
        self.conflicts = set()

        self.setup_ui()

    def setup_ui(self):
        """Create the keybindings interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(14)

        controls = QHBoxLayout()

        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "Search shortcuts, titles or actions..."
        )
        self.search.setClearButtonEnabled(True)

        controls.addWidget(self.search, 1)

        self.source_filter = QComboBox()
        self.source_filter.addItems([
            "All",
            "Default",
            "Custom",
            "Conflicts Only",
        ])

        controls.addWidget(self.source_filter)

        self.refresh_button = QPushButton("Refresh")

        controls.addWidget(self.refresh_button)

        layout.addLayout(controls)

        self.warning_label = QLabel()
        self.warning_label.setObjectName("binding_warning")
        self.warning_label.setWordWrap(True)
        self.warning_label.setTextFormat(Qt.PlainText)
        self.warning_label.hide()

        layout.addWidget(self.warning_label)

        self.table = QTableWidget(0, 3)

        self.table.setHorizontalHeaderLabels([
            "Shortcut",
            "Action",
            "Source",
        ])

        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().hide()
        self.table.setWordWrap(False)

        header = self.table.horizontalHeader()

        header.setDefaultAlignment(
            Qt.AlignLeft | Qt.AlignVCenter
        )

        header.setSectionResizeMode(
            0, QHeaderView.ResizeToContents
        )

        header.setSectionResizeMode(
            1, QHeaderView.Stretch
        )

        header.setSectionResizeMode(
            2, QHeaderView.ResizeToContents
        )

        layout.addWidget(self.table, 1)

        self.status_label = QLabel()
        self.status_label.setObjectName("binding_status")

        layout.addWidget(self.status_label)
        self.refresh_button.clicked.connect(
            self.refresh_page
        )

        self.search.textChanged.connect(
            self.filter_bindings
        )

        self.source_filter.currentTextChanged.connect(
            self.filter_bindings
        )

        install_editor(self, controls)
        self.reload_bindings()

    def reload_bindings(self):
        """Load keybindings and populate the table."""
        self.bindings, warnings = load_bindings()
        self.conflicts = find_conflicts(self.bindings)

        self.warning_label.setText("\n".join(warnings))
        self.warning_label.setVisible(bool(warnings))

        self.table.setRowCount(len(self.bindings))

        for row, binding in enumerate(self.bindings):
            if binding.title:
                action = f"{binding.title}\n{binding.action}"
                self.table.setRowHeight(row, 62)
            else:
                action = binding.action
                self.table.setRowHeight(row, 46)

            values = (
                binding.shortcut,
                action,
                binding.source,
            )

            is_conflict = (
                normalise_shortcut(binding.shortcut) in self.conflicts
            )

            for column, value in enumerate(values):
                item = QTableWidgetItem(value)

                if is_conflict:
                    if column == 0:
                        item.setText(f"⚠ {value}")
                    item.setForeground(
                        QBrush(QColor("#FBBF79"))
                    )

                    item.setBackground(
                        QBrush(QColor("#382B25"))
                    )

                    item.setToolTip(
                        f"⚠ Potential keybinding conflict\n"
                        f"{binding.shortcut} is assigned multiple times."
                        f"\n\n{value}"
                    )
                else:
                    item.setToolTip(value)

                self.table.setItem(row, column, item)

        self.filter_bindings()

        self.refresh_button.setText("Refreshed ✓")

        QTimer.singleShot(
            1500,
            lambda: self.refresh_button.setText("Refresh")
        )

    def filter_bindings(self):
        """Filter keybindings by search text and source."""
        query = self.search.text().strip().casefold()
        source = self.source_filter.currentText()

        visible_count = 0

        for row, binding in enumerate(self.bindings):
            searchable = " ".join((
                binding.shortcut,
                binding.title,
                binding.action,
            )).casefold()

            matches_search = all(
                word in searchable
                for word in query.split()
            )

            if source == "Conflicts Only":
                matches_source = (
                    normalise_shortcut(binding.shortcut) in self.conflicts
                )
            else:
                matches_source = (
                    source == "All" or binding.source == source
                )
            visible = matches_search and matches_source

            self.table.setRowHidden(row, not visible)

            if visible:
                visible_count += 1

        conflict_count = len(self.conflicts)

        self.status_label.setText(
            f"{visible_count} of {len(self.bindings)} "
            f"shortcuts · {conflict_count} potential "
            f"{'conflict' if conflict_count == 1 else 'conflicts'} "
            "· Read only"
        )

    def refresh_page(self):
        """Reset filters and reload keybindings from disk."""
        self.search.clear()
        self.source_filter.setCurrentIndex(0)
        self.reload_bindings()

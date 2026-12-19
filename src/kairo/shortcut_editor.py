"""A modal editor for one existing custom binding."""
from difflib import unified_diff

import kdl
from PySide6.QtCore import Qt, QThread
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPlainTextEdit, QPushButton, QVBoxLayout,
)

from config.appearance import get_custom_config_path
from config.keybindings import parse_bindings, preview_keybinding_change, shortcut_in_use
from config.keybinding_writer import apply_keybinding_change


class SaveWorker(QThread):
    def __init__(self, original, binding, replacement, parent):
        super().__init__(parent)
        self.arguments = original, binding, replacement
        self.result = None

    def run(self):
        try:
            self.result = apply_keybinding_change(*self.arguments)
        except Exception as error:
            self.result = {"success": False, "message": f"Check configuration. {error}"}


class ShortcutEditor(QDialog):
    def __init__(self, page, binding, original):
        super().__init__(page)
        self.original = original
        self.binding = binding
        self.bindings = page.bindings
        self.attempted = False
        self.worker = None
        self.setWindowTitle("Edit Shortcut")
        self.resize(600, 360)
        self.setStyleSheet("""
            QDialog { background: #14141F; }
            QLineEdit, QPlainTextEdit {
                background: #1C1C2B; color: #F4F4F5; padding: 10px;
                border: 1px solid #493873; border-radius: 8px;
            }
            QPushButton:disabled { color: #90909E; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)
        title = QLabel()
        title.setTextFormat(Qt.PlainText)
        title.setText(binding.title or binding.action)
        title.setWordWrap(True)
        layout.addWidget(title)
        self.entry = QLineEdit(binding.shortcut)
        self.entry.setAccessibleName("New shortcut")
        layout.addWidget(self.entry)
        self.preview = QPlainTextEdit()
        self.preview.setReadOnly(True)
        layout.addWidget(self.preview)
        self.status = QLabel()
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        self.status.setStyleSheet("color: #FBBF79")
        layout.addWidget(self.status)
        buttons = QHBoxLayout()
        buttons.addStretch()
        self.cancel = QPushButton("Cancel")
        self.cancel.clicked.connect(self.reject)
        self.apply = QPushButton("Apply Changes")
        self.apply.clicked.connect(self.save)
        for button in (self.cancel, self.apply):
            button.setAutoDefault(False)
            buttons.addWidget(button)
        layout.addLayout(buttons)
        self.entry.textChanged.connect(self.update_preview)
        self.update_preview()
        self.entry.selectAll()

    def update_preview(self):
        self.apply.setEnabled(False)
        self.preview.clear()
        new = self.entry.text()
        try:
            edited = preview_keybinding_change(self.original, self.binding.shortcut, new)
            if shortcut_in_use(self.bindings, new):
                raise ValueError(f"{new} is already assigned.")
        except (ValueError, kdl.ParseError) as error:
            self.status.setText(str(error))
            return
        diff = unified_diff(self.original.splitlines(), edited.splitlines(),
                            "Current", "Proposed", n=1, lineterm="")
        self.preview.setPlainText("\n".join(diff))
        self.status.setText("Kairo will validate the change and create a backup before saving.")
        self.apply.setEnabled(True)

    def save(self):
        if self.worker is not None or not self.apply.isEnabled():
            return
        self.apply.setEnabled(False)
        self.entry.setEnabled(False)
        self.attempted = True
        self.cancel.setEnabled(False)
        self.status.setText("Validating and saving…")
        self.worker = SaveWorker(self.original, self.binding, self.entry.text(), self)
        self.worker.finished.connect(self.saved)
        self.worker.start()

    def reject(self):
        if self.worker is None:
            super().reject()

    def closeEvent(self, event):
        if self.worker is not None:
            event.ignore()
        else:
            super().closeEvent(event)

    def saved(self):
        result = self.worker.result
        self.worker.deleteLater()
        self.worker = None
        if result["success"]:
            self.accept()
        else:
            self.status.setText(str(result["message"]))
            self.cancel.setEnabled(True)
            self.cancel.setText("Close")


def install_editor(page, controls):
    """Call after the table has been created in KeybindingsPage.setup_ui."""
    button = QPushButton("Edit Shortcut")
    controls.insertWidget(controls.count() - 1, button)

    def selection():
        rows = page.table.selectionModel().selectedRows()
        if len(rows) != 1:
            return None
        row = rows[0].row()
        if page.table.isRowHidden(row) or not 0 <= row < len(page.bindings):
            return None
        binding = page.bindings[row]
        return binding if binding.source == "Custom" else None

    def update_button():
        button.setEnabled(selection() is not None)

    def edit():
        binding = selection()
        if binding is None:
            return
        try:
            original = get_custom_config_path().read_bytes().decode("utf-8")
            if binding not in parse_bindings(original, "Custom"):
                raise ValueError("This shortcut changed. Refresh and try again.")
        except (OSError, ValueError, kdl.ParseError) as error:
            QMessageBox.warning(page, "Cannot edit shortcut", str(error))
            return
        dialog = ShortcutEditor(page, binding, original)
        accepted = dialog.exec()
        if dialog.attempted:
            page.table.clearSelection()
            page.reload_bindings()
        if accepted:
            page.status_label.setText("Shortcut saved · " + page.status_label.text())
        dialog.deleteLater()

    button.clicked.connect(edit)
    page.table.itemSelectionChanged.connect(update_button)
    page.search.textChanged.connect(update_button)
    page.source_filter.currentTextChanged.connect(update_button)
    page.refresh_button.clicked.connect(page.table.clearSelection)
    update_button()

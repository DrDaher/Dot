from pathlib import Path
from file_encoding import read_document, write_document
from search_panel import SearchPanel
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QStackedWidget,
    QLabel,
    QMessageBox,
    QFileDialog
)

from PySide6.QtCore import Qt, Signal, QSettings

from editor import DotEditor
from editor_preferences import load_editor_preferences, apply_editor_font


class DotWorkspace(QWidget):

    documents_changed = Signal()
    active_document_changed = Signal()
    cursor_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.documents = {}
        self.active_path = None
        self.activation_history = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.stack = QStackedWidget()

        self.welcome = QLabel("<span style='color:#C62828;'>.</span><span style='color:#FFFFFF;'>dot</span>")
        self.welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome.setStyleSheet("background-color: #1E1E1E; font-size: 220px; font-weight: bold; border: none;")
        self.welcome.setMinimumSize(0, 0)

        self.stack.addWidget(self.welcome)
        layout.setSpacing(0)
        self.search_panel = SearchPanel(self)
        layout.addWidget(self.stack, 1)

    def apply_preferences_to_editor(self, editor):

        settings = QSettings("DotEditor", "Dot")
        family, size, colors = load_editor_preferences(settings)

        apply_editor_font(editor, family, size)
        editor.highlighter.set_colors(colors)

        editor.highlighter.set_monochrome(
            settings.value(
                "editor/monochrome", False, type=bool
            )
        )

        editor.setTabStopDistance(
            editor.fontMetrics().horizontalAdvance(" ") * editor.indent_size
        )

        editor.update_line_number_width()
        editor.updateGeometry()
        editor.line_number_area.update()
        editor.reset_caret()
        editor.viewport().update()

    def apply_editor_preferences(self):

        for editor in self.documents.values():
            self.apply_preferences_to_editor(editor)

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "search_panel"):
            self.search_panel.reposition()

    def current_editor(self):

        if self.active_path:
            return self.documents.get(self.active_path)

        return None

    def open_file(self, path):

        path = str(Path(path).resolve())

        if path in self.documents:
            self.activate_file(path)
            return

        try:

            content, encoding, bom, newline = read_document(path)

        except (OSError, UnicodeError) as error:

            QMessageBox.warning(
                self,
                "Unable to Open File",
                str(error)
            )

            return

        editor = DotEditor()
        editor.file_encoding = encoding
        editor.file_bom = bom
        editor.file_newline = newline
        editor.set_language(path)
        editor.setPlainText(content)
        editor.detect_indentation()
        self.apply_preferences_to_editor(editor)
        editor.document().setModified(False)

        editor.document().modificationChanged.connect(
            lambda *_: self.documents_changed.emit()
        )

        editor.cursorPositionChanged.connect(
            self.cursor_changed.emit
        )

        self.documents[path] = editor

        self.stack.addWidget(editor)

        self.activate_file(path)

    def activate_file(self, path):

        editor = self.documents.get(path)

        if editor is None:
            return

        self.active_path = path

        if path in self.activation_history:
            self.activation_history.remove(path)

        self.activation_history.append(path)

        self.stack.setCurrentWidget(editor)

        editor.setFocus()

        self.documents_changed.emit()
        self.active_document_changed.emit()
        self.cursor_changed.emit()

    def save_file(self, path=None):

        path = path or self.active_path

        if path is None:
            return False

        editor = self.documents.get(path)

        if editor is None:
            return False

        try:

            write_document(
                path,
                editor.toPlainText(),
                editor.file_encoding,
                editor.file_bom,
                editor.file_newline
            )

        except (OSError, UnicodeError) as error:

            QMessageBox.warning(
                self,
                "Unable to Save File",
                str(error)
            )

            return False

        editor.document().setModified(False)

        self.documents_changed.emit()

        return True

    def save_as(self):

        editor = self.current_editor()

        if editor is None:
            return False

        old_path = self.active_path

        new_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save As",
            old_path
        )

        if not new_path:
            return False

        new_path = str(Path(new_path).resolve())

        if (
            new_path in self.documents
            and new_path != old_path
        ):

            QMessageBox.warning(
                self,
                "File Already Open",
                "This file is already open in .dot."
            )

            return False

        try:

            write_document(
                new_path,
                editor.toPlainText(),
                editor.file_encoding,
                editor.file_bom,
                editor.file_newline
            )

        except (OSError, UnicodeError) as error:

            QMessageBox.warning(
                self,
                "Unable to Save File",
                str(error)
            )

            return False

        if new_path != old_path:
            self.documents.pop(old_path)
            self.documents[new_path] = editor
            self.active_path = new_path

            self.activation_history = [
                new_path if path == old_path else path
                for path in self.activation_history
            ]

        editor.set_language(new_path)

        editor.document().setModified(False)

        self.documents_changed.emit()
        self.active_document_changed.emit()

        return True

    def new_file(self):

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Create New File",
            "untitled.txt"
        )

        if not path:
            return

        path = str(Path(path).resolve())

        if Path(path).exists():

            QMessageBox.warning(
                self,
                "File Already Exists",
                "Choose a different filename."
            )

            return

        try:

            Path(path).touch(exist_ok=False)

        except (OSError, UnicodeError) as error:

            QMessageBox.warning(
                self,
                "Unable to Create File",
                str(error)
            )

            return

        self.open_file(path)

    def close_file(self, path=None):

        path = path or self.active_path

        if path not in self.documents:
            return True

        editor = self.documents[path]

        if editor.document().isModified():

            response = QMessageBox.question(
                self,
                "Unsaved Changes",
                f"Save changes to {Path(path).name}?",
                QMessageBox.StandardButton.Save
                | QMessageBox.StandardButton.Discard
                | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Save
            )

            if response == QMessageBox.StandardButton.Cancel:
                return False

            if response == QMessageBox.StandardButton.Save:

                if not self.save_file(path):
                    return False

        was_active = path == self.active_path

        self.stack.removeWidget(editor)

        del self.documents[path]

        if path in self.activation_history:
            self.activation_history.remove(path)

        editor.deleteLater()

        if was_active:

            if self.documents:

                next_path = next(
                    (
                        candidate
                        for candidate in reversed(self.activation_history)
                        if candidate in self.documents
                    ),
                    next(reversed(self.documents))
                )

                self.activate_file(next_path)

            else:

                self.active_path = None

                self.stack.setCurrentWidget(
                    self.welcome
                )

        self.documents_changed.emit()
        self.active_document_changed.emit()
        self.cursor_changed.emit()

        return True

    def close_all(self):

        for path in list(self.documents):

            if not self.close_file(path):
                return False

        return True
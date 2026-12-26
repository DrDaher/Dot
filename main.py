from file_encoding import encoding_name
import sys
import subprocess
from theme import SPLITTER_STYLE
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QSplitter,
    QFileDialog,
    QLabel,
    QMessageBox,
    QInputDialog
)

from PySide6.QtGui import QAction, QKeySequence, QPixmap

from PySide6.QtCore import Qt, QSettings, QEvent, QTimer

from sidebar import DotSidebar, SidebarSplitter
from workspace import DotWorkspace



class DotApplication(QApplication):

    def __init__(self, argv):
        self.main_window = None
        self.pending_files = []
        super().__init__(argv)

    def event(self, event):

        if event.type() == QEvent.Type.FileOpen:

            path = event.file()

            if not path and event.url().isLocalFile():
                path = event.url().toLocalFile()

            if path:
                if self.main_window is None:
                    self.pending_files.append(path)
                else:
                    self.main_window.open_external_file(path)

            return True

        return super().event(event)

    def eventFilter(self, watched, event):

        event_type = event.type()

        if event_type in (
            QEvent.Type.DragEnter,
            QEvent.Type.DragMove,
            QEvent.Type.Drop
        ):

            if self.main_window is None:
                return super().eventFilter(watched, event)

            if not hasattr(watched, "window"):
                return super().eventFilter(watched, event)

            if watched.window() is not self.main_window:
                return super().eventFilter(watched, event)

            mime = event.mimeData()

            if mime.hasUrls():

                paths = [
                    url.toLocalFile()
                    for url in mime.urls()
                    if url.isLocalFile()
                    and Path(url.toLocalFile()).is_file()
                ]

                if paths:

                    event.setDropAction(Qt.DropAction.CopyAction)
                    event.accept()

                    if event_type == QEvent.Type.Drop:

                        QTimer.singleShot(
                            0,
                            lambda files=paths: self.open_dropped_files(files)
                        )

                    return True

        return super().eventFilter(watched, event)

    def open_dropped_files(self, paths):

        if self.main_window is not None:

            for path in paths:
                self.main_window.open_external_file(path)

    def set_main_window(self, window):

        self.main_window = window
        window.setAcceptDrops(True)
        window.workspace.setAcceptDrops(True)
        window.workspace.welcome.setAcceptDrops(True)
        window.sidebar.setAcceptDrops(True)
        self.installEventFilter(self)

        for path in self.pending_files:
            window.open_external_file(path)

        self.pending_files.clear()


class DotWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle(".dot")
        self.resize(1200, 800)

        self.project_path = None
        self.settings = QSettings("DotEditor", "Dot")

        # Main workspace

        self.sidebar = DotSidebar()
        self.workspace = DotWorkspace()

        self.splitter = SidebarSplitter( Qt.Orientation.Horizontal)
        self.splitter.setHandleWidth(9)

        self.splitter.addWidget(self.sidebar)
        self.splitter.addWidget(self.workspace)

        self.splitter.setSizes([250, 950])

        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)

        self.splitter.setChildrenCollapsible(False)

        self.setCentralWidget(self.splitter)

        # Connections

        self.sidebar.file_requested.connect(
            self.workspace.open_file
        )

        self.sidebar.file_close_requested.connect(
            self.workspace.close_file
        )

        self.sidebar.folder_requested.connect(
            self.open_folder
        )

        self.sidebar.create_project_requested.connect(
            self.create_project
        )

        self.sidebar.new_project_file_requested.connect(
            self.create_project_file
        )

        self.sidebar.new_project_folder_requested.connect(
            self.create_project_folder
        )

        self.sidebar.reveal_project_requested.connect(
            self.reveal_project_item
        )

        self.sidebar.close_project_requested.connect(
            self.close_project
        )

        self.sidebar.hide_project_requested.connect(
            lambda: self.project_panel_action.setChecked(False)
        )

        self.workspace.documents_changed.connect(
            self.refresh_sidebar
        )

        self.workspace.documents_changed.connect(
            self.update_title
        )

        self.workspace.active_document_changed.connect(
            self.update_title
        )

        self.workspace.active_document_changed.connect(
            self.update_status
        )

        self.workspace.cursor_changed.connect(
            self.update_status
        )

        self.create_menus()
        self.create_status_bar()

    # ==========================================
    # MENU ACTIONS
    # ==========================================

    def add_action(
        self,
        menu,
        name,
        shortcut,
        callback
    ):

        action = QAction(name, self)

        if shortcut:
            action.setShortcut(
                QKeySequence(shortcut)
            )

        action.triggered.connect(
            lambda checked=False: callback()
        )

        menu.addAction(action)

        return action

    def create_menus(self):

        menu_bar = self.menuBar()

        # File

        file_menu = menu_bar.addMenu("File")

        self.add_action(
            file_menu,
            "New File",
            "Ctrl+N",
            self.workspace.new_file
        )

        self.add_action(
            file_menu,
            "Open File...",
            "Ctrl+O",
            self.open_file
        )

        self.add_action(
            file_menu,
            "Open Folder...",
            "Ctrl+Shift+O",
            self.open_folder
        )

        file_menu.addSeparator()

        self.add_action(
            file_menu,
            "Save",
            "Ctrl+S",
            self.workspace.save_file
        )

        self.add_action(
            file_menu,
            "Save As...",
            "Ctrl+Shift+S",
            self.workspace.save_as
        )

        self.add_action(
            file_menu,
            "Save All",
            "Ctrl+Alt+S",
            self.save_all
        )

        file_menu.addSeparator()

        self.add_action(
            file_menu,
            "Close File",
            "Ctrl+W",
            self.workspace.close_file
        )

        self.add_action(
            file_menu,
            "Close All Files",
            "Ctrl+Shift+W",
            self.workspace.close_all
        )

        # Edit

        edit_menu = menu_bar.addMenu("Edit")

        self.add_action(
            edit_menu,
            "Undo",
            "Ctrl+Z",
            lambda: self.editor_action("undo")
        )

        self.add_action(
            edit_menu,
            "Redo",
            "Ctrl+Shift+Z",
            lambda: self.editor_action("redo")
        )

        edit_menu.addSeparator()

        self.add_action(
            edit_menu,
            "Cut",
            "Ctrl+X",
            lambda: self.editor_action("cut")
        )

        self.add_action(
            edit_menu,
            "Copy",
            "Ctrl+C",
            lambda: self.editor_action("copy")
        )

        self.add_action(
            edit_menu,
            "Paste",
            "Ctrl+V",
            lambda: self.editor_action("paste")
        )

        self.add_action(
            edit_menu,
            "Select All",
            "Ctrl+A",
            lambda: self.editor_action("selectAll")
        )

        edit_menu.addSeparator()

        self.add_action(
            edit_menu,
            "Duplicate Line",
            "Ctrl+Shift+D",
            lambda: self.editor_action("duplicate_line")
        )

        self.add_action(
            edit_menu,
            "Delete Line",
            "Ctrl+Shift+K",
            lambda: self.editor_action("delete_line")
        )

                # Search

        search_menu = menu_bar.addMenu("Search")

        self.add_action(search_menu, "Find...", "Ctrl+F", lambda: self.workspace.search_panel.open_panel(False))

        self.add_action(search_menu, "Find Next", None, self.workspace.search_panel.find_next)

        self.add_action(search_menu, "Find Previous", None, self.workspace.search_panel.find_previous)

        search_menu.addSeparator()

        self.add_action(search_menu, "Find and Replace...", "Ctrl+Alt+F", lambda: self.workspace.search_panel.open_panel(True))

        self.add_action(search_menu, "Replace Current", None, self.workspace.search_panel.replace_current)

        self.add_action(search_menu, "Replace All", None, self.workspace.search_panel.replace_all)

        search_menu.addSeparator()

        self.add_action(search_menu, "Close Search", None, self.workspace.search_panel.close_panel)

        # View

        view_menu = menu_bar.addMenu("View")

        self.sidebar_action = self.add_action(
            view_menu,
            "Show Sidebar",
            "Ctrl+B",
            self.toggle_sidebar
        )

        self.sidebar_action.setCheckable(True)
        self.sidebar_action.setChecked(True)

        self.project_panel_action = QAction(
            "Show Project Panel", self
        )

        self.project_panel_action.setCheckable(True)

        project_visible = self.settings.value(
            "show_project_panel", True, type=bool
        )

        self.project_panel_action.setChecked(project_visible)
        view_menu.addAction(self.project_panel_action)

        self.project_panel_action.toggled.connect(
            self.set_project_panel_visible
        )

        self.set_project_panel_visible(project_visible)

        # Help

        help_menu = menu_bar.addMenu("Help")

        about_action = self.add_action(
            help_menu,
            "About .dot",
            None,
            self.show_about
        )

        about_action.setMenuRole(QAction.MenuRole.AboutRole)

        preferences_action = self.add_action(
            help_menu,
            "Preferences…",
            "Ctrl+,",
            self.show_preferences
        )

        preferences_action.setMenuRole(
            QAction.MenuRole.PreferencesRole
        )

    def set_project_panel_visible(self, visible):

        self.sidebar.project_panel.setVisible(visible)

        self.settings.setValue(
            "show_project_panel", visible
        )

        self.settings.sync()

    def show_preferences(self):

        from settings_dialog import SettingsDialog

        dialog = SettingsDialog(self)
        dialog.exec()


    # ==========================================
    # FILE OPERATIONS
    # ==========================================

    def get_open_directory(self):

        last_directory = self.settings.value("last_open_directory", "", type=str)

        if last_directory and Path(last_directory).is_dir():
            return last_directory

        if self.project_path and Path(self.project_path).is_dir():
            return self.project_path

        return str(Path.home())

    def open_external_file(self, path):

        if not Path(path).is_file():
            return

        self.workspace.open_file(path)

        resolved_path = str(Path(path).resolve())

        if resolved_path in self.workspace.documents:
            self.settings.setValue(
                "last_open_directory",
                str(Path(resolved_path).parent)
            )
            self.settings.sync()

        if self.isMinimized():
            self.showNormal()

        self.raise_()
        self.activateWindow()

    def open_file(self):

        paths, _ = QFileDialog.getOpenFileNames(self, "Open Files", self.get_open_directory())

        if not paths:
            return

        for path in paths:

            self.workspace.open_file(path)

            resolved_path = str(Path(path).resolve())

            if resolved_path in self.workspace.documents:
                self.settings.setValue("last_open_directory", str(Path(resolved_path).parent))

        self.settings.sync()

    def create_project_item(self, directory, is_folder):

        title = "New Folder" if is_folder else "New File"

        name, accepted = QInputDialog.getText(
            self,
            title,
            "Name:"
        )

        if not accepted:
            return

        name = name.strip()

        if not name or name in (".", "..") or "/" in name:
            QMessageBox.warning(
                self, title, "Please enter a valid name."
            )
            return

        path = Path(directory) / name

        try:
            if is_folder:
                path.mkdir(exist_ok=False)
            else:
                path.touch(exist_ok=False)

        except (OSError, ValueError) as error:
            QMessageBox.warning(self, title, str(error))
            return

        if not is_folder:
            self.workspace.open_file(str(path))

    def create_project_file(self, directory):

        self.create_project_item(directory, False)

    def create_project_folder(self, directory):

        self.create_project_item(directory, True)

    def reveal_project_item(self, path):

        try:
            subprocess.Popen(["open", "-R", path])
        except OSError as error:
            QMessageBox.warning(
                self, "Reveal in Finder", str(error)
            )

    def close_project(self):

        self.project_path = None
        self.sidebar.clear_project()
        self.update_title()

    def create_project(self):

        folder, _ = QFileDialog.getSaveFileName(
            self,
            "Create Project Folder",
            str(Path.home() / "Untitled Project")
        )

        if not folder:
            return

        path = Path(folder)

        try:
            path.mkdir(parents=True, exist_ok=False)

        except OSError as error:
            QMessageBox.warning(
                self,
                "Cannot Create Project",
                str(error)
            )
            return

        self.project_path = str(path.resolve())
        self.sidebar.set_project(self.project_path)
        self.update_title()

    def open_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Open Project Folder",
            str(Path.home())
        )

        if not folder:
            return

        self.project_path = folder

        self.sidebar.set_project(folder)

        self.update_title()

    def save_all(self):

        for path, editor in self.workspace.documents.items():

            if editor.document().isModified():

                if not self.workspace.save_file(path):
                    return

    def editor_action(self, method):

        editor = self.workspace.current_editor()

        if editor is not None:

            callback = getattr(editor, method, None)

            if callback:
                callback()

    # ==========================================
    # INTERFACE
    # ==========================================

    def refresh_sidebar(self):

        self.sidebar.refresh_working_files(
            self.workspace.documents,
            self.workspace.active_path
        )

    def toggle_sidebar(self):

        visible = not self.sidebar.isVisible()

        self.sidebar.setVisible(visible)

        self.sidebar_action.setChecked(visible)

    def update_title(self):

        parts = [".dot"]

        path = self.workspace.active_path

        editor = self.workspace.current_editor()

        if path:

            name = Path(path).name

            if (
                editor is not None
                and editor.document().isModified()
            ):
                name = "● " + name

            parts.insert(0, name)

        if self.project_path:

            parts.append(
                Path(self.project_path).name
            )

        self.setWindowTitle(" — ".join(parts))

    # ==========================================
    # STATUS BAR
    # ==========================================

    def create_status_bar(self):

        self.language_label = QLabel("Plain Text")
        self.encoding_label = QLabel("UTF-8")
        self.indent_label = QLabel("Spaces: 4")
        self.position_label = QLabel("Ln 1, Col 1")

        self.statusBar().addWidget(
            self.language_label
        )

        self.statusBar().addPermanentWidget(
            self.encoding_label
        )

        self.statusBar().addPermanentWidget(
            self.indent_label
        )

        self.statusBar().addPermanentWidget(
            self.position_label
        )

        self.update_status()

    def update_status(self):

        editor = self.workspace.current_editor()

        if editor is None:
            self.encoding_label.setText("")
            self.indent_label.setText("")
            self.language_label.setText("No File")
            self.position_label.setText("")

            return

        self.encoding_label.setText(
            encoding_name(
                editor.file_encoding,
                editor.file_bom
            )
        )

        cursor = editor.textCursor()

        line = cursor.blockNumber() + 1
        column = cursor.positionInBlock() + 1

        self.position_label.setText(
            f"Ln {line}, Col {column}"
        )

        mode = "Tabs" if editor.indent_mode == "tabs" else "Spaces"
        self.indent_label.setText(f"{mode}: {editor.indent_size}")

        extension = Path(
            self.workspace.active_path
        ).suffix.lower()

        languages = {
            ".py": "Python",
            ".js": "JavaScript",
            ".ts": "TypeScript",
            ".html": "HTML",
            ".css": "CSS",
            ".json": "JSON",
            ".xml": "XML",
            ".md": "Markdown",
            ".ini": "INI",
            ".txt": "Plain Text",
            ".cpp": "C++",
            ".c": "C",
            ".h": "C/C++ Header",
            ".sh": "Shell Script",
            ".yaml": "YAML",
            ".yml": "YAML",
            ".sql": "SQL"
        }

        self.language_label.setText(
            languages.get(extension, "Plain Text")
        )

    def show_about(self):

        dialog = QMessageBox(self)
        dialog.setWindowTitle("About .dot")

        icon_path = Path(__file__).resolve().parent / "resource" / "dot_master.png"

        if not icon_path.is_file():
            icon_path = Path(__file__).resolve().parent / "dot_master.png"

        if icon_path.is_file():
            dialog.setIconPixmap(
                QPixmap(str(icon_path)).scaled(
                    96,
                    96,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        dialog.setText(
            "<h2>.dot</h2>"
            "<p>Version 0.2.0</p>"
        )

        dialog.setInformativeText(
            "<p>A lightweight text and source code editor "
            "for macOS.</p>"
            "<p>Coded by <b>DrDaher</b></p>"
            "<p>© 2026 Artis Ingenium</p>"
        )

        dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
        dialog.exec()

    def closeEvent(self, event):

        if self.workspace.close_all():
            event.accept()

        else:
            event.ignore()


if __name__ == "__main__":

    app = DotApplication(sys.argv)

    app.setApplicationName(".dot")
    app.setApplicationVersion("0.2.0")

    window = DotWindow()
    window.show()
    app.set_main_window(window)

    sys.exit(app.exec())
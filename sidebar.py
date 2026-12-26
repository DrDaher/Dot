from pathlib import Path
from collections import Counter
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem, QTreeView, QFileSystemModel, QSplitter, QSplitterHandle, QHBoxLayout, QPushButton, QMenu
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import Qt, Signal, QDir, QPoint, QSize
from theme import SIDEBAR_STYLE, GUTTER_BACKGROUND, HEADER_COLOR, HEADER_BRACKET_COLOR, DIAMOND_COLOR, DIAMOND_HOVER
from file_icons import FileIcon, MaterialIconProvider

FOLDER_COLORS = [
    "#AD8BC9",  # Purple
    "#809EE0",  # Blue
    "#98B89A",  # Sage green
    "#C48C96",  # Rose
    "#7DB7B7",  # Teal
    "#C49A6C",  # Sand
    "#B4B477",  # Olive
    "#A0B9D0",  # Steel blue
    "#D49A9A",  # Coral
    "#B39DDB",  # Lavender
    "#80BFA0",  # Jade
    "#D1B879",  # Muted gold
    "#A5A8D8",  # Periwinkle
    "#C69AB8",  # Mauve
    "#91B9D9",  # Sky blue
    "#B5C99A"   # Pale green
]


# ==========================================
# CUSTOM SPLITTER
# ==========================================

class SidebarSplitterHandle(QSplitterHandle):

    def paintEvent(self, event):
        painter = QPainter(self)

        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.fillRect(self.rect(), QColor("#303030"))

            if self.orientation() == Qt.Orientation.Horizontal:
                painter.fillRect(self.width() // 2, 0, self.width() - self.width() // 2, self.height(), QColor(GUTTER_BACKGROUND))

            x = self.width() // 2
            y = self.height() // 2

            color = DIAMOND_HOVER if self.underMouse() else DIAMOND_COLOR

            painter.setPen(QColor("#555555"))

            if self.orientation() == Qt.Orientation.Vertical:

                # Horizontal divider

                painter.drawLine(8, y, x - 9, y)
                painter.drawLine(x + 9, y, self.width() - 8, y)

                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(color))

                painter.drawEllipse(QPoint(x, y), 3, 3)

            else:

                # Vertical divider

                painter.drawLine(x, 0, x, y - 9)
                painter.drawLine(x, y + 9, x, self.height())

                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(color))

                painter.drawEllipse(QPoint(x, y), 3, 3)

        finally:
            painter.end()

    def enterEvent(self, event):
        super().enterEvent(event)
        self.update()

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.update()


class SidebarSplitter(QSplitter):

    def createHandle(self):
        return SidebarSplitterHandle(self.orientation(), self)

# ==========================================
# HORIZONTAL DIAMOND DIVIDER
# ==========================================

class DiamondDivider(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(9)

    def paintEvent(self, event):
        painter = QPainter(self)

        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)

            x = self.width() // 2
            y = self.height() // 2

            painter.setPen(QColor("#555555"))

            painter.drawLine(8, y, x - 9, y)
            painter.drawLine(x + 9, y, self.width() - 8, y)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(DIAMOND_COLOR))

            dot_center = QPoint(x, y)

            painter.drawEllipse(dot_center, 3, 3)

        finally:
            painter.end()


# ==========================================
# BRACKET HEADER
# ==========================================

class BracketHeader(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFixedHeight(32)
        self.setObjectName("projectHeaderBar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QPainter(self)

        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(QColor(HEADER_BRACKET_COLOR))

            left = 8
            right = self.width() - 9
            top = 6
            bottom = self.height() - 7
            length = 6

            # Left bracket

            painter.drawLine(left, top, left + length, top)
            painter.drawLine(left, top, left, bottom)
            painter.drawLine(left, bottom, left + length, bottom)

            # Right bracket

            painter.drawLine(right - length, top, right, top)
            painter.drawLine(right, top, right, bottom)
            painter.drawLine(right - length, bottom, right, bottom)

        finally:
            painter.end()

# ==========================================
# WORKING FILE ITEM
# ==========================================

class WorkingFileItem(QWidget):

    close_requested = Signal(str)

    def __init__(self, path, duplicate=False, modified=False, folder_label=None, folder_color="#888888", active=False):
        super().__init__()

        self.active = active
        self.path = str(path)
        file_path = Path(path)

        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 2, 6, 2)
        layout.setSpacing(4)

        # Modification indicator

        self.indicator = QLabel("●" if modified else "")
        self.indicator.setObjectName("modifiedIndicator")
        self.indicator.setFixedWidth(10)
        self.indicator.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        # Filename

        self.filename = QLabel(file_path.name)
        self.filename.setObjectName("workingFilename")
        self.filename.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.file_icon = FileIcon(path)

        layout.addWidget(self.file_icon)
        layout.addWidget(self.indicator)
        layout.addWidget(self.filename)

        # Duplicate filename disambiguation

        if duplicate:
            self.folder = QLabel(folder_label if folder_label is not None else file_path.parent.name)
            self.folder.setObjectName("workingFolder")
            self.folder.setStyleSheet(f"color: {folder_color}; background: transparent;")
            self.folder.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

            layout.addWidget(self.folder)

        layout.addStretch()

        # Close button

        self.close_button = QPushButton("×")
        self.close_button.setFixedSize(20, 20)
        self.close_button.setFlat(True)
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.close_button.setToolTip("Close File")
        self.close_button.clicked.connect(lambda: self.close_requested.emit(self.path))

        layout.addWidget(self.close_button)

        self.setToolTip(self.path)

    # ==========================================
    # ACTIVE FILE INDICATOR
    # ==========================================

    def paintEvent(self, event):
        super().paintEvent(event)

        if not self.active:
            return

        painter = QPainter(self)

        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)

            x = 4
            y = self.height() // 2

            painter.setPen(QColor("#555555"))
            painter.drawLine(x, 0, x, y - 6)
            painter.drawLine(x, y + 6, x, self.height())

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(DIAMOND_COLOR))

            dot_center = QPoint(x, y)

            painter.drawEllipse(dot_center, 3, 3)

        finally:
            painter.end()

# ==========================================
# SIDEBAR
# ==========================================

class DotSidebar(QWidget):

    file_requested = Signal(str)
    file_close_requested = Signal(str)
    folder_requested = Signal()
    create_project_requested = Signal()
    new_project_file_requested = Signal(str)
    new_project_folder_requested = Signal(str)
    reveal_project_requested = Signal(str)
    close_project_requested = Signal()
    hide_project_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.folder_colors = {}
        self.project_root = None

        self.setObjectName("dotSidebar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMinimumWidth(160)

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(0, 0, 0, 0)
        self.root_layout.setSpacing(0)

        # Vertical splitter

        self.splitter = SidebarSplitter(Qt.Orientation.Vertical)
        self.splitter.setHandleWidth(9)
        self.splitter.setChildrenCollapsible(False)

        # ==========================================
        # WORKING ON PANEL
        # ==========================================

        self.working_panel = QWidget()
        self.working_panel.setObjectName("workingPanel")

        working_layout = QVBoxLayout(self.working_panel)
        working_layout.setContentsMargins(0, 0, 0, 0)
        working_layout.setSpacing(0)

        working_header_bar = BracketHeader()
        working_header_layout = QHBoxLayout(working_header_bar)
        working_header_layout.setContentsMargins(16, 0, 16, 0)
        working_header_layout.setSpacing(0)
        self.working_header = QLabel("WORKING ON")
        self.working_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.working_header.setObjectName("sectionHeader")
        working_header_layout.addWidget(self.working_header)

        self.working_files = QListWidget()
        self.working_files.setSpacing(0)
        self.working_files.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.working_files.itemClicked.connect(self.open_working_file)

        working_layout.addWidget(working_header_bar)
        working_layout.addWidget(self.working_files)

        # ==========================================
        # PROJECT PANEL
        # ==========================================

        self.project_panel = QWidget()
        self.project_panel.setObjectName("projectPanel")

        project_layout = QVBoxLayout(self.project_panel)
        project_layout.setContentsMargins(0, 0, 0, 0)
        project_layout.setSpacing(0)

                # Project header

        project_header_bar = BracketHeader()

        project_header_layout = QHBoxLayout(project_header_bar)
        project_header_layout.setContentsMargins(16, 0, 16, 0)
        project_header_layout.setSpacing(0)

        self.project_header = QLabel("PROJECT")
        self.project_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.project_header.setObjectName("sectionHeader")
        self.project_header.setFixedHeight(32)

        self.folder_button = QPushButton("…")
        self.folder_button.setFixedSize(26, 26)
        self.folder_button.setFlat(True)
        self.folder_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.folder_button.setToolTip("Project Options")
        self.folder_button.clicked.connect(self.show_project_menu)

        project_header_layout.addSpacing(26)
        project_header_layout.addWidget(self.project_header, 1)
        project_header_layout.addWidget(self.folder_button)

        project_layout.addWidget(project_header_bar, 0, Qt.AlignmentFlag.AlignTop)

        # ==========================================
        # PROJECT TREE
        # ==========================================

        self.model = QFileSystemModel(self)
        self.material_icon_provider = MaterialIconProvider()
        self.model.setIconProvider(self.material_icon_provider)
        self.model.setFilter(QDir.Filter.AllDirs | QDir.Filter.Files | QDir.Filter.NoDotAndDotDot)
        self.model.setReadOnly(True)

        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.hide()
        self.tree.setIconSize(QSize(16, 16))
        self.tree.setHeaderHidden(True)
        self.tree.setIndentation(12)
        self.tree.setAnimated(True)
        self.tree.setUniformRowHeights(True)
        self.tree.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        for column in range(1, 4):
            self.tree.hideColumn(column)

        self.tree.doubleClicked.connect(self.open_project_file)

        for widget in (self.project_panel, self.tree):
            widget.setContextMenuPolicy(
                Qt.ContextMenuPolicy.CustomContextMenu
            )
            widget.customContextMenuRequested.connect(
                lambda pos, w=widget:
                    self.show_project_menu(
                        position=(w.viewport() if w is self.tree else w).mapToGlobal(pos),
                        index=w.indexAt(pos) if w is self.tree else None
                    )
            )

        project_layout.addWidget(self.tree)
        project_layout.setStretch(1, 1)

        # ==========================================
        # ASSEMBLE SIDEBAR
        # ==========================================

        self.splitter.addWidget(self.working_panel)
        self.splitter.addWidget(self.project_panel)
        self.splitter.setSizes([220, 580])

        self.root_layout.addWidget(self.splitter)

        self.setStyleSheet(SIDEBAR_STYLE)

    # ==========================================
    # PROJECT OPERATIONS
    # ==========================================

    def show_project_menu(self, checked=False, position=None, index=None):

        menu = QMenu(self)

        menu.addAction("Open Project…", self.folder_requested.emit)
        menu.addAction("Create Project…", self.create_project_requested.emit)

        if self.project_root:

            selected = Path(self.project_root)

            if index is None:
                index = self.tree.currentIndex()

            if index.isValid():
                candidate = Path(self.model.filePath(index))
                if candidate.exists():
                    selected = candidate

            destination = selected if selected.is_dir() else selected.parent

            menu.addSeparator()

            menu.addAction(
                "New File…",
                lambda: self.new_project_file_requested.emit(str(destination))
            )

            menu.addAction(
                "New Folder…",
                lambda: self.new_project_folder_requested.emit(str(destination))
            )

            menu.addSeparator()

            menu.addAction(
                "Reveal in Finder",
                lambda: self.reveal_project_requested.emit(str(selected))
            )

            menu.addAction(
                "Close Project",
                self.close_project_requested.emit
            )

        menu.addSeparator()

        menu.addAction(
            "Hide Project Panel",
            self.hide_project_requested.emit
        )

        if position is None:
            position = self.folder_button.mapToGlobal(
                QPoint(0, self.folder_button.height())
            )

        menu.exec(position)

    def clear_project(self):

        self.project_root = None
        self.tree.collapseAll()
        self.tree.clearSelection()
        self.tree.hide()
        self.project_header.setText("PROJECT")

    def set_project(self, folder):
        folder = str(Path(folder).resolve())
        self.project_root = folder

        self.tree.collapseAll()

        root_index = self.model.setRootPath(folder)
        self.tree.setRootIndex(root_index)
        self.project_header.setText(Path(folder).name.upper())

        self.tree.show()

    def open_project_file(self, index):
        path = self.model.filePath(index)

        if Path(path).is_file():
            self.file_requested.emit(path)

    def open_working_file(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)

        if path:
            self.file_requested.emit(path)

    # ==========================================
    # DUPLICATE FILENAME DISAMBIGUATION
    # ==========================================

    def get_folder_label(self, path, documents):
        file_path = Path(path)

        duplicates = [Path(other) for other in documents if other != path and Path(other).name.casefold() == file_path.name.casefold()]

        parts = file_path.parent.parts

        for depth in range(1, len(parts) + 1):
            suffix = parts[-depth:]

            unique = all(tuple(part.casefold() for part in other.parent.parts[-depth:]) != tuple(part.casefold() for part in suffix) for other in duplicates)

            if unique:
                return str(Path(*suffix))

        return str(file_path.parent)

    def get_folder_color(self, path):

        folder = str(Path(path).resolve().parent)

        if folder not in self.folder_colors:
            index = len(self.folder_colors) % len(FOLDER_COLORS)
            self.folder_colors[folder] = FOLDER_COLORS[index]

        return self.folder_colors[folder]

    # ==========================================
    # WORKING FILES OPERATIONS
    # ==========================================

    def refresh_working_files(self, documents, active_path=None):

        scroll_position = self.working_files.verticalScrollBar().value()

        self.working_files.clear()

        names = Counter(Path(path).name.casefold() for path in documents)

        sorted_documents = sorted(documents.items(), key=lambda entry: (Path(entry[0]).name.casefold(), str(entry[0]).casefold(), str(entry[0])))

        for path, editor in sorted_documents:

            duplicate = names[Path(path).name.casefold()] > 1
            modified = editor.document().isModified()

            folder_label = self.get_folder_label(path, documents) if duplicate else None
            folder_color = self.get_folder_color(path)

            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, path)

            widget = WorkingFileItem(path, duplicate, modified, folder_label, folder_color, active=path == active_path)
            widget.close_requested.connect(self.file_close_requested.emit)

            self.working_files.addItem(item)
            item.setSizeHint(widget.sizeHint())
            self.working_files.setItemWidget(item, widget)

            if path == active_path:
                self.working_files.setCurrentItem(item)

        self.working_files.verticalScrollBar().setValue(scroll_position)
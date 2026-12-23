from pathlib import Path
from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


FILE_ICONS = {
    ".py": ("Py", "#61AFEF"),
    ".pyw": ("Py", "#61AFEF"),
    ".js": ("JS", "#E5C07B"),
    ".jsx": ("JS", "#E5C07B"),
    ".ts": ("TS", "#61AFEF"),
    ".tsx": ("TS", "#61AFEF"),
    ".ini": ("⚙", "#AD8BC9"),
    ".cfg": ("⚙", "#AD8BC9"),
    ".conf": ("⚙", "#AD8BC9"),
    ".html": ("<>", "#E06C75"),
    ".htm": ("<>", "#E06C75"),
    ".css": ("#", "#61AFEF"),
    ".scss": ("#", "#C678DD"),
    ".json": ("{}", "#E5C07B"),
    ".xml": ("<>", "#98C379"),
    ".yaml": ("Y", "#C678DD"),
    ".yml": ("Y", "#C678DD"),
    ".md": ("M", "#C6C6C6"),
    ".txt": ("T", "#AAAAAA"),
    ".str": ("T", "#98C379"),
    ".c": ("C", "#61AFEF"),
    ".cpp": ("C+", "#61AFEF"),
    ".h": ("H", "#AD8BC9"),
    ".hpp": ("H+", "#AD8BC9"),
    ".java": ("J", "#E06C75"),
    ".swift": ("S", "#D19A66"),
    ".rs": ("R", "#D19A66"),
    ".go": ("Go", "#56B6C2"),
    ".sh": (">_", "#98C379"),
    ".sql": ("DB", "#C678DD"),
    ".lua": ("L", "#809EE0"),
    ".php": ("P", "#AD8BC9"),
    ".w3d": ("3D", "#56B6C2"),
    ".big": ("B", "#C6C6C6")
}


class FileIcon(QLabel):

    def __init__(self, path, parent=None):
        super().__init__(parent)

        extension = Path(path).suffix.lower()
        symbol, color = FILE_ICONS.get(extension, ("▪", "#888888"))

        self.setText(symbol)
        self.setFixedSize(18, 18)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        font = QFont("Menlo")
        font.setPixelSize(10)
        font.setBold(True)

        self.setFont(font)
        self.setStyleSheet(f"color: {color}; background: transparent; border: none;")
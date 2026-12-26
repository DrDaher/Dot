from pathlib import Path
from functools import lru_cache
import sys

from PySide6.QtWidgets import QLabel, QFileIconProvider
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, QSize


FILE_ICONS = {
    ".py": "python",
    ".pyw": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".ini": "settings",
    ".cfg": "settings",
    ".conf": "settings",
    ".config": "settings",
    ".editorconfig": "editorconfig",
    ".toml": "toml",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "sass",
    ".json": "json",
    ".xml": "xml",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".md": "markdown",
    ".txt": "document",
    ".str": "document",
    ".c": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".h": "h",
    ".hpp": "h",
    ".java": "java",
    ".swift": "swift",
    ".rs": "rust",
    ".go": "go",
    ".sh": "console",
    ".sql": "database",
    ".lua": "lua",
    ".php": "php",
    ".pdf": "pdf",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".svg": "image",
    ".dds": "image",
    ".tga": "image",
    ".w3d": "3d",
    ".big": "zip",
    ".mix": "zip",
    ".zip": "zip",
}


def icon_directory():
    if getattr(sys, "frozen", False):
        return (
            Path(sys.executable).resolve().parent.parent
            / "Resources" / "material"
        )

    return (
        Path(__file__).resolve().parent
        / "resource" / "icons" / "material"
    )


@lru_cache(maxsize=128)
def load_icon(name):
    path = icon_directory() / f"{name}.svg"

    if not path.is_file():
        path = icon_directory() / "document.svg"

    return QIcon(str(path))


def get_file_icon(path):
    file_path = Path(path)
    filename = file_path.name.lower()

    if filename in (".gitignore", ".gitattributes"):
        return load_icon("git")

    if filename == ".editorconfig":
        return load_icon("editorconfig")

    if filename.startswith("license"):
        return load_icon("license")

    name = FILE_ICONS.get(
        file_path.suffix.lower(),
        "document"
    )

    return load_icon(name)


class FileIcon(QLabel):

    def __init__(self, path, parent=None):
        super().__init__(parent)

        self.setFixedSize(18, 18)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        icon = get_file_icon(path)

        self.setPixmap(
            icon.pixmap(
                QSize(16, 16),
                self.devicePixelRatioF()
            )
        )

        self.setStyleSheet(
            "background: transparent; border: none;"
        )


@lru_cache(maxsize=1)
def get_folder_icon():
    icon = QIcon()

    icon.addFile(
        str(icon_directory() / "folder.svg"),
        QSize(),
        QIcon.Mode.Normal,
        QIcon.State.Off
    )

    icon.addFile(
        str(icon_directory() / "folder-open.svg"),
        QSize(),
        QIcon.Mode.Normal,
        QIcon.State.On
    )

    return icon


class MaterialIconProvider(QFileIconProvider):

    def icon(self, item):

        if isinstance(item, QFileIconProvider.IconType):

            if item == QFileIconProvider.IconType.Folder:
                return get_folder_icon()

            if item == QFileIconProvider.IconType.File:
                return load_icon("document")

            return super().icon(item)

        if item.isDir():
            return get_folder_icon()

        return get_file_icon(item.filePath())

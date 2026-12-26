
from pathlib import Path

from PySide6.QtGui import QColor, QFont

from PySide6.QtWidgets import (
    QWidget,
    QTabWidget,
    QFontComboBox,
    QComboBox,
    QSpinBox,
    QColorDialog,
    QFormLayout
)

from editor import DotEditor

from editor_preferences import (
    DEFAULT_FONT,
    DEFAULT_SIZE,
    DEFAULT_COLORS,
    COLOR_LABELS,
    load_editor_preferences,
    apply_editor_font
)

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QFrame,
    QMessageBox
)

ACCENT = "#C62828"


class SettingsDialog(QDialog):

    def __init__(self, window):
        super().__init__(window)

        self.main_window = window

        self.setWindowTitle("Preferences")
        self.setModal(True)
        self.setMinimumWidth(620)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("preferencesTabs")
        self.tabs.setDocumentMode(False)
        self.tabs.tabBar().setExpanding(False)
        self.tabs.tabBar().setDrawBase(False)
        layout.addWidget(self.tabs)

        self.create_editor_tab()

        layout.addSpacing(6)

        buttons = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)

        save_button = QPushButton("Save")
        save_button.setDefault(True)
        save_button.clicked.connect(self.save_settings)

        save_button.setObjectName("primaryDialogButton")

        buttons.addStretch(1)
        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)


    def create_editor_tab(self):

        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        family, size, colors = load_editor_preferences(
            self.main_window.settings
        )

        self.editor_colors = dict(colors)
        self.color_buttons = {}

        heading = QLabel("EDITOR APPEARANCE")
        heading.setStyleSheet(
            f"color: {ACCENT}; font-weight: bold;"
        )
        layout.addWidget(heading)

        form = QFormLayout()
        form.setSpacing(8)

        self.editor_font = QFontComboBox()
        self.editor_font.setFontFilters(
            QFontComboBox.FontFilter.MonospacedFonts
        )
        self.editor_font.setCurrentFont(QFont(family))

        self.editor_size = QSpinBox()
        self.editor_size.setRange(8, 32)
        self.editor_size.setSuffix(" px")
        self.editor_size.setValue(size)

        form.addRow("Font family", self.editor_font)
        form.addRow("Font size", self.editor_size)

        self.syntax_mode = QComboBox()
        self.syntax_mode.addItems(["Colour", "Monochrome"])

        monochrome = self.main_window.settings.value(
            "editor/monochrome", False, type=bool
        )

        self.syntax_mode.setCurrentIndex(
            1 if monochrome else 0
        )

        form.addRow("Syntax highlighting", self.syntax_mode)

        for key, label in COLOR_LABELS.items():
            button = QPushButton()
            button.setMinimumWidth(120)

            button.clicked.connect(
                lambda checked=False, name=key:
                    self.choose_editor_color(name)
            )

            self.color_buttons[key] = button
            form.addRow(label, button)
            self.update_color_button(key)

        layout.addLayout(form)

        layout.addWidget(QLabel("Live Preview"))

        self.editor_sample = DotEditor()
        self.editor_sample.setReadOnly(True)
        self.editor_sample.setMinimumHeight(180)

        self.editor_sample.setPlainText(
            chr(10).join([
                "; Vehicle configuration",
                "Object ExampleVehicle",
                "  DisplayName = Example",
                "  MaxHealth = 500",
                "  Speed = 45 ; Movement speed",
                "End"
            ])
        )

        self.editor_sample.set_language("preview.ini")
        self.sample_highlighter = self.editor_sample.highlighter

        layout.addWidget(self.editor_sample, 1)

        defaults = QPushButton("Restore Editor Defaults")
        defaults.clicked.connect(self.restore_editor_defaults)

        row = QHBoxLayout()
        row.addWidget(defaults)
        row.addStretch(1)

        layout.addLayout(row)

        self.editor_font.currentFontChanged.connect(
            self.update_editor_sample
        )
        self.editor_size.valueChanged.connect(
            self.update_editor_sample
        )

        self.syntax_mode.currentIndexChanged.connect(
            self.update_editor_sample
        )

        self.tabs.addTab(tab, "Editor")
        self.update_editor_sample()

    def update_color_button(self, key):

        color = QColor(self.editor_colors[key])

        luminance = (
            0.2126 * color.red()
            + 0.7152 * color.green()
            + 0.0722 * color.blue()
        )

        foreground = (
            "#202020" if luminance > 140 else "#FFFFFF"
        )

        button = self.color_buttons[key]
        button.setText(color.name().upper())

        button.setStyleSheet(
            f"QPushButton {{"
            f"background-color: {color.name()};"
            f"color: {foreground};"
            "border: 1px solid #555555;"
            "border-radius: 4px;"
            "padding: 5px 12px;"
            "font-weight: bold;"
            "}"
        )

    def choose_editor_color(self, key):

        color = QColorDialog.getColor(
            QColor(self.editor_colors[key]),
            self,
            COLOR_LABELS[key]
        )

        if color.isValid():
            self.editor_colors[key] = color.name().upper()
            self.update_color_button(key)
            self.update_editor_sample()

    def update_editor_sample(self, *args):

        apply_editor_font(
            self.editor_sample,
            self.editor_font.currentFont().family(),
            self.editor_size.value()
        )

        self.editor_sample.update_line_number_width()
        self.editor_sample.reset_caret()

        self.sample_highlighter.set_colors(
            self.editor_colors
        )

        monochrome = self.syntax_mode.currentIndex() == 1

        self.sample_highlighter.set_monochrome(monochrome)

        for button in self.color_buttons.values():
            button.setEnabled(not monochrome)

    def restore_editor_defaults(self):

        self.editor_colors = dict(DEFAULT_COLORS)

        self.editor_font.setCurrentFont(
            QFont(DEFAULT_FONT)
        )

        self.editor_size.setValue(DEFAULT_SIZE)
        self.syntax_mode.setCurrentIndex(0)

        for key in self.editor_colors:
            self.update_color_button(key)

        self.update_editor_sample()

    def save_editor_preferences(self):

        settings = self.main_window.settings

        settings.setValue(
            "editor/font_family",
            self.editor_font.currentFont().family()
        )

        settings.setValue(
            "editor/font_size",
            self.editor_size.value()
        )

        settings.setValue(
            "editor/monochrome",
            self.syntax_mode.currentIndex() == 1
        )

        for key, color in self.editor_colors.items():
            settings.setValue(
                f"editor/colors/{key}",
                color
            )

        settings.sync()
        self.main_window.workspace.apply_editor_preferences()

    def save_settings(self):

        self.save_editor_preferences()
        self.accept()

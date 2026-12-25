import re
from sidebar import DiamondDivider
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit
from PySide6.QtGui import QTextCursor, QColor, QShortcut, QKeySequence
from PySide6.QtCore import Qt, QTimer

from search import SearchEngine
from theme import SEARCH_STYLE, SEARCH_MATCH, SEARCH_MATCH_FOREGROUND, SEARCH_ACTIVE_MATCH, SEARCH_ACTIVE_FOREGROUND


class SearchPanel(QWidget):

    def __init__(self, workspace):

        super().__init__(workspace)

        self.workspace = workspace
        self.editor = None
        self.matches = []
        self.match_ranges = []
        self.active_index = -1
        self.replacing = False

        self.setObjectName("searchPanel")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(SEARCH_STYLE)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(6, 5, 6, 0)
        outer_layout.setSpacing(3)
        self.container = QWidget()
        self.container.setObjectName("searchContainer")
        self.container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(8, 5, 8, 5)
        layout.setSpacing(3)
        outer_layout.addWidget(self.container)
        self.divider = DiamondDivider()
        outer_layout.addWidget(self.divider)

        # ==========================================
        # FIND ROW
        # ==========================================

        find_layout = QHBoxLayout()
        find_layout.setSpacing(5)

        find_label = QLabel("Find:")
        find_label.setFixedWidth(65)

        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Find in document")

        self.case_button = self.create_button("Aa", "Match Case", True)
        self.word_button = self.create_button("Ab", "Match Whole Word", True)
        self.regex_button = self.create_button(".*", "Regular Expression", True)

        self.counter = QLabel("0 matches")
        self.counter.setMinimumWidth(100)
        self.counter.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.previous_button = self.create_button("←", "Previous Match")
        self.next_button = self.create_button("→", "Next Match")
        self.close_button = self.create_button("×", "Close Search")

        find_layout.addWidget(find_label)
        find_layout.addWidget(self.find_input, 1)
        find_layout.addWidget(self.case_button)
        find_layout.addWidget(self.word_button)
        find_layout.addWidget(self.regex_button)
        find_layout.addWidget(self.counter)
        find_layout.addWidget(self.previous_button)
        find_layout.addWidget(self.next_button)
        find_layout.addWidget(self.close_button)

        layout.addLayout(find_layout)

        # ==========================================
        # REPLACE ROW
        # ==========================================

        self.replace_row = QWidget()

        replace_layout = QHBoxLayout(self.replace_row)
        replace_layout.setContentsMargins(0, 0, 0, 0)
        replace_layout.setSpacing(5)

        replace_label = QLabel("Replace:")
        replace_label.setFixedWidth(65)

        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Replacement text")

        self.replace_button = self.create_button("Replace", "Replace Current Match")
        self.replace_all_button = self.create_button("Replace All", "Replace All Matches")

        replace_layout.addWidget(replace_label)
        replace_layout.addWidget(self.replace_input, 1)
        replace_layout.addWidget(self.replace_button)
        replace_layout.addWidget(self.replace_all_button)

        layout.addWidget(self.replace_row)

        # ==========================================
        # SIGNALS
        # ==========================================

        self.find_input.textChanged.connect(self.refresh_search)
        self.find_input.returnPressed.connect(self.find_next)

        self.case_button.toggled.connect(self.refresh_search)
        self.word_button.toggled.connect(self.refresh_search)
        self.regex_button.toggled.connect(self.refresh_search)

        self.previous_button.clicked.connect(self.find_previous)
        self.next_button.clicked.connect(self.find_next)

        self.close_button.clicked.connect(self.close_panel)

        self.replace_button.clicked.connect(self.replace_current)
        self.replace_all_button.clicked.connect(self.replace_all)
        self.replace_input.returnPressed.connect(self.replace_current)

        self.workspace.active_document_changed.connect(self.document_changed)

        self.previous_shortcut = QShortcut(
            QKeySequence("Shift+Return"), self.find_input
        )
        self.previous_shortcut.setContext(
            Qt.ShortcutContext.WidgetShortcut
        )
        self.previous_shortcut.activated.connect(self.find_previous)

        self.escape_shortcut = QShortcut(QKeySequence("Esc"), self)
        self.escape_shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        self.escape_shortcut.activated.connect(self.close_panel)

        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(120)
        self.search_timer.timeout.connect(self.refresh_search)

        self.replace_row.show()
        self.hide()

    # ==========================================
    # BUTTON FACTORY
    # ==========================================

    def create_button(self, text, tooltip, checkable=False):

        button = QPushButton(text)
        button.setToolTip(tooltip)
        button.setCheckable(checkable)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        return button

    # ==========================================
    # PANEL OPERATIONS
    # ==========================================

    def open_panel(self, replace=False):

        editor = self.workspace.current_editor()

        if editor is None:
            return

        selected = editor.textCursor().selectedText()

        self.show()
        self.document_changed()

        if selected and "\u2029" not in selected:
            self.find_input.setText(selected)

        self.refresh_search()

        self.find_input.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.find_input.selectAll()

    def close_panel(self):

        self.search_timer.stop()
        self.hide()

        self.matches = []
        self.match_ranges = []
        self.active_index = -1

        self.update_buttons()

        if self.editor is not None:
            self.editor.set_search_selections([])
            self.editor.setFocus()

    def document_changed(self):

        self.search_timer.stop()

        new_editor = self.workspace.current_editor()

        if self.editor is not new_editor:

            old_editor = self.editor
            self.editor = None

            if old_editor is not None:

                try:
                    old_editor.textChanged.disconnect(self.schedule_search)
                    old_editor.set_search_selections([])

                except (RuntimeError, TypeError):
                    pass

            self.editor = new_editor

            if self.editor is not None:
                self.editor.textChanged.connect(self.schedule_search)

        self.matches = []
        self.match_ranges = []
        self.active_index = -1

        if self.isVisible():
            self.refresh_search()

    def schedule_search(self):

        if self.isVisible() and not self.replacing:
            self.search_timer.start()

    # ==========================================
    # SEARCH ENGINE
    # ==========================================

    def refresh_search(self, *_):

        self.search_timer.stop()

        if not self.isVisible():
            return

        self.matches = []
        self.match_ranges = []
        self.active_index = -1

        if self.editor is None:
            self.counter.setText("No document")
            self.update_buttons()
            return

        text = self.editor.toPlainText()
        query = self.find_input.text()

        try:
            pattern = SearchEngine.compile_pattern(query, self.case_button.isChecked(), self.word_button.isChecked(), self.regex_button.isChecked())
            self.matches = SearchEngine.find_matches(text, pattern)

        except re.error:
            self.counter.setText("Invalid regex")
            self.editor.set_search_selections([])
            self.update_buttons()
            return

        # Convert Python positions to Qt UTF-16 positions

        position_map = [0]

        for character in text:
            position_map.append(position_map[-1] + (2 if ord(character) > 0xFFFF else 1))

        self.match_ranges = [(position_map[match.start()], position_map[match.end()]) for match in self.matches]

        if self.matches:
            cursor_position = self.editor.textCursor().selectionStart()
            self.active_index = next((index for index, (start, end) in enumerate(self.match_ranges) if start <= cursor_position < end or start >= cursor_position), 0)

        if self.matches:
            self.reveal_match()
        else:
            self.update_highlights()

        self.update_buttons()

    # ==========================================
    # MATCH HIGHLIGHTING
    # ==========================================

    def update_highlights(self):

        if self.editor is None:
            return

        selections = []

        for index, (start, end) in enumerate(self.match_ranges):

            selection = QTextEdit.ExtraSelection()

            selection.cursor = QTextCursor(self.editor.document())
            selection.cursor.setPosition(start)
            selection.cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)

            if index == self.active_index:
                selection.format.setBackground(QColor(SEARCH_ACTIVE_MATCH))
                selection.format.setForeground(QColor(SEARCH_ACTIVE_FOREGROUND))

            else:
                selection.format.setBackground(QColor(SEARCH_MATCH))
                selection.format.setForeground(QColor(SEARCH_MATCH_FOREGROUND))

            selections.append(selection)

        positions = [start for start, end in self.match_ranges]

        self.editor.set_search_selections(selections, positions, self.active_index)

        if self.matches:
            self.counter.setText(f"{self.active_index + 1} of {len(self.matches)}")

        else:
            self.counter.setText("0 matches")


    def update_buttons(self):

        available = self.editor is not None and bool(self.matches)

        self.previous_button.setEnabled(available)
        self.next_button.setEnabled(available)
        self.replace_button.setEnabled(available)
        self.replace_all_button.setEnabled(available)

        # ==========================================
    # MATCH NAVIGATION
    # ==========================================

    def reveal_match(self):

        if self.editor is None or self.active_index < 0:
            return

        start, end = self.match_ranges[self.active_index]

        cursor = QTextCursor(self.editor.document())
        cursor.setPosition(start)

        self.editor.setTextCursor(cursor)
        self.editor.centerCursor()

        self.update_highlights()

    def find_next(self):

        if not self.isVisible():
            self.open_panel()
            return

        if self.search_timer.isActive():
            self.refresh_search()

        if not self.matches:
            return

        self.active_index = (self.active_index + 1) % len(self.matches)
        self.reveal_match()

    def find_previous(self):

        if not self.isVisible():
            self.open_panel()
            return

        if self.search_timer.isActive():
            self.refresh_search()

        if not self.matches:
            return

        self.active_index = (self.active_index - 1) % len(self.matches)
        self.reveal_match()

    # ==========================================
    # REPLACE CURRENT
    # ==========================================

    def replace_current(self):

        if not self.isVisible():
            self.open_panel(True)
            return

        if self.search_timer.isActive():
            self.refresh_search()

        if self.editor is None or self.active_index < 0:
            return

        match = self.matches[self.active_index]
        start, end = self.match_ranges[self.active_index]

        try:
            replacement = SearchEngine.replacement_text(match, self.replace_input.text(), self.regex_button.isChecked())

        except (re.error, IndexError):
            self.counter.setText("Invalid replacement")
            return

        self.replacing = True

        cursor = QTextCursor(self.editor.document())
        cursor.beginEditBlock()

        try:
            cursor.setPosition(start)
            cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
            cursor.insertText(replacement)

            self.editor.setTextCursor(cursor)

        finally:
            cursor.endEditBlock()
            self.replacing = False

        self.refresh_search()

    # ==========================================
    # REPLACE ALL
    # ==========================================

    def replace_all(self):

        if not self.isVisible():
            self.open_panel(True)
            return

        if self.search_timer.isActive():
            self.refresh_search()

        if self.editor is None or not self.matches:
            return

        try:
            replacements = [SearchEngine.replacement_text(match, self.replace_input.text(), self.regex_button.isChecked()) for match in self.matches]

        except (re.error, IndexError):
            self.counter.setText("Invalid replacement")
            return

        count = len(replacements)

        self.replacing = True

        cursor = QTextCursor(self.editor.document())
        cursor.beginEditBlock()

        try:
            for (start, end), replacement in reversed(list(zip(self.match_ranges, replacements))):
                cursor.setPosition(start)
                cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
                cursor.insertText(replacement)

        finally:
            cursor.endEditBlock()
            self.replacing = False

        self.refresh_search()
        self.counter.setText(f"{count} replaced")

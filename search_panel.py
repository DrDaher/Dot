import re

from PySide6.QtCore import Qt, QEvent, QPointF
from PySide6.QtGui import QAction, QIcon, QPixmap, QPainter, QPen, QColor, QTextCursor, QShortcut, QKeySequence
from PySide6.QtWidgets import (
    QWidget, QGridLayout, QHBoxLayout, QLineEdit,
    QPushButton, QCheckBox, QLabel, QStyle, QTextEdit, QSizePolicy
)


class CircularButton(QPushButton):

    def __init__(self, symbol, parent=None):
        super().__init__(parent)

        self.symbol = symbol
        self.setFixedSize(18, 18)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center = QPointF(
            self.width() / 2,
            self.height() / 2
        )

        if not self.isEnabled():
            color = QColor("#555555")
        elif self.isDown():
            color = QColor("#C62828")
        elif self.underMouse():
            color = QColor("#FFFFFF")
        else:
            color = QColor("#AAAAAA")

        painter.setPen(QPen(color, 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(center, 7.5, 7.5)

        pen = QPen(color, 1.5)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)

        x = center.x()
        y = center.y()

        if self.symbol == "previous":
            painter.drawLine(
                QPointF(x + 1.5, y - 3),
                QPointF(x - 1.5, y)
            )
            painter.drawLine(
                QPointF(x - 1.5, y),
                QPointF(x + 1.5, y + 3)
            )

        elif self.symbol == "next":
            painter.drawLine(
                QPointF(x - 1.5, y - 3),
                QPointF(x + 1.5, y)
            )
            painter.drawLine(
                QPointF(x + 1.5, y),
                QPointF(x - 1.5, y + 3)
            )

        elif self.symbol == "close":
            painter.drawLine(
                QPointF(x - 2.5, y - 2.5),
                QPointF(x + 2.5, y + 2.5)
            )
            painter.drawLine(
                QPointF(x + 2.5, y - 2.5),
                QPointF(x - 2.5, y + 2.5)
            )

        painter.end()


class CircularActionButton(QPushButton):

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(24)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if not self.isEnabled():
            color = QColor("#555555")
        elif self.isDown():
            color = QColor("#C62828")
        elif self.underMouse():
            color = QColor("#FFFFFF")
        else:
            color = QColor("#AAAAAA")

        center = QPointF(9, self.height() / 2)

        painter.setPen(QPen(color, 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(center, 6.5, 6.5)

        painter.setFont(self.font())
        painter.drawText(
            22, 0, self.width() - 22, self.height(),
            Qt.AlignmentFlag.AlignVCenter
            | Qt.AlignmentFlag.AlignLeft,
            self.text()
        )

        painter.end()


class SearchPanel(QWidget):

    def __init__(self, workspace):
        super().__init__(workspace)

        self.workspace = workspace
        self.match_ranges = []
        self.active_index = -1
        self.editor = None

        self.setObjectName("floatingSearch")
        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground, True
        )

        self.setStyleSheet("""
            QWidget#floatingSearch {
                background: #1E1E1E;
                border: none;
                border-bottom: 1px solid #383838;
            }

            QLineEdit {
                background: #181818;
                color: #DDDDDD;
                border: 1px solid #383838;
                border-radius: 12px;
                padding: 3px 10px;
                font-size: 12px;
            }

            QLineEdit:focus {
                border: 1px solid #666666;
            }

            QPushButton {
                background: #303030;
                color: #DDDDDD;
                border: none;
                border-radius: 5px;
                padding: 0px 10px;
                font-size: 12px;
            }

            QPushButton:hover {
                background: #424242;
            }

            QCheckBox {
                color: #DDDDDD;
                font-size: 12px;
                spacing: 5px;
            }
        """)

        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(8, 4, 14, 4)
        self.grid.setHorizontalSpacing(5)
        self.grid.setVerticalSpacing(3)
        self.grid.setColumnStretch(0, 1)

        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Search")
        self.find_input.setClearButtonEnabled(True)
        self.find_input.setFixedHeight(24)

        pixmap = QPixmap(32, 32)
        pixmap.setDevicePixelRatio(2)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#999999"), 1.3))
        painter.drawEllipse(2, 2, 9, 9)
        painter.drawLine(10, 10, 14, 14)
        painter.end()

        icon = QIcon(pixmap)

        self.search_icon = QAction(icon, "", self.find_input)
        self.find_input.addAction(
            self.search_icon,
            QLineEdit.ActionPosition.LeadingPosition
        )

        self.counter = QLabel("", self.find_input)
        self.counter.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.counter.setStyleSheet(
            "color: #999999; background: transparent;"
            "font-size: 11px; border: none;"
        )
        self.counter.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )
        self.search_options = QWidget(self.find_input)

        options_layout = QHBoxLayout(self.search_options)
        options_layout.setContentsMargins(0, 0, 0, 0)
        options_layout.setSpacing(3)

        self.case_button = QPushButton("Aa")
        self.word_button = QPushButton("Ab")
        self.regex_button = QPushButton(".*")

        self.case_button.setToolTip("Match Case")
        self.word_button.setToolTip("Match Whole Word")
        self.regex_button.setToolTip("Use Regular Expression")

        option_style = '''
            QPushButton {
                background: transparent;
                border: none;
                color: #888888;
                padding: 0;
                font-size: 11px;
            }

            QPushButton:hover {
                color: #DDDDDD;
            }

            QPushButton:checked {
                color: #C62828;
            }
        '''

        for button in (
            self.case_button,
            self.word_button,
            self.regex_button
        ):
            button.setCheckable(True)
            button.setFixedSize(22, 20)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.setStyleSheet(option_style)
            options_layout.addWidget(button)

        self.search_options.setFixedSize(72, 20)
        self.find_input.setTextMargins(0, 0, 148, 0)


        self.previous_button = CircularButton("previous")
        self.next_button = CircularButton("next")
        self.done_button = CircularButton("close")
        self.replace_checkbox = QCheckBox("Replace")
        self.replace_checkbox.setStyleSheet("""
            QCheckBox {
                spacing: 5px;
                color: #DDDDDD;
                font-size: 12px;
            }

            QCheckBox::indicator {
                width: 13px;
                height: 13px;
                border-radius: 7px;
                border: 1px solid #AAAAAA;
                background: #1E1E1E;
            }

            QCheckBox::indicator:checked {
                border: 1px solid #DDDDDD;
                background: qradialgradient(
                    cx: 0.5, cy: 0.5, radius: 0.5,
                    fx: 0.5, fy: 0.5,
                    stop: 0 #FF5555,
                    stop: 0.45 #C62828,
                    stop: 0.52 #C62828,
                    stop: 0.58 #1E1E1E,
                    stop: 1 #1E1E1E
                );
            }
        """)

        self.previous_button.setToolTip("Previous match")
        self.next_button.setToolTip("Next match")
        self.done_button.setToolTip("Close search")

        navigation = QWidget()
        navigation_layout = QHBoxLayout(navigation)
        navigation_layout.setContentsMargins(0, 0, 0, 0)
        navigation_layout.setSpacing(5)

        navigation_layout.addWidget(self.previous_button)
        navigation_layout.addWidget(self.next_button)
        navigation_layout.addWidget(self.done_button)


        self.search_controls = QWidget()
        self.search_controls.setFixedWidth(180)
        self.search_controls.setFixedHeight(24)

        controls_layout = QHBoxLayout(self.search_controls)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        controls_layout.setSpacing(9)

        controls_layout.addWidget(navigation)
        controls_layout.addWidget(
            self.replace_checkbox,
            0,
            Qt.AlignmentFlag.AlignVCenter
        )
        controls_layout.addStretch()

        self.grid.addWidget(self.find_input, 0, 0)
        self.grid.addWidget(self.search_controls, 0, 1)

        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Replace with")
        self.replace_input.setClearButtonEnabled(True)
        self.replace_input.setFixedHeight(24)

        clear_pixmap = QPixmap(36, 36)
        clear_pixmap.setDevicePixelRatio(2)
        clear_pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(clear_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(QPen(QColor("#AAAAAA"), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(9, 9), 7, 7)

        pen = QPen(QColor("#DDDDDD"), 1.4)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)

        painter.drawLine(QPointF(6.5, 6.5), QPointF(11.5, 11.5))
        painter.drawLine(QPointF(11.5, 6.5), QPointF(6.5, 11.5))
        painter.end()

        clear_icon = QIcon(clear_pixmap)

        for field in (self.find_input, self.replace_input):
            for action in field.findChildren(QAction):
                if action.objectName() == "_q_qlineeditclearaction":
                    action.setIcon(clear_icon)


        self.replace_button = CircularActionButton("Replace")
        self.replace_all_button = CircularActionButton("Replace All")

        action_style = '''
            QPushButton {
                background: transparent;
                border: none;
                color: #DDDDDD;
                padding: 0 3px;
                font-size: 12px;
            }

            QPushButton:hover {
                color: #FFFFFF;
            }

            QPushButton:pressed {
                color: #C62828;
            }

            QPushButton:disabled {
                color: #666666;
            }
        '''

        self.replace_button.setMinimumWidth(78)
        self.replace_all_button.setMinimumWidth(96)

        for button in (
            self.replace_button,
            self.replace_all_button
        ):
            button.setFixedHeight(24)
            button.setStyleSheet(action_style)
            button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            button.setEnabled(False)

        self.replace_controls = QWidget()
        self.replace_controls.setFixedWidth(180)
        self.replace_controls.setFixedHeight(24)

        replace_layout = QHBoxLayout(self.replace_controls)
        replace_layout.setContentsMargins(0, 0, 0, 0)
        replace_layout.setSpacing(5)

        replace_layout.addWidget(
            self.replace_button,
            0,
            Qt.AlignmentFlag.AlignVCenter
        )
        replace_layout.addWidget(
            self.replace_all_button,
            0,
            Qt.AlignmentFlag.AlignVCenter
        )

        self.grid.addWidget(self.replace_input, 1, 0)
        self.grid.addWidget(self.replace_controls, 1, 1)

        self.replace_widgets = (
            self.replace_input,
            self.replace_controls
        )

        for widget in self.replace_widgets:
            widget.hide()

        self.replace_checkbox.toggled.connect(
            self.toggle_replace_row
        )

        self.done_button.clicked.connect(
            self.close_panel
        )

        self.replace_button.clicked.connect(self.replace_current)
        self.replace_all_button.clicked.connect(self.replace_all)

        self.previous_button.clicked.connect(self.find_previous)
        self.next_button.clicked.connect(self.find_next)

        self.find_input.returnPressed.connect(self.find_next)

        self.previous_shortcut = QShortcut(
            QKeySequence("Shift+Return"), self.find_input
        )
        self.previous_shortcut.setContext(
            Qt.ShortcutContext.WidgetShortcut
        )
        self.previous_shortcut.activated.connect(
            self.find_previous
        )

        for button in (
            self.case_button,
            self.word_button,
            self.regex_button
        ):
            button.toggled.connect(self.refresh_matches)

        self.find_input.textChanged.connect(self.refresh_matches)
        self.workspace.active_document_changed.connect(
            self.document_changed
        )

        self.previous_button.setEnabled(False)
        self.next_button.setEnabled(False)

        self.hide()

    def document_changed(self):
        editor = self.workspace.current_editor()

        if self.editor is not editor:
            if self.editor is not None:
                try:
                    self.editor.viewport().removeEventFilter(self)
                    self.editor.set_search_inset(0)
                    self.editor.set_search_outlines([])
                    self.editor.set_search_gutter([])
                    self.editor.set_search_selections([])
                    self.editor.textChanged.disconnect(
                        self.refresh_matches
                    )
                except (RuntimeError, TypeError):
                    pass

            self.editor = editor

            if self.editor is None:
                self.close_panel()

            if self.editor is not None:
                self.editor.viewport().installEventFilter(self)
                self.editor.textChanged.connect(
                    self.refresh_matches
                )

        if self.editor is not None:
            self.editor.set_search_inset(
                self.height() if self.isVisible() else 0
            )

        self.refresh_matches()

    def eventFilter(self, watched, event):
        if (
            self.isVisible()
            and self.editor is not None
            and watched is self.editor.viewport()
            and event.type() == QEvent.Type.MouseButtonPress
        ):
            self.deactivate_match()

        return super().eventFilter(watched, event)

    def deactivate_match(self):
        if self.editor is None or self.active_index == -1:
            return

        self.active_index = -1

        self.editor.set_search_selections([])
        self.editor.set_search_outlines(self.match_ranges)
        self.editor.set_search_gutter(self.match_ranges)

        self.counter.setText(str(len(self.match_ranges)))

    def refresh_matches(self, *_):
        if getattr(self, "_replacing", False):
            return

        self.match_ranges = []
        self.active_index = -1

        query = self.find_input.text()

        if self.isVisible() and self.editor is not None and query:
            text = self.editor.toPlainText()

            positions = None

            if re.search(r"[\U00010000-\U0010FFFF]", text):
                positions = [0]

                for character in text:
                    positions.append(
                        positions[-1] + (2 if ord(character) > 0xFFFF else 1)
                    )

            pattern = (
                query if self.regex_button.isChecked()
                else re.escape(query)
            )

            if self.word_button.isChecked():
                pattern = r"(?<!\w)(?:" + pattern + r")(?!\w)"

            flags = (
                0 if self.case_button.isChecked()
                else re.IGNORECASE
            )

            self.find_input.setToolTip("")

            try:
                matches = re.finditer(pattern, text, flags)

                if positions is None:
                    self.match_ranges = [
                        (m.start(), m.end())
                        for m in matches
                        if m.start() != m.end()
                    ]
                else:
                    self.match_ranges = [
                        (positions[m.start()], positions[m.end()])
                        for m in matches
                        if m.start() != m.end()
                    ]

            except re.error as error:
                self.match_ranges = []
                self.find_input.setToolTip(str(error))

        if self.editor is not None:
            self.editor.set_search_selections([])
            self.editor.set_search_outlines(self.match_ranges)
            self.editor.set_search_gutter(self.match_ranges)

        count = len(self.match_ranges)

        self.counter.setText(str(count) if query else "")
        self.previous_button.setEnabled(bool(count))
        self.next_button.setEnabled(bool(count))

        editable = (
            self.editor is not None
            and not self.editor.isReadOnly()
        )

        self.replace_button.setEnabled(bool(count) and editable)
        self.replace_all_button.setEnabled(bool(count) and editable)


    def toggle_replace_row(self, checked):
        for widget in self.replace_widgets:
            widget.setVisible(checked)

        self.reposition()

        if not checked and self.isVisible():
            self.find_input.setFocus()

    def reposition(self):
        self.grid.setRowMinimumHeight(1, 0)


        height = 61 if self.replace_checkbox.isChecked() else 34

        self.setGeometry(
            0, 0,
            self.workspace.width(),
            height
        )

        if self.isVisible() and self.editor is not None:
            self.editor.set_search_inset(height)

        self.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "counter"):
            self.search_options.move(
                self.find_input.width() - 98,
                (self.find_input.height() - 20) // 2
            )
            self.search_options.raise_()

            self.counter.setGeometry(
                self.find_input.width() - 145,
                0, 44,
                self.find_input.height()
            )

    def open_panel(self, replace=False):
        if self.workspace.current_editor() is None:
            return

        self.replace_checkbox.setChecked(replace)
        self.reposition()
        self.show()
        self.raise_()
        self.find_input.setFocus()
        self.find_input.selectAll()
        self.document_changed()

    def close_panel(self):
        self.hide()

        if self.editor is not None:
            self.editor.set_search_inset(0)

        if self.editor is not None:
            self.editor.set_search_outlines([])
            self.editor.set_search_gutter([])
            self.editor.set_search_selections([])

        editor = self.workspace.current_editor()

        if editor is not None:
            editor.setFocus()

    def update_active_match(self):
        if self.editor is None or not self.match_ranges:
            return

        start, end = self.match_ranges[self.active_index]

        cursor = QTextCursor(self.editor.document())
        cursor.setPosition(start)
        cursor.setPosition(
            end, QTextCursor.MoveMode.KeepAnchor
        )

        selection = QTextEdit.ExtraSelection()
        selection.cursor = cursor
        selection.format.setBackground(QColor("#E5C76B"))
        selection.format.setForeground(QColor("#1E1E1E"))

        outlines = [
            match for index, match in enumerate(self.match_ranges)
            if index != self.active_index
        ]

        self.editor.set_search_outlines(outlines)

        self.editor.set_search_gutter(
            self.match_ranges,
            self.active_index
        )
        self.editor.set_search_selections([selection])

        self.counter.setText(
            f"{self.active_index + 1}/{len(self.match_ranges)}"
        )

        self.editor.reveal_search_match(start, end)
        self.editor.viewport().update()

    def find_next(self):
        if not self.isVisible() or not self.match_ranges:
            return

        self.active_index = (
            self.active_index + 1
        ) % len(self.match_ranges)

        self.update_active_match()

    def find_previous(self):
        if not self.isVisible() or not self.match_ranges:
            return

        if self.active_index == -1:
            self.active_index = len(self.match_ranges) - 1
        else:
            self.active_index = (
                self.active_index - 1
            ) % len(self.match_ranges)

        self.update_active_match()

    def replacement_text(self, start, end):
        replacement = self.replace_input.text()

        if not self.regex_button.isChecked():
            return replacement

        cursor = QTextCursor(self.editor.document())
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)

        matched = cursor.selectedText().replace("\\u2029", "\\n")

        pattern = self.find_input.text()

        flags = (
            0 if self.case_button.isChecked()
            else re.IGNORECASE
        )

        match = re.fullmatch(pattern, matched, flags)

        if match is None:
            return replacement

        return match.expand(replacement)

    def replace_current(self):
        if (
            not self.isVisible()
            or self.editor is None
            or self.editor.isReadOnly()
            or not self.match_ranges
        ):
            return

        if self.active_index < 0:
            self.find_next()
            return

        editor = self.editor
        start, end = self.match_ranges[self.active_index]

        try:
            replacement = self.replacement_text(start, end)
        except re.error as error:
            self.replace_input.setToolTip(str(error))
            return

        self.replace_input.setToolTip("")

        cursor = QTextCursor(editor.document())
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)

        cursor.beginEditBlock()
        cursor.insertText(replacement)
        cursor.endEditBlock()

        next_position = cursor.position()

        self.refresh_matches()

        if self.match_ranges:
            self.active_index = next(
                (
                    index
                    for index, (a, b) in enumerate(self.match_ranges)
                    if a >= next_position
                ),
                0
            )

            self.update_active_match()

        editor.reset_caret()

    def replace_all(self):
        if (
            not self.isVisible()
            or self.editor is None
            or self.editor.isReadOnly()
            or not self.match_ranges
        ):
            return

        editor = self.editor

        try:
            replacements = [
                (start, end, self.replacement_text(start, end))
                for start, end in self.match_ranges
            ]
        except re.error as error:
            self.replace_input.setToolTip(str(error))
            return

        self.replace_input.setToolTip("")

        cursor = QTextCursor(editor.document())

        self._replacing = True
        cursor.beginEditBlock()

        try:
            for start, end, replacement in reversed(replacements):
                cursor.setPosition(start)
                cursor.setPosition(
                    end, QTextCursor.MoveMode.KeepAnchor
                )
                cursor.insertText(replacement)
        finally:
            try:
                cursor.endEditBlock()
            finally:
                self._replacing = False

        self.refresh_matches()
        editor.reset_caret()

from PySide6.QtWidgets import QPlainTextEdit, QWidget, QTextEdit, QApplication
from PySide6.QtGui import QFont, QPainter, QPalette, QTextFormat, QTextCursor, QColor, QPen
from PySide6.QtCore import QRect, QRectF, QSize, Qt, QVariantAnimation, QEasingCurve
from highlighter import DotHighlighter
from theme import INDENT_GUIDE_COLOR, INI_INDENT_SIZE
from theme import EDITOR_BACKGROUND, EDITOR_FOREGROUND, GUTTER_BACKGROUND, GUTTER_FOREGROUND, GUTTER_ACTIVE, CURRENT_LINE, SELECTION_BACKGROUND, CARET_COLOR, BRACKET_MATCH
from PySide6.QtGui import QFont, QPainter, QPalette, QTextFormat, QTextCursor, QColor, QPen, QTextOption
from indentation import IndentationDetector

# ==========================================
# LINE NUMBER AREA
# ==========================================

class LineNumberArea(QWidget):

    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self):
        return QSize(self.editor.line_number_width(), 0)

    def paintEvent(self, event):
        self.editor.paint_line_numbers(event)


# ==========================================
# DOT EDITOR
# ==========================================

class DotEditor(QPlainTextEdit):

    def __init__(self, parent=None):
        super().__init__(parent)

        # Editor configuration

        font = QFont("Menlo")
        font.setPixelSize(12)
        self.setFont(font)

        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.setWordWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.setCursorWidth(0)

        # Editor palette

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Base, QColor(EDITOR_BACKGROUND))
        palette.setColor(QPalette.ColorRole.Text, QColor(EDITOR_FOREGROUND))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(SELECTION_BACKGROUND))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(EDITOR_FOREGROUND))
        self.setPalette(palette)

        self.setStyleSheet("QPlainTextEdit { border: none; }")

        # Syntax highlighting

        self.highlighter = DotHighlighter(self.document())

        # Indentation

        self.indent_size = 4
        self.indent_mode = "spaces"
        self.indentation_detected = False

        self.guide_color = QColor(INDENT_GUIDE_COLOR)
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * self.indent_size)

        # Automatic character pairing

        self.pairs = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}

        # Smooth caret

        self.caret_rect = QRectF(self.cursorRect())
        self.caret_rect.setWidth(1.5)

        self.animation = QVariantAnimation(self)
        self.animation.setDuration(120)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self.update_caret)

        # Search highlighting

        self.search_selections = []
        self.search_outline_ranges = []

        # Search gutter indicators

        self.search_match_lines = set()
        self.search_active_lines = set()

        # Line numbers

        self.line_number_area = LineNumberArea(self)
        self.blockCountChanged.connect(self.update_line_number_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.update_line_number_width()

        # Signals

        self.cursorPositionChanged.connect(self.animate_caret)
        self.cursorPositionChanged.connect(self.line_number_area.update)
        self.cursorPositionChanged.connect(self.highlight_current_line)
        self.verticalScrollBar().valueChanged.connect(self.reset_caret)
        self.horizontalScrollBar().valueChanged.connect(self.reset_caret)
        self.textChanged.connect(self.highlight_current_line)

        self.highlight_current_line()
        self.reset_caret()

    # ==========================================
    # SEARCH HIGHLIGHTING
    # ==========================================

    def reveal_search_match(self, start, end):
        self.reset_caret()

        cursor = QTextCursor(self.document())
        cursor.setPosition(start)

        block = cursor.block()
        scrollbar = self.verticalScrollBar()

        line_height = max(1, self.fontMetrics().lineSpacing())
        visible_lines = max(1, self.viewport().height() // line_height)

        scrollbar.setValue(
            max(0, block.blockNumber() - visible_lines // 2)
        )

        first_rect = self.cursorRect(cursor)

        cursor.setPosition(end)
        last_rect = self.cursorRect(cursor)

        horizontal = self.horizontalScrollBar()
        viewport_width = self.viewport().width()

        if first_rect.left() < 0:
            horizontal.setValue(
                horizontal.value() + first_rect.left() - 20
            )

        elif last_rect.right() > viewport_width:
            horizontal.setValue(
                horizontal.value()
                + last_rect.right()
                - viewport_width + 20
            )

        self.reset_caret()
        self.viewport().update()

    def set_search_selections(self, selections, positions=None, active_index=-1):

        self.search_selections = selections
        self.highlight_current_line()

    def set_search_gutter(self, ranges, active_index=-1):

        self.search_match_lines.clear()
        self.search_active_lines.clear()

        document = self.document()

        for index, (start, end) in enumerate(ranges):

            first = document.findBlock(start)
            last = document.findBlock(max(start, end - 1))

            if not first.isValid() or not last.isValid():
                continue

            lines = range(
                first.blockNumber(),
                last.blockNumber() + 1
            )

            self.search_match_lines.update(lines)

            if index == active_index:
                self.search_active_lines.update(lines)

        self.line_number_area.update()

    # ==========================================
    # LANGUAGE DETECTION
    # ==========================================

        # ==========================================
    # LANGUAGE AND INDENTATION DETECTION
    # ==========================================

    def editing_mode(self):
        language = self.highlighter.language

        if language in (
            "Plain Text", "Text", "Markdown",
            "reStructuredText", "Text only"
        ):
            return "plain"

        if language in (
            "INI", "TOML", "YAML",
            "Configuration File", "Properties",
            "ApacheConf", "Nginx configuration file"
        ):
            return "configuration"

        return "code"

    def set_language(self, filename):

        self.highlighter.set_language(filename)

        if not self.indentation_detected:
            self.indent_size = INI_INDENT_SIZE if self.highlighter.ini_mode else 4

        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * self.indent_size)
        self.viewport().update()

    def detect_indentation(self):

        default_size = INI_INDENT_SIZE if self.highlighter.ini_mode else 4

        self.indent_mode, self.indent_size = IndentationDetector.detect(self.toPlainText(), default_size)

        self.indentation_detected = True

        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * self.indent_size)
        self.viewport().update()

    def indentation_unit(self):

        if self.indent_mode == "tabs":
            return "\t"

        return " " * self.indent_size

    # ==========================================
    # LINE NUMBERS
    # ==========================================

    def line_number_width(self):
        digits = len(str(max(1, self.blockCount())))
        return 24 + self.fontMetrics().horizontalAdvance("9") * digits

    def update_line_number_width(self, *_):
        width = self.line_number_width()

        inset = getattr(self, "search_inset", 0)

        self.setViewportMargins(width, inset, 0, 0)

        rect = self.contentsRect()
        self.line_number_area.setGeometry(
            QRect(
                rect.left(),
                rect.top() + inset,
                width,
                self.viewport().height()
            )
        )

    def set_search_inset(self, height):
        if getattr(self, "search_inset", 0) == height:
            return

        self.search_inset = height
        self.update_line_number_width()
        self.line_number_area.update()
        self.viewport().update()

        if hasattr(self, "animation"):
            self.reset_caret()

    def update_line_number_area(self, rect, dy):

        if dy:
            self.line_number_area.scroll(0, dy)

        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())

        if rect.contains(self.viewport().rect()):
            self.update_line_number_width()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "line_number_area"):
            self.update_line_number_width()

        if hasattr(self, "animation"):
            self.reset_caret()

    def paint_line_numbers(self, event):
        painter = QPainter(self.line_number_area)

        try:
            painter.fillRect(event.rect(), QColor(GUTTER_BACKGROUND))
            painter.setFont(self.font())

            block = self.firstVisibleBlock()
            number = block.blockNumber()

            top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())

            current_line = self.textCursor().blockNumber()

            while block.isValid() and top <= event.rect().bottom():

                height = round(self.blockBoundingRect(block).height())
                bottom = top + height

                if block.isVisible() and bottom >= event.rect().top():

                    font = QFont(self.font())

                    if number in self.search_active_lines:
                        painter.setPen(QColor("#E5C76B"))
                        font.setBold(True)

                    elif number in self.search_match_lines:
                        painter.setPen(QColor("#FFFFFF"))

                    elif number == current_line:
                        painter.setPen(QColor(GUTTER_ACTIVE))

                    else:
                        painter.setPen(QColor(GUTTER_FOREGROUND))

                    painter.setFont(font)

                    painter.drawText(0, top, self.line_number_area.width() - 10, self.fontMetrics().height(), Qt.AlignmentFlag.AlignRight, str(number + 1))

                block = block.next()
                if block.isValid():
                     top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
                     number += 1

        finally:
            painter.end()

    # ==========================================
    # SMOOTH CARET
    # ==========================================

    def animate_caret(self):

        if (
            not getattr(self, "_typing_animation", False)
            or self.textCursor().hasSelection()
            or QApplication.mouseButtons() & Qt.MouseButton.LeftButton
        ):
            self.reset_caret()
            return

        target = QRectF(self.cursorRect())
        target.setWidth(1.5)

        self.animation.stop()
        self.animation.setStartValue(QRectF(self.caret_rect))
        self.animation.setEndValue(target)
        self.animation.start()

    def update_caret(self, value):
        self.caret_rect = value
        self.viewport().update()

    def reset_caret(self, *_):
        self.animation.stop()

        self.caret_rect = QRectF(self.cursorRect())
        self.caret_rect.setWidth(1.5)

        self.viewport().update()

    def paint_indent_guides(self, painter):
        painter.setPen(QPen(self.guide_color, 1))

        space_width = self.fontMetrics().horizontalAdvance(" ")
        block = self.firstVisibleBlock()
        offset = self.contentOffset()
        margin = self.document().documentMargin()

        while block.isValid():

            rect = self.blockBoundingGeometry(block).translated(offset)
            top = rect.top()
            bottom = top + self.blockBoundingRect(block).height()

            if top > self.viewport().height():
                break

            if block.isVisible() and bottom >= 0:

                text = block.text()
                expanded = text.expandtabs(self.indent_size)
                indent = len(expanded) - len(expanded.lstrip(" "))

                for level in range(indent // self.indent_size):

                    x = offset.x() + margin + level * self.indent_size * space_width

                    guide_bottom = min(bottom, top + self.fontMetrics().height())
                    painter.drawLine(int(x), int(top), int(x), int(guide_bottom))

            block = block.next()

    def set_search_outlines(self, ranges):
        self.search_outline_ranges = list(ranges)
        self.viewport().update()

    def paint_search_outlines(self, painter):
        from bisect import bisect_left

        ranges = self.search_outline_ranges

        if not ranges:
            return

        block = self.firstVisibleBlock()

        if not block.isValid():
            return

        first_position = block.position()
        last_position = first_position
        viewport_height = self.viewport().height()

        while block.isValid():
            geometry = self.blockBoundingGeometry(block)
            geometry = geometry.translated(self.contentOffset())

            if geometry.top() >= viewport_height:
                break

            last_position = block.position() + block.length()
            block = block.next()

        index = bisect_left(ranges, (first_position, -1))

        painter.save()
        painter.setPen(QPen(QColor("#DDDDDD"), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)

        first = QTextCursor(self.document())
        last = QTextCursor(self.document())

        while index < len(ranges):
            start, end = ranges[index]
            index += 1

            if start >= last_position:
                break

            first.setPosition(start)
            last.setPosition(end)

            if first.blockNumber() != last.blockNumber():
                continue

            first_rect = self.cursorRect(first)
            last_rect = self.cursorRect(last)

            if first_rect.bottom() < 0:
                continue

            if first_rect.top() > viewport_height:
                continue

            rect = QRectF(
                first_rect.x(),
                first_rect.y(),
                last_rect.x() - first_rect.x(),
                first_rect.height()
            )

            painter.drawRect(
                rect.adjusted(0.5, 0.5, -0.5, -0.5)
            )

        painter.restore()

    def paintEvent(self, event):
        super().paintEvent(event)

        if not hasattr(self, "caret_rect"):
            return

        painter = QPainter(self.viewport())

        try:
            self.paint_indent_guides(painter)
            self.paint_search_outlines(painter)

            if self.hasFocus() and not self.isReadOnly():
                painter.fillRect(self.caret_rect, QColor(CARET_COLOR))

        finally:
            painter.end()

    def focusInEvent(self, event):
        super().focusInEvent(event)

        if hasattr(self, "animation"):
            self.reset_caret()

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.viewport().update()

    # ==========================================
    # CURRENT LINE HIGHLIGHT
    # ==========================================

    def highlight_current_line(self):
        selections = []

        selection = QTextEdit.ExtraSelection()
        selection.format.setBackground(QColor(CURRENT_LINE))
        selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
        selection.cursor = self.textCursor()
        selection.cursor.clearSelection()

        selections.append(selection)
        selections.extend(self.matching_brackets())
        selections.extend(self.search_selections)
        self.setExtraSelections(selections)

    # ==========================================
    # BRACKET MATCHING
    # ==========================================

    def matching_brackets(self):

        if self.editing_mode() == "plain":
            return []

        document = self.document()
        position = self.textCursor().position()

        pairs = {"(": ")", "[": "]", "{": "}", ")": "(", "]": "[", "}": "{"}

        bracket_position = position
        character = document.characterAt(position)

        if character not in pairs:
            bracket_position = position - 1

            if bracket_position < 0:
                return []

            character = document.characterAt(bracket_position)

        if character not in pairs:
            return []

        direction = 1 if character in "([{" else -1
        target = pairs[character]
        depth = 1
        index = bracket_position + direction

        while 0 <= index < document.characterCount() - 1:

            current = document.characterAt(index)

            if current == character:
                depth += 1

            elif current == target:
                depth -= 1

                if depth == 0:
                    selections = []

                    for location in (bracket_position, index):

                        selection = QTextEdit.ExtraSelection()
                        selection.cursor = QTextCursor(document)
                        selection.cursor.setPosition(location)
                        selection.cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
                        selection.format.setForeground(QColor(BRACKET_MATCH))
                        selection.format.setBackground(QColor(SELECTION_BACKGROUND))

                        selections.append(selection)

                    return selections

            index += direction

        return []

    # ==========================================
    # MULTILINE INDENTATION
    # ==========================================

    def selected_blocks(self):
        cursor = self.textCursor()

        start = cursor.selectionStart()
        end = cursor.selectionEnd()

        document = self.document()

        first = document.findBlock(start)
        last = document.findBlock(end)

        if end > start and end == last.position():
            last = last.previous()

        return first.blockNumber(), last.blockNumber()

    def indent_selection(self, reverse=False):
        first, last = self.selected_blocks()

        document = self.document()
        cursor = self.textCursor()

        cursor.beginEditBlock()

        for number in range(last, first - 1, -1):

            block = document.findBlockByNumber(number)
            line_cursor = QTextCursor(block)

            if reverse:

                text = block.text()

                if text.startswith("\t"):
                    count = 1

                else:
                    count = min(self.indent_size, len(text) - len(text.lstrip(" ")))

                for _ in range(count):
                    line_cursor.deleteChar()

            else:
                line_cursor.insertText(self.indentation_unit())

        cursor.endEditBlock()
        self.setTextCursor(cursor)

    # ==========================================
    # DUPLICATE LINE
    # ==========================================

    def duplicate_line(self):
        cursor = self.textCursor()
        cursor.beginEditBlock()

        if cursor.hasSelection():

            text = cursor.selectedText().replace("\u2029", "\n")
            cursor.setPosition(cursor.selectionEnd())
            cursor.insertText(text)

        else:

            text = cursor.block().text()
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)
            cursor.insertText("\n" + text)

        cursor.endEditBlock()
        self.setTextCursor(cursor)

    # ==========================================
    # DELETE LINE
    # ==========================================

    def delete_line(self):
        cursor = self.textCursor()
        cursor.beginEditBlock()

        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)

        cursor.removeSelectedText()

        if not cursor.atEnd():
            cursor.deleteChar()

        elif not cursor.atStart():
            cursor.deletePreviousChar()

        cursor.endEditBlock()
        self.setTextCursor(cursor)

    # ==========================================
    # KEYBOARD HANDLING
    # ==========================================

    def mousePressEvent(self, event):
        self.reset_caret()
        super().mousePressEvent(event)
        self.reset_caret()

    def mouseDoubleClickEvent(self, event):
        self.reset_caret()

        if event.button() != Qt.MouseButton.LeftButton:
            super().mouseDoubleClickEvent(event)
            return

        cursor = self.cursorForPosition(
            event.position().toPoint()
        )

        block = cursor.block()

        start = block.position()
        end = start + block.length() - 1

        cursor.setPosition(start)
        cursor.setPosition(
            end,
            QTextCursor.MoveMode.KeepAnchor
        )

        self.setTextCursor(cursor)
        self.reset_caret()

        event.accept()

    def keyPressEvent(self, event):
        modifiers = event.modifiers()

        blocked = (
            Qt.KeyboardModifier.ControlModifier
            | Qt.KeyboardModifier.MetaModifier
            | Qt.KeyboardModifier.AltModifier
        )

        text = event.text()

        self._typing_animation = bool(
            text
            and text.isprintable()
            and not (modifiers & blocked)
            and not self.textCursor().hasSelection()
        )

        if not self._typing_animation:
            self.reset_caret()

        try:
            self._handle_key_press(event)
        finally:
            if not self._typing_animation:
                self.reset_caret()

            self._typing_animation = False

    def _handle_key_press(self, event):

        if self.isReadOnly():
            super().keyPressEvent(event)
            return

        key = event.key()
        modifiers = event.modifiers()
        text = event.text()

        cursor = self.textCursor()

        # Duplicate line

        if key == Qt.Key.Key_D and modifiers == (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier):
            self.duplicate_line()
            return

        # Delete line

        if key == Qt.Key.Key_K and modifiers == (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier):
            self.delete_line()
            return

        # Shift + Tab

        if key == Qt.Key.Key_Backtab or (key == Qt.Key.Key_Tab and modifiers == Qt.KeyboardModifier.ShiftModifier):
            self.indent_selection(reverse=True)
            return

                # Tab

        if key == Qt.Key.Key_Tab and modifiers == Qt.KeyboardModifier.NoModifier:

            if cursor.hasSelection():
                self.indent_selection()

            else:

                if self.indent_mode == "tabs":
                    cursor.insertText("\t")

                else:
                    line = cursor.block().text()
                    column = cursor.positionInBlock()
                    visual_column = len(line[:column].expandtabs(self.indent_size))
                    spaces = self.indent_size - visual_column % self.indent_size

                    cursor.insertText(" " * spaces)

                self.setTextCursor(cursor)

            return

        if self.editing_mode() == "plain":
            super().keyPressEvent(event)
            return

        # Automatic indentation

        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and modifiers in (Qt.KeyboardModifier.NoModifier, Qt.KeyboardModifier.KeypadModifier):

            line = cursor.block().text()
            column = cursor.positionInBlock()

            before = line[:column]
            after = line[column:]

            indentation = before[:len(before) - len(before.lstrip(" \t"))]
            stripped = before.rstrip()

            extra_indent = ""

            if stripped.endswith((":", "{", "[", "(")):
                extra_indent = self.indentation_unit()

            cursor.beginEditBlock()

            if self.editing_mode() == "code" and not cursor.hasSelection() and stripped and after and stripped[-1] in ("{", "[", "(") and after[0] == self.pairs[stripped[-1]]:

                cursor.insertText("\n" + indentation + extra_indent + "\n" + indentation)

                cursor.movePosition(QTextCursor.MoveOperation.PreviousBlock)
                cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)

            else:
                cursor.insertText("\n" + indentation + extra_indent)

            cursor.endEditBlock()
            self.setTextCursor(cursor)

            return

        # Smart Backspace

        if key == Qt.Key.Key_Backspace and modifiers == Qt.KeyboardModifier.NoModifier and not cursor.hasSelection():

            line = cursor.block().text()
            column = cursor.positionInBlock()

            before = line[:column]
            after = line[column:]

            # Remove paired characters

            if self.editing_mode() == "code" and before and after and before[-1] in self.pairs and self.pairs[before[-1]] == after[0]:

                cursor.beginEditBlock()
                cursor.deleteChar()
                cursor.deletePreviousChar()
                cursor.endEditBlock()

                self.setTextCursor(cursor)

                return

            # Remove indentation

            if before and not before.strip():

                if before.endswith("\t"):
                    count = 1

                else:
                    count = column % self.indent_size or self.indent_size
                    count = min(count, len(before) - len(before.rstrip(" ")))

                if count:

                    cursor.beginEditBlock()

                    for _ in range(count):
                        cursor.deletePreviousChar()

                    cursor.endEditBlock()
                    self.setTextCursor(cursor)

                    return

        if self.editing_mode() != "code":
            super().keyPressEvent(event)
            return

        # Automatic bracket and quotation pairing

        if text and not modifiers & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.MetaModifier):

            line = cursor.block().text()
            column = cursor.positionInBlock()

            next_character = line[column:column + 1]

            if (
                text == "'"
                and not cursor.hasSelection()
                and column > 0
                and line[column - 1:column].isalnum()
            ):
                super().keyPressEvent(event)
                return

            # Skip existing closing character

            if not cursor.hasSelection() and text in self.pairs.values() and text == next_character:

                cursor.movePosition(QTextCursor.MoveOperation.Right)
                self.setTextCursor(cursor)

                return

            # Insert character pair

            if text in self.pairs:

                closing = self.pairs[text]
                cursor.beginEditBlock()

                if cursor.hasSelection():

                    selected = cursor.selectedText().replace("\u2029", "\n")
                    cursor.insertText(text + selected + closing)

                else:

                    cursor.insertText(text + closing)
                    cursor.movePosition(QTextCursor.MoveOperation.Left)

                cursor.endEditBlock()
                self.setTextCursor(cursor)

                return

        super().keyPressEvent(event)
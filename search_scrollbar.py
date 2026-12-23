from PySide6.QtWidgets import QScrollBar, QStyle, QStyleOptionSlider
from PySide6.QtGui import QPainter, QColor
from PySide6.QtCore import Qt
from theme import SEARCH_SCROLLBAR_MATCH, SEARCH_SCROLLBAR_ACTIVE


class SearchScrollBar(QScrollBar):

    def __init__(self, editor):
        super().__init__(Qt.Orientation.Vertical, editor)

        self.editor = editor
        self.match_positions = []
        self.active_index = -1

    def set_matches(self, positions, active_index=-1):
        self.match_positions = positions
        self.active_index = active_index
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)

        if not self.match_positions:
            return

        painter = QPainter(self)

        try:
            option = QStyleOptionSlider()
            self.initStyleOption(option)

            groove = self.style().subControlRect(QStyle.ComplexControl.CC_ScrollBar, option, QStyle.SubControl.SC_ScrollBarGroove, self)

            if groove.isEmpty():
                groove = self.rect()

            total_lines = max(1, self.editor.blockCount() - 1)
            available_height = max(0, groove.height() - 3)

            marker_width = min(5, groove.width())
            marker_x = groove.right() - marker_width + 1

            for index, position in enumerate(self.match_positions):

                if index == self.active_index:
                    continue

                block = self.editor.document().findBlock(position)

                if not block.isValid():
                    continue

                ratio = block.blockNumber() / total_lines
                y = groove.top() + round(ratio * available_height)

                painter.fillRect(marker_x, y, marker_width, 2, QColor(SEARCH_SCROLLBAR_MATCH))

            # Draw active match last

            if 0 <= self.active_index < len(self.match_positions):

                position = self.match_positions[self.active_index]
                block = self.editor.document().findBlock(position)

                if block.isValid():

                    ratio = block.blockNumber() / total_lines
                    y = groove.top() + round(ratio * available_height)

                    painter.fillRect(marker_x, y, marker_width, 3, QColor(SEARCH_SCROLLBAR_ACTIVE))

        finally:
            painter.end()
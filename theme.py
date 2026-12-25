# ==========================================
# .dot — Workspace Theme
# ==========================================

SIDEBAR_BACKGROUND = "#303030"
HEADER_BACKGROUND = "#292929"

FILENAME_COLOR = "#E0E0E0"
FOLDER_COLOR = "#888888"

ACTIVE_BACKGROUND = "#454545"
HOVER_BACKGROUND = "#393939"

DIVIDER_COLOR = "#484848"
DIVIDER_HOVER = "#707070"

MODIFIED_COLOR = "#B89B72"

ACTIVE_ACCENT = "#D99B50"
HEADER_COLOR = "#C6C6C6"
HEADER_BRACKET_COLOR = "#909090"
DIAMOND_COLOR = "#C62828"
DIAMOND_HOVER = "#EF5350"


SIDEBAR_STYLE = f"""

    QWidget#dotSidebar {{
        background-color: {SIDEBAR_BACKGROUND};
        color: {FILENAME_COLOR};
    }}

    QWidget#workingPanel,
    QWidget#projectPanel {{
        background-color: {SIDEBAR_BACKGROUND};
    }}

    QWidget#projectHeaderBar {{
        background-color: {HEADER_BACKGROUND};
    }}

      QLabel#sectionHeader {{
        background-color: {HEADER_BACKGROUND};
        color: {HEADER_COLOR};
        font-size: 11px;
        font-weight: bold;
        padding: 0px;
        border: none;
    }}

    QListWidget {{
        background-color: {SIDEBAR_BACKGROUND};
        color: {FILENAME_COLOR};
        border: none;
        outline: none;
    }}

    QListWidget::item {{
        border: none;
        padding: 0px;
    }}

    QListWidget::item:hover {{
        background-color: {HOVER_BACKGROUND};
    }}

    QListWidget::item:selected {{
        background-color: {ACTIVE_BACKGROUND};
        color: #FFFFFF;
    }}

    QTreeView {{
        background-color: {SIDEBAR_BACKGROUND};
        color: {FILENAME_COLOR};
        border: none;
        outline: none;
        alternate-background-color: {SIDEBAR_BACKGROUND};
    }}

    QTreeView::item {{
        min-height: 24px;
        border: none;
    }}

    QTreeView::item:hover {{
        background-color: {HOVER_BACKGROUND};
    }}

    QTreeView::item:selected {{
        background-color: {ACTIVE_BACKGROUND};
        color: {FILENAME_COLOR};
    }}

    QLabel#workingFilename {{
        color: {FILENAME_COLOR};
        background: transparent;
        font-size: 12px;
    }}

    QLabel#workingFolder {{
        color: {FOLDER_COLOR};
        background: transparent;
        font-size: 11px;
    }}

    QLabel#modifiedIndicator {{
        color: {MODIFIED_COLOR};
        background: transparent;
        font-size: 9px;
    }}

    QPushButton {{
        color: {FOLDER_COLOR};
        background: transparent;
        border: none;
        border-radius: 3px;
    }}

    QPushButton:hover {{
        color: #FFFFFF;
        background-color: {HOVER_BACKGROUND};
    }}

    QScrollBar:vertical {{
        background: {SIDEBAR_BACKGROUND};
        width: 8px;
        margin: 0px;
    }}

    QScrollBar::handle:vertical {{
        background: #686B6D;
        min-height: 25px;
        border-radius: 3px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: #888B8D;
    }}

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar::add-page:vertical,
    QScrollBar::sub-page:vertical {{
        background: transparent;
    }}

"""


SPLITTER_STYLE = """

    QSplitter::handle:horizontal {
        background-color: #484848;
        border: none;
    }

    QSplitter::handle:horizontal:hover {
        background-color: #C49A6C;
    }

"""

# ==========================================
# EDITOR — ATOM ONE DARK
# ==========================================

# ==========================================
# EDITOR — DOT DARK
# ==========================================

EDITOR_BACKGROUND = "#1E1E1E"
EDITOR_FOREGROUND = "#D4D4D4"

GUTTER_BACKGROUND = "#242424"
GUTTER_FOREGROUND = "#707070"
GUTTER_ACTIVE = "#C6C6C6"

CURRENT_LINE = "#303030"
SELECTION_BACKGROUND = "#383838"

CARET_COLOR = "#C62828"
BRACKET_MATCH = "#D9B477"

SYNTAX_COLORS = {
    "keyword": "#C678DD",
    "control": "#C678DD",
    "string": "#98C379",
    "number": "#D19A66",
    "comment": "#5C6370",
    "function": "#61AFEF",
    "class": "#E5C07B",
    "namespace": "#ABB2BF",
    "variable": "#ABB2BF",
    "parameter": "#D19A66",
    "self": "#E06C75",
    "constant": "#D19A66",
    "operator": "#C678DD",
    "punctuation": "#ABB2BF",
    "builtin": "#56B6C2",
    "tag": "#E06C75",
    "attribute": "#D19A66",
    "decorator": "#61AFEF",
    "escape": "#56B6C2",
    "regex": "#98C379",
    "preprocessor": "#C678DD",
    "property": "#ABB2BF",
    "heading": "#61AFEF",
    "bracket": "#FFD700",
    "error": "#E06C75"
}

INDENT_GUIDE_COLOR = "#3B3B3B"
INI_INDENT_SIZE = 2

# ==========================================
# SEARCH PANEL
# ==========================================

SEARCH_MATCH = "#805526"
SEARCH_MATCH_FOREGROUND = "#FFFFFF"
SEARCH_ACTIVE_MATCH = "#007AFF"
SEARCH_ACTIVE_FOREGROUND = "#FFFFFF"
SEARCH_SCROLLBAR_MATCH = "#B87938"
SEARCH_SCROLLBAR_ACTIVE = "#007AFF"

SEARCH_STYLE = """
QWidget#searchPanel {
    background: transparent;
    border: none;
}
QWidget#searchContainer {
    background: #303030;
    border: 1px solid #484848;
    border-radius: 8px;
}
QLabel {
    color: #BBBBBB;
    background: transparent;
    border: none;
    font-size: 11px;
}
QLineEdit {
    background: #242424;
    color: #DDDDDD;
    border: 1px solid #484848;
    border-radius: 6px;
    padding: 3px 7px;
    font-size: 11px;
    selection-background-color: #454545;
}
QLineEdit:focus {
    border: 1px solid #707070;
}
QPushButton {
    background: #292929;
    color: #BBBBBB;
    border: 1px solid #484848;
    border-radius: 6px;
    padding: 3px 7px;
    font-size: 11px;
}
QPushButton:hover {
    color: #D99B50;
    border-color: #D99B50;
}
QPushButton:checked {
    color: #D99B50;
    background: #59452F;
    border-color: #D99B50;
}
QPushButton:pressed {
    background: #454545;
}
QPushButton:disabled {
    color: #606060;
    border-color: #383838;
}
"""
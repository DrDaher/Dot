from pathlib import Path
from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor

from pygments import lex
from pygments.lexers import get_lexer_for_filename
from pygments.lexers.special import TextLexer
from pygments.util import ClassNotFound
from pygments.token import Keyword, String, Number, Comment, Name, Operator, Punctuation, Literal, Generic, Error

from theme import SYNTAX_COLORS


class DotHighlighter(QSyntaxHighlighter):

    def __init__(self, document):
        super().__init__(document)

        self.lexer = TextLexer(stripnl=False, ensurenl=False)
        self.language = "Plain Text"
        self.ini_mode = False
        self.python_mode = False

        # BigStudio INI palette

        self.purple = self.make_format("#AD8BC9")
        self.blue = self.make_format("#809EE0")
        self.white = self.make_format("#DDDDDD")
        self.grey = self.make_format("#767676")

        # General syntax palette

        self.formats = {}

        for name, color in SYNTAX_COLORS.items():
            self.formats[name] = self.make_format(color)

        self.formats["comment"].setFontItalic(True)

        self.token_map = [
            (Comment.Preproc, "preprocessor"),
            (Comment, "comment"),
            (Keyword.Constant, "constant"),
            (Keyword.Type, "class"),
            (Keyword, "keyword"),
            (String.Escape, "escape"),
            (String.Regex, "regex"),
            (String.Interpol, "variable"),
            (String, "string"),
            (Number, "number"),
            (Name.Function, "function"),
            (Name.Class, "class"),
            (Name.Namespace, "namespace"),
            (Name.Exception, "class"),
            (Name.Builtin.Pseudo, "self"),
            (Name.Builtin, "builtin"),
            (Name.Constant, "constant"),
            (Name.Decorator, "decorator"),
            (Name.Tag, "tag"),
            (Name.Attribute, "attribute"),
            (Name.Property, "property"),
            (Name.Variable, "variable"),
            (Name, "variable"),
            (Operator, "operator"),
            (Punctuation, "punctuation"),
            (Generic.Heading, "heading"),
            (Generic.Subheading, "heading"),
            (Literal, "string"),
            (Error, "error")
        ]

    # ==========================================
    # TEXT FORMATTING
    # ==========================================

    def make_format(self, color):
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        return fmt

    def set_colors(self, colors):
        self.purple = self.make_format(colors["purple"])
        self.blue = self.make_format(colors["blue"])
        self.white = self.make_format(colors["white"])
        self.grey = self.make_format(colors["grey"])
        self.rehighlight()

    def text_length(self, text):
        return len(text.encode("utf-16-le")) // 2

    # ==========================================
    # LANGUAGE DETECTION
    # ==========================================

    def set_language(self, filename):
        extension = Path(filename).suffix.lower()

        self.ini_mode = extension == ".ini"
        self.python_mode = extension in (".py", ".pyw", ".pyi")

        if self.ini_mode:
            self.language = "INI"
            self.rehighlight()
            return

        try:
            self.lexer = get_lexer_for_filename(str(filename), stripnl=False, stripall=False, ensurenl=False)
            self.language = self.lexer.name

        except ClassNotFound:
            self.lexer = TextLexer(stripnl=False, ensurenl=False)
            self.language = "Plain Text"

        self.rehighlight()

    # ==========================================
    # BIGSTUDIO INI HIGHLIGHTING
    # ==========================================

    def highlight_ini(self, text):
        self.setFormat(0, self.text_length(text), self.purple)

        comment_pos = text.find(";")
        code_end = comment_pos if comment_pos >= 0 else len(text)
        equals_pos = text.find("=", 0, code_end)

        if equals_pos >= 0:
            self.setFormat(self.text_length(text[:equals_pos]), 1, self.white)
            self.setFormat(self.text_length(text[:equals_pos + 1]), self.text_length(text[equals_pos + 1:code_end]), self.blue)

        if comment_pos >= 0:
            self.setFormat(self.text_length(text[:comment_pos]), self.text_length(text[comment_pos:]), self.grey)

    # ==========================================
    # PYTHON HIGHLIGHTING
    # ==========================================

    def highlight_python(self, text):
        tokens = list(lex(text, self.lexer))

        position = 0
        function_definition = False
        parameter_mode = False
        parameter_expected = False
        bracket_depth = 0

        for token, value in tokens:
            length = self.text_length(value)

            if token in Keyword and value == "def":
                function_definition = True

            if token in Punctuation:

                for character in value:

                    if character == "(":

                        if function_definition:
                            parameter_mode = True
                            parameter_expected = True
                            function_definition = False

                        bracket_depth += 1

                    elif character == ")":
                        bracket_depth = max(0, bracket_depth - 1)

                        if bracket_depth == 0:
                            parameter_mode = False

                    elif character == "," and parameter_mode and bracket_depth == 1:
                        parameter_expected = True

            if token in Name and value in ("self", "cls"):
                self.setFormat(position, length, self.formats["self"])

                if parameter_mode:
                    parameter_expected = False

            elif token in Name.Function:
                self.setFormat(position, length, self.formats["function"])

            elif token in Name and parameter_mode and parameter_expected:
                self.setFormat(position, length, self.formats["parameter"])
                parameter_expected = False

            elif token in Name and token not in Name.Class and token not in Name.Exception and token not in Name.Decorator:
                self.setFormat(position, length, self.formats["variable"])

            else:
                self.apply_token_format(token, value, position, length)

            position += length

    # ==========================================
    # GENERAL TOKEN FORMATTING
    # ==========================================

    def apply_token_format(self, token, value, position, length):

        if token in Punctuation:

            self.setFormat(position, length, self.formats["punctuation"])

            offset = position

            for character in value:

                character_length = self.text_length(character)

                if character in "()[]{}":
                    self.setFormat(offset, character_length, self.formats["bracket"])

                offset += character_length

            return

        for token_type, format_name in self.token_map:

            if token in token_type:
                self.setFormat(position, length, self.formats[format_name])
                return

    # ==========================================
    # SYNTAX HIGHLIGHTING
    # ==========================================

    def set_monochrome(self, enabled):

        self.monochrome = bool(enabled)
        self.rehighlight()

    def highlightBlock(self, text):

        if getattr(self, "monochrome", False):
            self.setFormat(
                0,
                self.text_length(text),
                self.make_format("#DDDDDD")
            )
            return


        if self.ini_mode:
            self.highlight_ini(text)
            return

        if self.language == "Plain Text":
            return

        if self.python_mode:
            self.highlight_python(text)
            return

        position = 0

        for token, value in lex(text, self.lexer):

            length = self.text_length(value)

            self.apply_token_format(token, value, position, length)

            position += length
import re


class SearchEngine:

    @staticmethod
    def compile_pattern(query, case_sensitive=False, whole_word=False, regex=False):

        if not query:
            return None

        pattern = query if regex else re.escape(query)

        if whole_word:
            pattern = r"(?<!\w)(?:" + pattern + r")(?!\w)"

        flags = re.MULTILINE

        if not case_sensitive:
            flags |= re.IGNORECASE

        return re.compile(pattern, flags)

    @staticmethod
    def find_matches(text, pattern):

        if pattern is None:
            return []

        return [match for match in pattern.finditer(text) if match.start() != match.end()]

    @staticmethod
    def qt_position(text, position):

        return len(text[:position].encode("utf-16-le")) // 2

    @staticmethod
    def replacement_text(match, replacement, regex=False):

        return match.expand(replacement) if regex else replacement
from collections import Counter


class IndentationDetector:

    @staticmethod
    def detect(text, default_size=4):

        tab_lines = 0
        space_lines = 0

        indentation_levels = Counter()
        indentation_steps = Counter()

        previous_indent = 0

        for line in text.splitlines():

            if not line.strip():
                continue

            prefix = line[:len(line) - len(line.lstrip(" \t"))]

            if "\t" in prefix and " " in prefix:
                continue

            if prefix.startswith("\t"):
                tab_lines += 1
                previous_indent = 0
                continue

            indent = len(prefix)

            if indent > 0:
                space_lines += 1
                indentation_levels[indent] += 1

                difference = indent - previous_indent

                if 2 <= difference <= 8:
                    indentation_steps[difference] += 1

            previous_indent = indent

        # Detect indentation mode

        if tab_lines > space_lines:
            return "tabs", default_size

        if not indentation_levels:
            return "spaces", default_size

        # Detect indentation width

        scores = {}

        for size in range(2, 9):

            compatible = sum(count for level, count in indentation_levels.items() if level % size == 0)
            incompatible = sum(count for level, count in indentation_levels.items() if level % size != 0)
            exact = indentation_steps[size]

            scores[size] = compatible - incompatible * 2 + exact * 3

        best_size = max(scores, key=lambda size: (scores[size], size == default_size, size))

        if scores[best_size] <= 0:
            best_size = default_size

        return "spaces", best_size
# Convert English text into ASL finger-spelling gloss tokens
import string


class GlossMapper:
    LETTERS = set(string.ascii_uppercase)
    APOSTROPHES = {"'", "\u2018", "\u2019"}     # straight + smart quotes

    def __init__(self):
        self._skipped = []

    # Convert a free-form English string into a flat list of gloss tokens
    def to_gloss(self, text):
        tokens = []
        self._skipped = []
        prev_was_space = True   # suppress leading space

        for ch in text.upper():
            if ch in self.LETTERS:
                tokens.append(ch)
                prev_was_space = False
            elif ch in self.APOSTROPHES:
                # apostrophe inside a word -> ignore, no break
                continue
            elif ch.isspace() or ch in string.punctuation:
                if not prev_was_space:
                    tokens.append("space")
                    prev_was_space = True
            else:
                # numbers, emojis, accented chars -> skip and report
                self._skipped.append(ch)

        # Trim a trailing space token
        if tokens and tokens[-1] == "space":
            tokens.pop()
        return tokens

    def last_skipped(self):
        return list(self._skipped)
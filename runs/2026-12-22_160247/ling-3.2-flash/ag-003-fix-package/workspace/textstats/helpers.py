PUNCT = ".,;:!?\"'()"


def tokenize(text):
    """Split *text* into raw tokens separated by any whitespace.

    ``str.split()`` with no separator treats runs of spaces, tabs, newlines
    and other whitespace as a single break, so an empty or whitespace-only
    string yields no tokens at all.
    """
    return text.split()


def clean(token):
    """Return *token* with leading and trailing punctuation removed."""
    return token.strip(PUNCT)

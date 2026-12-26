PUNCT = ".,;:!?\"'()"


def tokenize(text):
    """Split text into tokens on any whitespace (spaces, tabs, newlines)."""
    return text.split()


def clean(token):
    """Strip leading/trailing punctuation from a token."""
    return token.strip(PUNCT)

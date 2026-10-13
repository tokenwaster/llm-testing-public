PUNCT = ".,;:!?\"'()"


def tokenize(text):
    """Split text on any whitespace, discarding empty tokens."""
    return text.split()


def clean(token):
    """Strip leading/trailing punctuation from a token."""
    return token.strip(PUNCT)

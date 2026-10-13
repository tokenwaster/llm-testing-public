PUNCT = ".,;:!?\"'()"


def tokenize(text):
    """Split on any run of whitespace; no empty tokens are produced."""
    if not text:
        return []
    return text.split()


def clean(token):
    """Strip leading/trailing punctuation from a token (may become empty)."""
    return token.strip(PUNCT)

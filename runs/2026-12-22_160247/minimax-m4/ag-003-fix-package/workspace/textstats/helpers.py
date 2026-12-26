PUNCT = ".,;:!?\"'()"


def tokenize(text):
    """Split text into tokens on any run of whitespace."""
    return text.split()


def clean(token):
    """Strip leading/trailing punctuation and normalise to lower case.

    Returns an empty string for tokens made up entirely of punctuation.
    """
    return token.strip(PUNCT).lower()

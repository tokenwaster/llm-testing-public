PUNCT = ".,;:!?\"'()"


def tokenize(text):
    # Split on any run of whitespace (spaces, tabs, newlines), not just " ".
    return text.split()


def clean(token):
    # Strip leading/trailing punctuation only (internal punctuation is kept).
    return token.strip(PUNCT)

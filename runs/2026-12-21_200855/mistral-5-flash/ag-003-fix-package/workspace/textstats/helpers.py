PUNCT = ".,;:!?\"'()"


def tokenize(text):
    # Split on any whitespace (spaces, tabs, newlines, runs of them);
    # str.split() with no args also discards empty tokens.
    return text.split()


def clean(token):
    # Strip leading/trailing punctuation; a token that is only punctuation
    # becomes the empty string and is filtered out by the caller.
    return token.strip(PUNCT)

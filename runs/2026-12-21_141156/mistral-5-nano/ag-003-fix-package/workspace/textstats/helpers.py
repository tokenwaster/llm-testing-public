PUNCT = ".,;:!?\"'()"


def tokenize(text):
    # Split on any whitespace (spaces, tabs, newlines, runs of them).
    return text.split()


def clean(token):
    return token.strip(PUNCT).lower()

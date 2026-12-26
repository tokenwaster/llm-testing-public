PUNCT = ".,;:!?\"'()"


def tokenize(text):
    # Words are separated by ANY whitespace (spaces, tabs, newlines, runs of them).
    return text.split()


def clean(token):
    return token.strip(PUNCT)

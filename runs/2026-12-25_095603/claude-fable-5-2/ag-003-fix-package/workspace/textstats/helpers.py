
PUNCT = ".,;:!?\"'()"


def tokenize(text):
    # No-argument split() splits on any run of whitespace (spaces, tabs,
    # newlines) and never yields empty tokens.
    return text.split()


def clean(token):
    return token.strip(PUNCT)

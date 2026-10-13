PUNCT = ".,;:!?\"'()"

def tokenize(text):
    # split on any whitespace, remove empty tokens
    return text.split()

def clean(token):
    return token.strip(PUNCT)

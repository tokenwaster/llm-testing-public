def _parse_class_body(inside):
    if not inside:
        raise ValueError("Empty character class")
    negated = False
    body = inside
    if body[0] == '^':
        negated = True
        body = body[1:]
    if not body:
        raise ValueError("Empty character class after negation")
    allowed = set()
    i = 0
    while i < len(body):
        ch = body[i]
        if (i + 1 < len(body) and body[i + 1] == '-' and
                i + 2 < len(body) and body[i + 2] != '-'):
            end_ch = body[i + 2]
            allowed.update(range(ord(ch), ord(end_ch) + 1))
            i += 2
        else:
            allowed.add(ch)
            i += 1
    return allowed, negated

def parse_pattern(pattern):
    tokens = []
    i = 0
    n = len(pattern)
    while i < n:
        c = pattern[i]
        if c == '[':
            end = pattern.find(']', i + 1)
            if end == -1:
                raise ValueError("Unclosed character class")
            inside = pattern[i + 1:end]
            allowed, negated = _parse_class_body(inside)
            tokens.append(['class', allowed, negated, None])
            i = end + 1
        elif c == '.':
            tokens.append(['any', None, False, None])
            i += 1
        elif c in ('*', '+', '?'):
            if not tokens or tokens[-1][3] is not None:
                raise ValueError("Malformed pattern: quantifier with no preceding element")
            tokens[-1][3] = c
            i += 1
        else:
            tokens.append(['literal', c, False, None])
            i += 1
    return tokens

def match_from(idx, text, tokens):
    if idx == len(tokens):
        return text == ""
    token = tokens[idx]
    kind = token[0]
    value = token[1]
    negated = token[2]
    quant = token[3]

    def matches_one(s):
        if not s:
            return False
        ch = s[0]
        if kind == 'literal':
            return ch == value
        elif kind == 'any':
            return True
        elif kind == 'class':
            if negated:
                return ch not in value
            else:
                return ch in value
        else:
            return False

    if quant is None:
        if matches_one(text):
            return match_from(idx + 1, text[1:], tokens)
        else:
            return False
    elif quant == '?':
        if match_from(idx + 1, text, tokens):
            return True
        if matches_one(text):
            if match_from(idx + 1, text[1:], tokens):
                return True
        return False
    elif quant == '+':
        if matches_one(text):
            if match_from(idx + 1, text[1:], tokens):
                return True
            if match_from(idx, text[1:], tokens):
                return True
        return False
    elif quant == '*':
        if match_from(idx + 1, text, tokens):
            return True
        if matches_one(text):
            if match_from(idx, text[1:], tokens):
                return True
            if match_from(idx + 1, text[1:], tokens):
                return True
        return False

def match(pattern: str, text: str) -> bool:
    tokens = parse_pattern(pattern)
    return match_from(0, text, tokens)

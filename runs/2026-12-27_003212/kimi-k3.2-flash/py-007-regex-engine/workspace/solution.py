def match(pattern: str, text: str) -> bool:
    # Each token is [matcher, quantifier], where quantifier is "", "*", "+", or "?".
    tokens = []
    i = 0
    plen = len(pattern)

    while i < plen:
        ch = pattern[i]

        if ch in "*+?":
            if not tokens or tokens[-1][1] != "":
                raise ValueError("Quantifier has no preceding element")
            tokens[-1][1] = ch
            i += 1
            continue

        if ch == "[":
            close = pattern.find("]", i + 1)
            if close == -1:
                raise ValueError("Unclosed character class")

            content = pattern[i + 1:close]
            negated = False
            if content.startswith("^"):
                negated = True
                content = content[1:]

            if not content:
                raise ValueError("Empty character class")

            intervals = []
            k = 0
            while k < len(content):
                if k + 2 < len(content) and content[k + 1] == "-":
                    lo, hi = content[k], content[k + 2]
                    if ord(lo) > ord(hi):
                        raise ValueError("Invalid character range")
                    intervals.append((lo, hi))
                    k += 3
                else:
                    intervals.append((content[k], content[k]))
                    k += 1

            tokens.append([("class", negated, intervals), ""])
            i = close + 1
            continue

        if ch == ".":
            matcher = ("any",)
        else:
            matcher = ("literal", ch)

        tokens.append([matcher, ""])
        i += 1

    def char_matches(matcher, ch: str) -> bool:
        kind = matcher[0]
        if kind == "literal":
            return ch == matcher[1]
        if kind == "any":
            return True

        _, negated, intervals = matcher
        found = False
        for lo, hi in intervals:
            if lo <= ch <= hi:
                found = True
                break
        return not found if negated else found

    text_len = len(text)

    # nxt[pos] says whether the suffix already processed can match text[pos:].
    # Tokens are processed from right to left, avoiding recursive backtracking.
    nxt = [False] * text_len + [True]

    for matcher, quantifier in reversed(tokens):
        flags = [char_matches(matcher, ch) for ch in text]

        if quantifier == "":
            cur = [False] * (text_len + 1)
            for pos in range(text_len):
                if flags[pos] and nxt[pos + 1]:
                    cur[pos] = True

        elif quantifier == "?":
            cur = nxt[:]
            for pos in range(text_len):
                if flags[pos] and nxt[pos + 1]:
                    cur[pos] = True

        elif quantifier == "*":
            cur = [False] * (text_len + 1)
            cur[text_len] = nxt[text_len]
            for pos in range(text_len - 1, -1, -1):
                cur[pos] = nxt[pos] or (flags[pos] and cur[pos + 1])

        else:  # "+"
            cur = [False] * (text_len + 1)
            for pos in range(text_len - 1, -1, -1):
                cur[pos] = flags[pos] and (nxt[pos + 1] or cur[pos + 1])

        nxt = cur

    return nxt[0]

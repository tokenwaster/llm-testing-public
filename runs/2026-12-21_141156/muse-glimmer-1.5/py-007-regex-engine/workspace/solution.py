def match(pattern: str, text: str) -> bool:
    # Parse the pattern into a list of tokens.
    # Each token is (predicate, quantifier), where predicate is a function
    # taking a single character and returning whether the atom matches it,
    # and quantifier is None, '*', '+', or '?'.
    tokens = []
    i = 0
    n = len(pattern)

    def parse_class(start):
        """Parse a character class starting at pattern[start] == '['.
        Returns (predicate, index_after_closing_bracket)."""
        j = start + 1
        negated = False
        if j < n and pattern[j] == "^":
            negated = True
            j += 1

        # Find the closing ']'. A ']' as the very first character of the
        # class is treated as a literal, so it does not close the class.
        k = j
        if k < n and pattern[k] == "]":
            k += 1
        while k < n and pattern[k] != "]":
            k += 1
        if k >= n:
            raise ValueError("Unclosed character class")
        interior = pattern[j:k]
        if interior == "":
            raise ValueError("Empty character class")

        singles = set()
        ranges = []
        p = 0
        m = len(interior)
        while p < m:
            # A range has the form c1 '-' c2 where c2 exists.
            if p + 2 < m + 1 and p + 2 <= m - 1 and interior[p + 1] == "-":
                # p + 2 must be a valid index
                if p + 2 < m:
                    lo = interior[p]
                    hi = interior[p + 2]
                    if ord(lo) > ord(hi):
                        raise ValueError("Invalid character range")
                    ranges.append((lo, hi))
                    p += 3
                    continue
            singles.add(interior[p])
            p += 1

        def class_pred(ch, singles=singles, ranges=ranges, negated=negated):
            inside = ch in singles
            if not inside:
                for lo, hi in ranges:
                    if lo <= ch <= hi:
                        inside = True
                        break
            return (not inside) if negated else inside

        return class_pred, k + 1

    while i < n:
        c = pattern[i]
        if c in "*+?":
            raise ValueError("Quantifier with nothing before it")
        if c == "[":
            predicate, i = parse_class(i)
        elif c == ".":
            predicate = lambda ch: True
            i += 1
        else:
            predicate = lambda ch, literal=c: ch == literal
            i += 1

        quantifier = None
        if i < n and pattern[i] in "*+?":
            quantifier = pattern[i]
            i += 1

        tokens.append((predicate, quantifier))

    # Recursive backtracking matcher with memoization on (token_index, text_index).
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def rec(ti, si):
        if ti == len(tokens):
            return si == len(text)

        predicate, quantifier = tokens[ti]

        if quantifier is None:
            return si < len(text) and predicate(text[si]) and rec(ti + 1, si + 1)

        if quantifier == "?":
            # Zero occurrences.
            if rec(ti + 1, si):
                return True
            # One occurrence.
            return si < len(text) and predicate(text[si]) and rec(ti + 1, si + 1)

        if quantifier == "*":
            # Try k = 0, 1, 2, ... consecutive matching characters.
            k = 0
            while True:
                if rec(ti + 1, si + k):
                    return True
                if si + k < len(text) and predicate(text[si + k]):
                    k += 1
                else:
                    return False

        # quantifier == "+": one or more.
        k = 0
        while si + k < len(text) and predicate(text[si + k]):
            k += 1
            if rec(ti + 1, si + k):
                return True
        return False

    return rec(0, 0)

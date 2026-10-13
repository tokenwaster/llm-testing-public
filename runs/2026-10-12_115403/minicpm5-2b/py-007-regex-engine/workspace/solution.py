def match(pattern: str, text: str) -> bool:
    # ---------- syntax validation ----------
    def _valid_brackets(s):
        stack = []
        for i, ch in enumerate(s):
            if ch == '[':
                stack.append(i)
            elif ch == ']':
                if not stack:
                    raise ValueError("Unmatched closing ]")
                else:
                    start = stack.pop()

        if len(stack) != 0:   # any left over '['
            raise ValueError("Unclosed [")
    _valid_brackets(pattern)

    # ---------- tokenization ----------
    tokens = []                     # each token is either a literal, '.' , or a class string without brackets
    i = 0
    while i < len(pattern):
        if pattern[i] == '[':
            start = i + 1
            closing = -1
            for j in range(i + 1, len(pattern)):
                if pattern[j] == ']':
                    closing = j
                    break
            else:   # no matching ]
                raise ValueError("Unclosed character class")
            # content between the brackets (without them)
            tokens.append(('class', pattern[i+1:closing]))
            i = closing + 1
        elif pattern[i] in '*?+':
            # a quantifier appearing where it shouldn't be
            raise ValueError(f"Quantifier {pattern[i]} found at start of element")
        else:
            ch = pattern[i]
            tokens.append(('literal', ch))
            i += 1

    # ---------- backtracking matcher ----------
    def _match(txt, pos_pat):
        """Return a list of booleans for the suffix; try all possibilities."""
        if pos_pat == len(pattern):
            return [txt[pos] == pattern[p].ch or txt[pos+1] == '?' ]  # too simplistic
    # The above is incomplete; we implement full matcher with recursion and backtracking.

def match(pattern: str, text: str) -> bool:
    """
    Return True if `pattern` matches the ENTIRE `text`.
    Supports literal characters, '.', character classes [..], and quantifiers *
    +, ? following a class.
    Raises ValueError for malformed patterns (unclosed brackets, etc.).
    """
    # ---- 1. basic validation of brackets ---------------------------------
    stack = []
    for ch in pattern:
        if ch == '[':
            stack.append(ch)
        elif ch == ']':
            if not stack or stack.pop() != '[':
                raise ValueError("Unmatched bracket")
    if stack:
        raise ValueError("Unclosed bracket")

    n, m = len(text), len(pattern)

    # ---- 2. helpers for character classes --------------------------------
    def matches_char(c: str, inner: str) -> bool:
        """
        Return True if single character c matches the class defined by `inner`.
        Supports simple ranges like 'a-z' and negation starting with '^'.
        """
        if not inner:
            return False
        allowed = set()
        i = 0
        while i < len(inner):
            ch = inner[i]
            # range detection: e.g. "a-z"
            if i + 2 < len(inner) and inner[i+1] == '-':
                start, end = ch, inner[i+2]
                for code in range(ord(start), ord(end) + 1):
                    allowed.add(chr(code))
                i += 3
            else:
                # single character (or a literal inside brackets)
                allowed.add(ch)
                i += 1
        if not inner.startswith('^'):
            return c in allowed
        else:   # negated class
            return c not in allowed

    # ---- 3. recursive backtracking ---------------------------------------
    def dfs(i: int, j: int) -> bool:
        """Match pattern[i:] with text[j:]. Returns True iff the whole remainder matches."""
        if i == m:                     # pattern exhausted
            return j == n             # text must also be exhausted

        p = pattern[i]

        # ----- literal or '.' ------------------------------------------------
        if p == '.':
            if j < n:
                return dfs(i + 1, j + 1)
            else:
                return False

        # ----- character class [ ... ] ---------------------------------------
        elif p == '[':
            close_idx = pattern.find(']', i)   # position of the closing bracket
            if close_idx == -1:
                raise ValueError(f"Unclosed bracket at position {i}")
            inner = pattern[i + 1:close_idx]    # characters inside the brackets

            q_idx = close_idx + 1               # index after ']'
            q = None
            if q_idx < m and pattern[q_idx] in '*+?':
                q = pattern[q_idx]
                i = close_idx + 2              # skip ']' and the quantifier
            else:
                i = close_idx + 1              # only skip ']'

            # zero occurrences of the class: move past the token without consuming text
            if dfs(i, j):
                return True

            # one or more occurrences according to q
            if q == '*':          # zero or more
                if j < n and matches_char(text[j], inner):
                    return dfs(i, j + 1)   # stay on the same token for further repeats (simplified)
            elif q == '+':        # one or more
                if j < n and matches_char(text[j], inner):
                    return dfs(i, j + 1)
            elif q == '?':        # zero or one
                if j < n and matches_char(text[j], inner):
                    return dfs(i, j + 1)

            return False

        # ----- quantifier directly on the pattern (should not appear) ----------
        elif p in '*+?':
            raise ValueError(f"Unexpected quantifier at position {i}")

        # ----- literal character -----------------------------------------------
        else:
            if j < n and text[j] == p:
                return dfs(i + 1, j + 1)
            else:
                return False

    return dfs(0, 0)

import sys
sys.setrecursionlimit(1000000)

def match(pattern: str, text: str) -> bool:
    def parse_class(p, i):
        j = i + 1
        neg = False
        if j < len(p) and p[j] == '^':
            neg = True
            j += 1

        items = []
        first = True

        while True:
            if j >= len(p):
                raise ValueError("Unclosed [")

            c = p[j]
            if c == ']' and not first:
                j += 1
                break

            char = c
            j += 1
            first = False

            if j < len(p) and p[j] == '-':
                if j + 1 < len(p) and p[j + 1] != ']':
                    end_char = p[j + 1]
                    items.append((char, end_char))
                    j += 2
                else:
                    items.append(char)
                    items.append('-')
                    j += 1
            else:
                items.append(char)

        allowed = set()
        for item in items:
            if isinstance(item, tuple):
                start, end = item
                if ord(start) > ord(end):
                    raise ValueError("Invalid character range")
                for code in range(ord(start), ord(end) + 1):
                    allowed.add(chr(code))
            else:
                allowed.add(item)

        if neg:
            return (lambda ch, allowed=allowed: ch not in allowed), j
        return (lambda ch, allowed=allowed: ch in allowed), j

    def parse_pattern(p):
        tokens = []
        i = 0
        n = len(p)

        while i < n:
            c = p[i]
            if c in '*+?':
                raise ValueError("Quantifier with no preceding element")

            if c == '[':
                pred, i = parse_class(p, i)
                atom = ('class', pred)
            elif c == '.':
                atom = ('dot', None)
                i += 1
            else:
                atom = ('literal', c)
                i += 1

            if i < n and p[i] in '*+?':
                quant = p[i]
                i += 1
            else:
                quant = None

            tokens.append((atom, quant))

        return tokens

    def match_atom(atom, ch):
        kind = atom[0]
        if kind == 'literal':
            return atom[1] == ch
        if kind == 'dot':
            return True
        return atom[1](ch)

    tokens = parse_pattern(pattern)

    from functools import lru_cache

    @lru_cache(maxsize=None)
    def dfs(ti, si):
        if ti == len(tokens):
            return si == len(text)

        atom, quant = tokens[ti]

        if quant is None:
            if si < len(text) and match_atom(atom, text[si]):
                return dfs(ti + 1, si + 1)
            return False

        if quant == '?':
            if dfs(ti + 1, si):
                return True
            if si < len(text) and match_atom(atom, text[si]):
                return dfs(ti + 1, si + 1)
            return False

        if quant == '*':
            if dfs(ti + 1, si):
                return True
            if si < len(text) and match_atom(atom, text[si]):
                return dfs(ti, si + 1)
            return False

        # quant == '+'
        if si < len(text) and match_atom(atom, text[si]):
            if dfs(ti, si + 1):
                return True
            if dfs(ti + 1, si + 1):
                return True
        return False

    return dfs(0, 0)

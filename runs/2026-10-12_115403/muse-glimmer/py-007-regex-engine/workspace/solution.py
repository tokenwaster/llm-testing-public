# solution.py

def match(pattern: str, text: str) -> bool:
    def tokenize(pat: str):
        tokens = []
        i = 0
        n = len(pat)
        while i < n:
            c = pat[i]
            if c == '[':
                j = pat.find(']', i + 1)
                if j == -1:
                    raise ValueError('unclosed character class')
                content = pat[i + 1:j]
                negate = False
                if content and content[0] == '^':
                    negate = True
                    body = content[1:]
                else:
                    body = content
                char_set = set()
                k = 0
                L = len(body)
                while k < L:
                    if k + 2 < L and body[k + 1] == '-':
                        start = body[k]
                        end = body[k + 2]
                        try:
                            for code in range(ord(start), ord(end) + 1):
                                char_set.add(chr(code))
                        except Exception:
                            # malformed range -> treat literally
                            char_set.add(start)
                            char_set.add('-')
                            char_set.add(end)
                        k += 3
                    else:
                        char_set.add(body[k])
                        k += 1
                quant = None
                if j + 1 < n and pat[j + 1] in '*+?':
                    quant = pat[j + 1]
                    i = j + 2
                else:
                    i = j + 1
                tokens.append({'kind': 'class', 'negate': negate, 'chars': char_set, 'quant': quant})
                continue
            elif c == '.':
                i += 1
                quant = None
                if i < n and pat[i] in '*+?':
                    quant = pat[i]
                    i += 1
                tokens.append({'kind': 'dot', 'quant': quant})
                continue
            elif c in '*+?':
                raise ValueError(f'quantifier without preceding element at position {i}')
            else:
                i += 1
                quant = None
                if i < n and pat[i] in '*+?':
                    quant = pat[i]
                    i += 1
                tokens.append({'kind': 'literal', 'char': c, 'quant': quant})
                continue
        return tokens

    tokens = tokenize(pattern)

    def matches_token(tok, ch):
        kind = tok['kind']
        if kind == 'literal':
            return ch == tok['char']
        if kind == 'dot':
            return True
        # class
        in_set = ch in tok['chars']
        return not in_set if tok['negate'] else in_set

    from functools import lru_cache

    @lru_cache(None)
    def dp(p_idx: int, t_idx: int) -> bool:
        if p_idx == len(tokens):
            return t_idx == len(text)
        tok = tokens[p_idx]
        quant = tok['quant']
        if quant is None:
            if t_idx >= len(text):
                return False
            if not matches_token(tok, text[t_idx]):
                return False
            return dp(p_idx + 1, t_idx + 1)
        if quant == '?':
            if dp(p_idx + 1, t_idx):
                return True
            if t_idx < len(text) and matches_token(tok, text[t_idx]):
                if dp(p_idx + 1, t_idx + 1):
                    return True
            return False
        if quant == '*':
            if dp(p_idx + 1, t_idx):
                return True
            if t_idx < len(text) and matches_token(tok, text[t_idx]):
                if dp(p_idx, t_idx + 1):
                    return True
            return False
        if quant == '+':
            if t_idx >= len(text) or not matches_token(tok, text[t_idx]):
                return False
            if dp(p_idx + 1, t_idx + 1):
                return True
            if dp(p_idx, t_idx + 1):
                return True
            return False
        return False

    return dp(0, 0)

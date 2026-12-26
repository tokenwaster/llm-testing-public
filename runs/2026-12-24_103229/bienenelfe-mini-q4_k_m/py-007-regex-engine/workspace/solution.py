def match(pattern: str, text: str) -> bool:
    rules = []
    i = 0
    while i < len(pattern):
        ch = pattern[i]
        if ch in '*+?':
            if not rules:
                raise ValueError("Modifier with nothing before it")
            if rules[-1].get('repeat') is not None:
                raise ValueError("Double modifier")
            rules[-1]['repeat'] = ch
            i += 1
            continue
        if ch == '[':
            start = i + 1
            end = pattern.find(']', start)
            if end == -1:
                raise ValueError("Unclosed bracket")
            content = pattern[start:end]
            negated = False
            if content.startswith('^'):
                negated = True
                content = content[1:]
            if content == '':
                raise ValueError("Empty character class")
            if content in ('a-z', 'A-Z', '0-9'):
                if content == 'a-z':
                    inner = set(chr(c) for c in range(ord('a'), ord('z') + 1))
                elif content == 'A-Z':
                    inner = set(chr(c) for c in range(ord('A'), ord('Z') + 1))
                else:
                    inner = set(chr(c) for c in range(ord('0'), ord('9') + 1))
                rule = {'kind': 'class', 'inner': inner, 'negated': negated, 'repeat': None}
                rules.append(rule)
                i = end + 1
                continue
            inner = set(content)
            rule = {'kind': 'class', 'inner': inner, 'negated': negated, 'repeat': None}
            rules.append(rule)
            i = end + 1
            continue
        rules.append({'kind': 'char', 'val': ch, 'repeat': None})
        i += 1

    def element_matches(pos, rule, text):
        if pos >= len(text):
            return None
        if rule['kind'] == 'char':
            ch = rule['val']
            if ch == '.':
                return pos + 1
            return pos + 1 if text[pos] == ch else None
        else:
            inner = rule['inner']
            ch = text[pos]
            if rule['negated']:
                return pos + 1 if ch not in inner else None
            else:
                return pos + 1 if ch in inner else None

    def solve(i, pos):
        if i == len(rules):
            return pos == len(text)
        rule = rules[i]
        repeat = rule['repeat']
        if repeat is None:
            nxt = element_matches(pos, rule, text)
            if nxt is None:
                return False
            return solve(i + 1, nxt)
        elif repeat == '?':
            candidates = [pos]
            nxt = element_matches(pos, rule, text)
            if nxt is not None:
                candidates.append(nxt)
            for nxt in candidates:
                if solve(i + 1, nxt):
                    return True
            return False
        elif repeat == '*':
            candidates = [pos]
            cur = pos
            while True:
                nxt = element_matches(cur, rule, text)
                if nxt is None:
                    break
                candidates.append(nxt)
                cur = nxt
            for nxt in candidates:
                if solve(i + 1, nxt):
                    return True
            return False
        elif repeat == '+':
            nxt = element_matches(pos, rule, text)
            if nxt is None:
                return False
            candidates = [nxt]
            cur = nxt
            while True:
                nxt2 = element_matches(cur, rule, text)
                if nxt2 is None:
                    break
                candidates.append(nxt2)
                cur = nxt2
            for nxt in candidates:
                if solve(i + 1, nxt):
                    return True
            return False
        else:
            raise ValueError("Invalid repeat")

    return solve(0, 0)

def _parse_class(pattern, i):
    n = len(pattern)
    i += 1  # skip '['
    negated = False
    if i < n and pattern[i] == '^':
        negated = True
        i += 1
    items = []
    while i < n and pattern[i] != ']':
        c = pattern[i]
        i += 1
        if i < n and pattern[i] == '-' and i + 1 < n and pattern[i+1] != ']':
            i += 1  # skip '-'
            if i >= n:
                raise ValueError("unclosed [")
            c2 = pattern[i]
            i += 1
            items.append((c, c2))
        else:
            items.append((c, c))
    if i >= n:
        raise ValueError("unclosed [")
    i += 1  # skip ']'
    return ('class', negated, items), i

def _parse_pattern(pattern):
    nodes = []
    i = 0
    n = len(pattern)
    while i < n:
        if pattern[i] in '*+?':
            raise ValueError("quantifier with nothing before it")
        if pattern[i] == '[':
            node, i = _parse_class(pattern, i)
        elif pattern[i] == '.':
            node = ('any',)
            i += 1
        else:
            node = ('char', pattern[i])
            i += 1
        if i < n and pattern[i] in '*+?':
            q = pattern[i]
            i += 1
            if q == '*':
                node = ('star', node)
            elif q == '+':
                node = ('plus', node)
            else:  # '?'
                node = ('opt', node)
        nodes.append(node)
    return nodes

def match(pattern: str, text: str) -> bool:
    nodes = _parse_pattern(pattern)
    n = len(text)

    def match_node(node, pos):
        typ = node[0]
        if typ == 'char':
            c = node[1]
            if pos < n and text[pos] == c:
                yield pos + 1
        elif typ == 'any':
            if pos < n:
                yield pos + 1
        elif typ == 'class':
            negated, items = node[1], node[2]
            if pos < n:
                ch = text[pos]
                found = False
                for a, b in items:
                    if a <= ch <= b:
                        found = True
                        break
                if (not found if negated else found):
                    yield pos + 1
        elif typ == 'star':
            child = node[1]
            yield from match_star(child, pos)
        elif typ == 'plus':
            child = node[1]
            yield from match_plus(child, pos)
        elif typ == 'opt':
            child = node[1]
            yield from match_opt(child, pos)

    def match_star(child, pos):
        yield pos
        for end1 in match_node(child, pos):
            for end2 in match_star(child, end1):
                yield end2

    def match_plus(child, pos):
        for end1 in match_node(child, pos):
            for end2 in match_star(child, end1):
                yield end2

    def match_opt(child, pos):
        yield pos
        for end1 in match_node(child, pos):
            yield end1

    def match_seq(nodes, pos, idx):
        if idx == len(nodes):
            yield pos
            return
        node = nodes[idx]
        for end1 in match_node(node, pos):
            for end2 in match_seq(nodes, end1, idx + 1):
                yield end2

    for end in match_seq(nodes, 0, 0):
        if end == n:
            return True
    return False

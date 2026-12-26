def match(pattern: str, text: str) -> bool:
    """
    Matches the ENTIRE text against a given pattern using a subset of regex:
    - Literal characters
    - . (any single character)
    - * (zero or more of preceding)
    - + (one or more of preceding)
    - ? (zero or one of preceding)
    - [abc], [a-z0-9], [^abc] (character classes and ranges)
    """
    tokens = []
    i = 0
    n = len(pattern)
    
    # Parsing the pattern into a list of "match units"
    while i < n:
        char = pattern[i]
        token = None
        
        if char == '[':
            i += 1
            negated = False
            if i < n and pattern[i] == '^':
                negated = True
                i += 1
            
            char_set = set()
            while i < n and pattern[i] != ']':
                if i + 2 < n and pattern[i+1] == '-':
                    start_ord = ord(pattern[i])
                    end_ord = ord(pattern[i+2])
                    for c_ord in range(start_ord, end_ord + 1):
                        char_set.add(chr(c_ord))
                    i += 3
                else:
                    char_set.add(pattern[i])
                    i += 1
            
            if i >= n:
                raise ValueError("Unclosed [ in pattern")
            i += 1  # Skip the closing ']'
            token = {
                'type': 'CLASS',
                'chars': char_set,
                'negated': negated,
                'quantifier': None
            }
        elif char == '.':
            token = {'type': 'DOT', 'quantifier': None}
            i += 1
        elif char in '*+?':
            # Quantifier without a preceding element
            raise ValueError(f"Quantifier '{char}' with nothing before it")
        else:
            token = {'type': 'CHAR', 'char': char, 'quantifier': None}
            i += 1
            
        # Check for a following quantifier
        if i < n and pattern[i] in '*+?':
            token['quantifier'] = pattern[i]
            i += 1
        
        tokens.append(token)

    def matches_unit(token, char):
        if token['type'] == 'DOT':
            return True
        if token['type'] == 'CHAR':
            return token['char'] == char
        if token['type'] == 'CLASS':
            if token['negated']:
                return char not in token['chars']
            return char in token['chars']
        return False

    memo = {}

    def match_recursive(t_idx, s_idx):
        state = (t_idx, s_idx)
        if state in memo:
            return memo[state]
        
        # Base case: if we reached the end of the tokens
        if t_idx == len(tokens):
            return s_idx == len(text)
        
        token = tokens[t_idx]
        q = token['quantifier']
        res = False
        
        if q == '*':
            # Option 1: Match zero occurrences
            if match_recursive(t_idx + 1, s_idx):
                res = True
            else:
                # Option 2: Match one or more occurrences
                curr = s_idx
                while curr < len(text) and matches_unit(token, text[curr]):
                    # Try to match the rest of the pattern after matching one or more
                    if match_recursive(t_idx + 1, curr + 1):
                        res = True
                        break
                    curr += 1
                    
        elif q == '+':
            # Must match at least one occurrence
            curr = s_idx
            while curr < len(text) and matches_unit(token, text[curr]):
                if match_recursive(t_idx + 1, curr + 1):
                    res = True
                    break
                curr += 1
                
        elif q == '?':
            # Option 1: Match zero occurrences
            if match_recursive(t_idx + 1, s_idx):
                res = True
            else:
                # Option 2: Match exactly one occurrence
                if s_idx < len(text) and matches_unit(token, text[s_idx]):
                    if match_recursive(t_idx + 1, s_idx + 1):
                        res = True
        
        else:
            # No quantifier: must match exactly one occurrence
            if s_idx < len(text) and matches_unit(token, text[s_idx]):
                res = match_recursive(t_idx + 1, s_idx + 1)
        
        memo[state] = res
        return res

    return match_recursive(0, 0)

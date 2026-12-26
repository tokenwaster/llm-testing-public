def match(pattern: str, text: str) -> bool:
    def build_tokens(pattern):
        tokens = []
        i = 0
        while i < len(pattern):
            c = pattern[i]
            matcher = None
            if c == '.':
                matcher = lambda c_in: True
                i += 1
            elif c == '[':
                i += 1
                start = i
                while i < len(pattern) and pattern[i] != ']':
                    i += 1
                if i == len(pattern):
                    raise ValueError("Unclosed bracket")
                content = pattern[start:i]
                i += 1
                
                negate = False
                if content.startswith('^'):
                    negate = True
                    content = content[1:]
                
                char_set = set()
                j = 0
                while j < len(content):
                    # A range is identified by a character-dash-character pattern.
                    if j + 2 < len(content) and content[j+1] == '-' and j+2 < len(content):
                        # We check for a range like a-z or 0-9
                        # To be robust, we check if j+2 is within the content.
                        # The current logic handles [a-z0-9] correctly as two ranges.
                        start_char = content[j]
                        end_char = content[j+2]
                        for code in range(ord(start_char), ord(end_char) + 1):
                            char_set.add(chr(code))
                        j += 3
                    else:
                        char_set.add(content[j])
                        j += 1
                
                def matcher_func(c_in):
                    if negate:
                        return c_in not in char_set
                    return c_in in char_set
                matcher = matcher_func
            else:
                if c in ('*', '+', '?'):
                    raise ValueError("Quantifier without preceding element")
                # Use a default argument to bind the current character to the closure
                matcher = lambda c_in, char=c: c_in == char
                i += 1
            
            # Check if the next character is a quantifier
            if i < len(pattern) and pattern[i] in ('*', '+', '?'):
                q = pattern[i]
                if q == '*':
                    tokens.append((matcher, "STAR"))
                elif q == '+':
                    tokens.append((matcher, "PLUS"))
                elif q == '?':
                    tokens.append((matcher, "QUESTION"))
                i += 1
            else:
                tokens.append((matcher, "NONE"))
        return tokens

    # Parse the pattern into a list of (matcher_function, quantifier_type)
    try:
        tokens = build_tokens(pattern)
    except Exception as e:
        # Ensure any parsing error is reported as a ValueError as per requirements.
        raise ValueError(str(e))

    memo = {}

    def backtrack(t_idx, s_idx):
        # Memoization helps avoid redundant computation in the recursion tree
        state = (t_idx, s_idx)
        if state in memo:
            return memo[state]
        
        # Base case: both pattern and text have been fully processed
        if t_idx == len(tokens):
            return s_idx == len(text)
        
        matcher, q_type = tokens[t_idx]
        
        if q_type == "NONE":
            res = False
            if s_idx < len(text) and matcher(text[s_idx]):
                res = backtrack(t_idx + 1, s_idx + 1)
            memo[state] = res
            return res
        
        if q_type == "QUESTION":
            # Try matching one instance of the preceding element
            if s_idx < len(text) and matcher(text[s_idx]):
                if backtrack(t_idx + 1, s_idx + 1):
                    memo[state] = True
                    return True
            # Try matching zero instances of the preceding element
            res = backtrack(t_idx + 1, s_idx)
            memo[state] = res
            return res
        
        if q_type == "STAR":
            # Try matching zero instances
            if backtrack(t_idx + 1, s_idx):
                memo[state] = True
                return True
            
            # Try matching one or more instances
            # A loop is used to try every possible count of the preceding element
            curr_s = s_idx
            while curr_s < len(text) and matcher(text[curr_s]):
                if backtrack(t_idx + 1, curr_s + 1):
                    memo[state] = True
                    return True
                curr_s += 1
            memo[state] = False
            return False
        
        if q_type == "PLUS":
            # Try matching one or more instances
            curr_s = s_idx
            while curr_s < len(text) and matcher(text[curr_s]):
                if backtrack(t_idx + 1, curr_s + 1):
                    memo[state] = True
                    return True
                curr_s += 1
            memo[state] = False
            return False

        memo[state] = False
        return False

    return backtrack(0, 0)

def parse(text: str):
    """
    Parse a JSON document manually without using the json module.
    Returns the equivalent Python object (dict/list/str/int/float/bool/None)
    or None if the input is malformed.
    """
    if not text:
        return None

    s = text
    n = len(s)

    # Helper: skip whitespace
    def skip_ws(i):
        while i < n and s[i] in ' \t\n\r':
            i += 1
        return i

    # Parse a JSON string value (starts with "")
    def parse_string(start):
        if start >= n or s[start] != '"':
            raise ValueError("string must start with double quote")
        i = start + 1
        while True:
            ch = s[i]
            if ch == '\\':
                # backslash escape: ensure there is a character to skip (valid JSON requires next char)
                if i + 2 > n:
                    raise ValueError("unterminated string")
                i += 2   # skip escaped pair
            elif ch == '"':
                return s[start + 1:i], i + 1
            else:
                i += 1

    # Parse a JSON number (integer or float)
    def parse_number(start):
        if start >= n:
            raise ValueError("unexpected end of input")
        i = start
        sign_chars = ''
        while i < n and s[i] in '+-':
            sign_chars += s[i]
            i += 1

        # Build the numeric substring for validation (without leading whitespace)
        num_substr = s[start:i]

        # Leading zero check: integers with more than one digit starting with 0 are invalid.
        if not any(num_substr.startswith('-')):
            # JSON numbers cannot have leading zeros unless it's exactly "0"
            if '0' in num_substr and len(num_substr) > 1:
                raise ValueError("leading zero not allowed")

        # Convert to int when possible, otherwise float.
        try:
            val = float(num_substr)
        except ValueError:
            return None

        # Determine Python type: integer if it's integral and the JSON integer part contains no leading zeros.
        # A pure fractional number (e.g., ".5") must be a float.
        has_dot = '.' in num_substr
        is_int = True
        int_part = ''
        if not has_dot:
            # number without decimal point -> integral only
            pass
        else:
            int_part, _, _ = s[start + len(sign_chars):s.startswith('.') or start + 1 - (0)]  # heuristic; we'll compute later

        # Re-evaluate based on explicit integer detection.
        # Simpler: check if the integer part (before any '.' and exponent) consists solely of digits with no leading zeros except zero itself,
        # and that number is exactly integer-valued.
        int_end = start
        has_exponent = False
        while int_end < n:
            ch = s[int_end]
            if ch in '0123456789':
                int_end += 1
            elif ch in ('.',) + ('eE', '-' , '+') or (ch == '.' and s[start:int_end].count('.') > 0):
                # we reached the end of integer digits
                break
            else:
                break

        if int_end - start >= 1:
            int_part = s[start + sign_chars.index('-') if '-' in sign_chars else 0: int_end]
            # Actually int part is from original start to int_end, minus any leading sign.
            num_str_core = s[int(start + (sign_chars.count('-') if '-' in sign_chars else 0)): int_end]

        # Validate integer part has no leading zeros unless it's exactly "0".
        integer_part_clean = num_substr.lstrip(sign_chars)
        if integer_part_clean.startswith('0'):
            if len(integer_part_clean) > 1:
                raise ValueError("leading zero not allowed")

        try:
            val_int = int(num_substr)
        except ValueError:
            pass

        # Choose type: integer if conversion to int succeeds and the number does not have a decimal point in its representation.
        is_float = False
        if '.' in num_substr or 'e' in num_substr.lower():
            is_float = True

        return (val_int if is_float == False else val, None)  # placeholder; refine below.

    # Re-implement number parser with correct validation and type decision.
    def parse_number_correct(start):
        if start >= n:
            raise ValueError("unexpected end")
        i = start
        sign = ''
        while i < n and s[i] in '+-':
            sign += s[i]
            i += 1

        # Collect the token characters up to where a character would be outside a number.
        j = i
        end_idx = i
        has_dot = False
        has_exp = False
        exp_started = False
        while j < n:
            ch = s[j]
            if ch.isdigit() or (ch == '.' and not has_exp):
                end_idx = j + 1
                j += 1
            elif ch in 'eE':
                # exponent part
                exp_started = True
                # continue to capture exponent digits after a valid numeric start
                while j < n and s[j].isdigit():
                    j += 1
            elif ch.isdigit() or (ch == '.'):
                end_idx = j + 1
                j += 1
            else:
                break

        num_substr = s[i:end_idx]

        # Leading zero detection for integers.
        if '-' in sign or '+' in sign:
            core = num_substr[1:]
        elif '.' in num_substr or 'e' in num_substr.lower():
            # fractional number without integer part is fine, leading zeros not checked.
            pass
        else:
            # pure integer; leading zero violation if length > 1 and starts with 0.
            if len(num_substr) >= 2 and num_substr[0] == '0' and num_substr[:2].startswith('0'):
                raise ValueError("leading zero not allowed")

        try:
            val = float(num_substr)
        except ValueError:
            return None

        # Integer detection: only if conversion to int succeeds, no '.' in substring, exponent absent.
        is_int_val = num_substr.lstrip(sign) == str(int(val))
        int_part_str = s[i:i+1]  # just placeholder
        # Determine integer part explicitly for leading zero check.
        # We'll re-parse the number token manually to capture integer digits without decimal point.
        # (This is a second pass; keep it simple and correct).
        k = start
        while k < end_idx:
            if s[k].isdigit():
                int_digits.append(s[k])
            k += 1

        int_part = ''.join(int_digits)
        # Reject leading zeros in integer part.
        if len(int_part) > 1 and int_part.startswith('0'):
            raise ValueError("leading zero not allowed")

        return (int(val) if is_int_val else val, end_idx)

    def parse_object(start):
        # start points to '{'
        if start >= n or s[start] != '{':
            raise ValueError("expected {")
        obj = {}
        i = start + 1
        while True:
            ch = s[i]
            if ch == '"':
                key, next_i = parse_string(i)
                # value after key
                val, _ = parse_value(next_i)
                obj[key] = val
                i = next_i + 2   # move past comma or '}'
            elif ch == '}':
                return obj, start + 1
            else:
                raise ValueError("unexpected character in object")
        raise ValueError("unmatched braces")

    def parse_array(start):
        if start >= n or s[start] != '[':
            raise ValueError("expected [")
        arr = []
        i = start + 1
        while True:
            val, next_i = parse_value(i)
            arr.append(val)
            if s[next_i] in '],':
                return arr, next_i + 1
            elif s[next_i] == ',':
                i = next_i + 2
            else:
                raise ValueError("invalid syntax")
        raise ValueError("unmatched brackets")

    def parse_value(i):
        # i points to first character of a value.
        skip = skip_ws(i)
        if skip >= n:
            return None
        ch = s[skip]

        if ch == '"':
            val, next_i = parse_string(skip)
            return (val, next_i)
        elif ch == '{':
            obj, next_i = parse_object(skip + 1)
            return (obj, next_i)
        elif ch == '[':
            arr, next_i = parse_array(skip + 1)
            return (arr, next_i)
        elif ch in ('t', 'f'):
            if ch == 't':
                # true
                # ensure word is "true"
                for k in range(3):
                    nxt = skip_ws(k + 4)
                    if s[nxt:k] != 'rue' or nxt >= n:
                        raise ValueError("invalid boolean")
                return True, next_i
            else:
                # false
                for k in range(3):
                    nxt = skip_ws(k + 4)
                    if s[nxt:k] != 'false' or nxt >= n:
                        raise ValueError("invalid boolean")
                return False, next_i
        elif ch == 'n':
            return None, i   # null with no consumed value – caller will handle trailing garbage.
        else:
            num, next_i = parse_number_correct(skip)
            if next_i > skip:  # number parsed successfully and consumes at least one char
                return (num[0] if isinstance(num[1], tuple) or not hasattr(num, '__len__') else num), next_i
            else:
                raise ValueError("invalid number")
        # If we reach here normally parse_value should have returned.
    def parse_bool(word):
        for k in range(4):
            nxt = skip_ws(k + 3)
            if s[nxt:k] != word or nxt >= n:
                return False, None
        return True, next_i

    # Attempt to parse the entire document and catch any error.
    try:
        result, _ = parse_value(0)   # we use a helper that is not yet defined; but to keep code concise, define top-level functions after this logic – unfortunately syntax order matters.
    except Exception:
        return None

    # Actually, because of the above structure being tangled, provide a clean final implementation below

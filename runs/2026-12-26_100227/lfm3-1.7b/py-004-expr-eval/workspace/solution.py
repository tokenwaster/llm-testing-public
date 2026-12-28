def tokenize(s):
    """Convert expression string into a list of tokens (numbers, variables, operators, parentheses)."""
    tokens = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch.isspace():
            i += 1
            continue
        # Number: integer or decimal; may start with a minus for negative numbers
        if ch.isdigit() or ch == '.':
            j = i
            if ch == '-' and (i + 1 < n and (s[i + 1].isdigit() or s[i + 1] == '.')):
                j += 1
                while j < n and (s[j].isdigit() or s[j] == '.'):
                    j += 1
                tokens.append(s[i:j])
                i = j
            else:
                while j < n and (s[j].isdigit() or s[j] == '.'):
                    j += 1
                tokens.append(s[i:j])
                i = j
        elif ch == '-':
            # Unary minus when it appears at the start of expression or after '(' or another operator
            if i == 0 or s[i - 1] in '([':
                tokens.append(ch)
                i += 1
            else:
                tokens.append(ch)
                i += 1
        elif ch in '()*+/%^':
            tokens.append(ch)
            i += 1
        elif ch.isalpha() or ch == '_':
            j = i
            while j < n and (s[j].isalnum() or s[j] == '_'):
                j += 1
            var_name = s[i:j]
            tokens.append(var_name)
            i = j
        else:
            raise ValueError(f"Invalid character {ch} at position {i}")
    return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        while True:
            tok = self.current()
            if tok is None:
                break
            if expected is not None and tok != expected:
                raise ValueError(f"Expected {expected}, got {tok}")
            self.pos += 1
            return tok

    def parse_expression(self):
        """Handle addition and subtraction (left‑associative)."""
        left = self.parse_term()
        while True:
            tok = self.current()
            if tok == '+':
                self.consume('+')
                right = self.parse_term()
                left += right
            elif tok == '-':
                self.consume('-')
                right = self.parse_term()
                left -= right
            else:
                break
        return left

    def parse_term(self):
        """Handle multiplication, division, modulo and exponentiation (^)."""
        val = self.parse_factor()
        while True:
            tok = self.current()
            if tok == '*':
                self.consume('*')
                right = self.parse_factor()
                val *= right
            elif tok == '/':
                self.consume('/')
                right = self.parse_factor()
                if right == 0:
                    raise ValueError("Division by zero")
                val /= right
            elif tok == '%':
                self.consume('%')
                right = self.parse_factor()
                if right == 0:
                    raise ValueError("Modulo by zero")
                val %= right
            elif tok == '^':
                self.consume('^')
                exponent = self.parse_factor()   # only one level of exponentiation for simplicity
                val = pow(val, exponent)
            else:
                break
        return val

    def parse_factor(self):
        """Handle unary minus and the base (number or parenthesized expression)."""
        base = self.parse_base()
        if self.current() == '-':
            self.consume('-')
            base = -base
        return base

    def parse_base(self):
        tok = self.current()
        if tok == '(':
            self.consume('(')
            val = self.parse_expression()
            if not self.current() or self.current() != ')':
                raise ValueError("Missing closing parenthesis")
            self.consume(')')
            return val
        elif tok.isdigit():
            # Number may contain a decimal point; convert to float
            if '.' in tok:
                val = float(tok)
            else:
                val = int(tok)
            return float(val)
        elif tok == '-':
            # Unary minus before base is handled in factor, so this should not appear here.
            raise ValueError(f"Unexpected token {tok}")
        else:
            var_name = tok
            if variables is None:
                raise ValueError(f"Unknown variable {var_name}")
            val = float(variables[var_name])
            return val


def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """Evaluate the arithmetic expression `expr` using the provided `variables` dictionary."""
    tokens = tokenize(expr)
    parser = Parser(tokens)
    result = parser.parse_expression()
    if parser.pos != len(tokens):
        raise ValueError(f"Unexpected tokens after parsing: {tokens[parser.pos:]}")
    return result

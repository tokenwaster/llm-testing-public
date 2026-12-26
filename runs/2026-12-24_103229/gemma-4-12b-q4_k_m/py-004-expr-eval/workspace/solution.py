import re

def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """
    Evaluates an arithmetic expression with the following features:
    - Supported numbers: integers and decimals (e.g., 3, 4.5).
    - Binary operators: +, -, *, /, %, ^ (exponentiation).
    - Precedence:
        1. Parentheses
        2. Exponentiation (^) - right-associative
        3. Unary Minus (-) - binds looser than ^
        4. Multiplication, Division, Modulo (*, /, %) - left-associative
        5. Addition, Subtraction (+, -) - left-associative
    - Variable lookup from the provided variables dictionary.
    - Error handling for malformed syntax, division/modulo by zero, and unknown variables.
    """
    if variables is None:
        variables = {}

    # Tokenize the input string.
    # The regex ensures only valid tokens are accepted.
    # - [a-zA-Z_][a-zA-Z0-9_]*: identifiers
    # - \d+\.\d+ | \.\d+ | \d+: decimal and integer numbers
    # - [+\-*/%^()]: operators and parentheses
    token_pattern = re.compile(r'[a-zA-Z_][a-zA-Z0-9_]*|\d+\.\d+|\.\d+|\d+|[+\-*/%^()]')
    tokens = []
    i = 0
    while i < len(expr):
        char = expr[i]
        if char.isspace():
            i += 1
            continue
        match = token_pattern.match(expr, i)
        if match:
            tokens.append(match.group())
            i += len(match.group())
        else:
            # This catches characters not belonging to the grammar, like @ or &.
            # It also catches malformed numbers like 1.2.3 because the second '.'
            # wouldn't match the numeric regex.
            raise ValueError("Malformed syntax")

    class Parser:
        def __init__(self, tokens, variables):
            self.tokens = tokens
            self.variables = variables
            self.pos = 0

        def peek(self):
            return self.tokens[self.pos] if self.pos < len(self.tokens) else None

        def consume(self):
            token = self.peek()
            self.pos += 1
            return token

        def parse_expression(self) -> float:
            # Level 1: addition and subtraction (left-associative)
            node = self.parse_term()
            while self.peek() in ('+', '-'):
                op = self.consume()
                right = self.parse_term()
                if op == '+':
                    node += right
                else:
                    node -= right
            return float(node)

        def parse_term(self) -> float:
            # Level 2: multiplication, division, modulo (left-associative)
            node = self.parse_unary()
            while self.peek() in ('*', '/', '%'):
                op = self.consume()
                right = self.parse_unary()
                if op == '*':
                    node *= right
                elif op == '/':
                    if right == 0:
                        raise ValueError("Division by zero")
                    node /= right
                elif op == '%':
                    if right == 0:
                        raise ValueError("Modulo by zero")
                    node %= right
            return float(node)

        def parse_unary(self) -> float:
            # Level 3: unary minus
            if self.peek() == '-':
                self.consume()
                return -self.parse_unary()
            return self.parse_exponent()

        def parse_exponent(self) -> float:
            # Level 4: exponentiation (right-associative)
            # This is handled recursively to ensure right-associativity: a^b^c -> a^(b^c)
            node = self.parse_primary()
            if self.peek() == '^':
                self.consume()
                right = self.parse_exponent()
                node = node ** right
            return float(node)

        def parse_primary(self) -> float:
            # Level 5: numbers, variables, and parentheses
            token = self.consume()
            if token is None:
                raise ValueError("Malformed syntax")
            
            if token == '(':
                res = self.parse_expression()
                if self.peek() != ')':
                    raise ValueError("Malformed syntax")
                self.consume()
                return res
            
            # Check if it's a variable
            if token[0].isalpha() or token[0] == '_':
                if token in self.variables:
                    return float(self.variables[token])
                else:
                    raise ValueError(f"Unknown variable: {token}")
            
            # Check if it's a number
            if token[0].isdigit() or token[0] == '.':
                # Since token_pattern ensures valid numbers/decimals, we can cast.
                return float(token)
            
            raise ValueError("Malformed syntax")

        def parse(self) -> float:
            result = self.parse_expression()
            # Ensure that all tokens were consumed to detect dangling operators or malformed syntax.
            if self.pos < len(self.tokens):
                raise ValueError("Malformed syntax")
            return result

    parser = Parser(tokens, variables)
    return parser.parse()

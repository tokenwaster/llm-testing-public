def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    # Helper: tokenizer
    def _tokenize(expr: str):
        tokens = []
        i = 0
        n = len(expr)
        last_token = 'start'  # 'start', 'NUMBER', 'VARIABLE', 'PLUS', 'MINUS', 'UMINUS', 'MUL', 'DIV', 'MOD', 'POW', 'LPAREN', 'RPAREN'
        
        while i < n:
            # skip whitespace
            while i < n and expr[i] == ' ':
                i += 1
            if i >= n:
                break
            c = expr[i]
            
            if c.isdigit():
                j = i
                has_dot = False
                while j < n and (expr[j].isdigit() or expr[j] == '.'):
                    if expr[j] == '.':
                        if has_dot:
                            raise ValueError("Malformed syntax")
                        has_dot = True
                    j += 1
                num_str = expr[i:j]
                # must have at least one digit
                if not any(ch.isdigit() for ch in num_str):
                    raise ValueError("Malformed syntax")
                # dot position check: reject numbers starting or ending with dot
                if '.' in num_str:
                    if num_str[0] == '.' or num_str[-1] == '.':
                        raise ValueError("Malformed syntax")
                try:
                    num = float(num_str)
                except ValueError:
                    raise ValueError("Malformed syntax")
                tokens.append(('NUMBER', num))
                last_token = 'NUMBER'
                i = j
            elif c.isalpha() or c == '_':
                j = i
                while j < n and (expr[j].isalnum() or expr[j] == '_'):
                    j += 1
                var_name = expr[i:j]
                tokens.append(('VARIABLE', var_name))
                last_token = 'VARIABLE'
                i = j
            elif c == '-':
                if last_token in ('start', 'LPAREN', 'UMINUS', 'MINUS', 'PLUS', 'MUL', 'DIV', 'MOD', 'POW'):
                    tokens.append(('UMINUS',))
                    last_token = 'UMINUS'
                else:
                    tokens.append(('MINUS',))
                    last_token = 'MINUS'
                i += 1
            elif c == '+':
                tokens.append(('PLUS',))
                last_token = 'PLUS'
                i += 1
            elif c == '*':
                tokens.append(('MUL',))
                last_token = 'MUL'
                i += 1
            elif c == '/':
                tokens.append(('DIV',))
                last_token = 'DIV'
                i += 1
            elif c == '%':
                tokens.append(('MOD',))
                last_token = 'MOD'
                i += 1
            elif c == '^':
                tokens.append(('POW',))
                last_token = 'POW'
                i += 1
            elif c == '(':
                tokens.append(('LPAREN',))
                last_token = 'LPAREN'
                i += 1
            elif c == ')':
                tokens.append(('RPAREN',))
                last_token = 'RPAREN'
                i += 1
            else:
                raise ValueError("Malformed syntax")
        
        return tokens

    # Helper: shunting-yard
    def _shunting_yard(tokens, variables):
        output = []
        op_stack = []
        prec = {
            '^': (4, False),      # right-associative
            'UMINUS': (3, True),  # left-associative (order doesn't matter much)
            'MINUS': (2, True),
            'PLUS': (2, True),
            'MUL': (2, True),
            'DIV': (2, True),
            'MOD': (2, True),
        }
        
        for token in tokens:
            kind = token[0]
            if kind == 'NUMBER':
                output.append(token[1])
            elif kind == 'VARIABLE':
                var_name = token[1]
                if variables is None or var_name not in variables:
                    raise ValueError("Unknown variable")
                output.append(variables[var_name])
            elif kind == 'LPAREN':
                op_stack.append('LPAREN')
            elif kind == 'RPAREN':
                while op_stack and op_stack[-1] != 'LPAREN':
                    output.append(op_stack.pop())
                if not op_stack or op_stack[-1] != 'LPAREN':
                    raise ValueError("Unbalanced parentheses")
                op_stack.pop()  # remove LPAREN
            elif kind in ('UMINUS', 'MINUS', 'PLUS', 'MUL', 'DIV', 'MOD', 'POW'):
                current_prec, current_assoc = prec[kind]
                while op_stack:
                    top = op_stack[-1]
                    if top == 'LPAREN':
                        break
                    if top in prec:
                        top_prec, top_assoc = prec[top]
                        if top_prec > current_prec or (top_prec == current_prec and current_assoc):
                            output.append(top)
                            op_stack.pop()
                        else:
                            break
                    else:
                        break
                op_stack.append(kind)
        
        # pop remaining operators
        while op_stack:
            top = op_stack.pop()
            if top == 'LPAREN':
                raise ValueError("Unbalanced parentheses")
            output.append(top)
        
        return output

    # Helper: RPN evaluation
    def _evaluate_rpn(rpn):
        stack = []
        for token in rpn:
            if isinstance(token, float):
                stack.append(token)
            elif isinstance(token, str):
                if token == 'UMINUS':
                    if len(stack) < 1:
                        raise ValueError("Malformed syntax")
                    a = stack.pop()
                    stack.append(-a)
                elif token in ('MINUS', 'PLUS', 'MUL', 'DIV', 'MOD', '^'):
                    if len(stack) < 2:
                        raise ValueError("Malformed syntax")
                    b = stack.pop()
                    a = stack.pop()
                    if token == 'MINUS':
                        res = a - b
                    elif token == 'PLUS':
                        res = a + b
                    elif token == 'MUL':
                        res = a * b
                    elif token == 'DIV':
                        if b == 0:
                            raise ValueError("Division by zero")
                        res = a / b
                    elif token == 'MOD':
                        if b == 0:
                            raise ValueError("Modulo by zero")
                        res = a % b
                    elif token == '^':
                        res = a ** b
                    stack.append(res)
                else:
                    raise ValueError("Unknown operator")
            else:
                raise ValueError("Unknown token type")
        
        if len(stack) != 1:
            raise ValueError("Malformed syntax")
        return float(stack[0])

    # Main logic
    if not expr or not expr.strip():
        raise ValueError("Malformed syntax")
    
    tokens = _tokenize(expr)
    rpn = _shunting_yard(tokens, variables)
    result = _evaluate_rpn(rpn)
    return result

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

def evaluate(expr: str, variables: dict[str, float] | None = None) -> float:
    """
    Evaluate a mathematical expression without using eval/exec/ast or any parsing library.

    Parameters
    ----------
    expr : str
        The arithmetic expression to evaluate.
    variables : dict[str, float] | None
        Mapping of variable names to their numeric values. If omitted, no variables are allowed.

    Returns
    -------
    float
        Result of the evaluation.

    Raises
    ------
    ValueError
        For malformed syntax, unbalanced parentheses, unknown variables,
        or division/modulo by zero.
    """
    if variables is None:
        variables = {}

    # Token specification
    token_specification = [
        ('NUMBER',   r'\d+(\.\d*)?|\.\d+'),  # Integer or decimal number
        ('ID',       r'[A-Za-z_][A-Za-z0-9_]*'),
        ('OP',       r'[\+\-\*/%\^]'),
        ('LPAREN',   r'\('),
        ('RPAREN',   r'\)'),
        ('SKIP',     r'[ \t\n]+'),           # Skip whitespace
        ('MISMATCH', r'.'),                  # Any other character
    ]
    tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specification)
    get_token = re.compile(tok_regex).match

    # Tokenizer generator
    def tokenize(code):
        pos = 0
        mo = get_token(code, pos)
        while mo is not None:
            kind = mo.lastgroup
            value = mo.group()
            if kind == 'NUMBER':
                yield ('NUMBER', float(value))
            elif kind == 'ID':
                yield ('ID', value)
            elif kind == 'OP':
                yield ('OP', value)
            elif kind == 'LPAREN':
                yield ('LPAREN', value)
            elif kind == 'RPAREN':
                yield ('RPAREN', value)
            elif kind == 'SKIP':
                pass
            else:
                raise ValueError(f'Unexpected character {value!r} at position {pos}')
            pos = mo.end()
            mo = get_token(code, pos)
        if pos != len(code):
            # Remaining unparsed characters
            raise ValueError('Invalid syntax')
        yield ('EOF', None)

    tokens = list(tokenize(expr))
    idx = 0

    def peek():
        return tokens[idx]

    def consume(expected_type=None, expected_value=None):
        nonlocal idx
        tok_type, tok_val = tokens[idx]
        if expected_type and tok_type != expected_type:
            raise ValueError(f'Expected token type {expected_type}, got {tok_type}')
        if expected_value and tok_val != expected_value:
            raise ValueValueError(f'Expected token value {expected_value}, got {tok_val}')
        idx += 1
        return tok_type, tok_val

    # Recursive descent parser following the grammar:
    # expr   : term ((+|-) term)*
    # term   : factor ((*|/|%) factor)*
    # factor : power
    # power  : unary ( ^ power )?
    # unary  : (- unary)* | primary
    # primary: NUMBER | ID | '(' expr ')'

    def parse_expr():
        value = parse_term()
        while True:
            tok_type, tok_val = peek()
            if tok_type == 'OP' and tok_val in ('+', '-'):
                consume('OP')
                right = parse_term()
                if tok_val == '+':
                    value += right
                else:
                    value -= right
            else:
                break
        return value

    def parse_term():
        value = parse_factor()
        while True:
            tok_type, tok_val = peek()
            if tok_type == 'OP' and tok_val in ('*', '/', '%'):
                consume('OP')
                right = parse_factor()
                if tok_val == '*':
                    value *= right
                elif tok_val == '/':
                    if right == 0:
                        raise ValueError('Division by zero')
                    value /= right
                else:  # '%'
                    if right == 0:
                        raise ValueError('Modulo by zero')
                    value %= right
            else:
                break
        return value

    def parse_factor():
        return parse_power()

    def parse_power():
        left = parse_unary()
        tok_type, tok_val = peek()
        if tok_type == 'OP' and tok_val == '^':
            consume('OP')
            right = parse_power()  # Right-associative
            left = left ** right
        return left

    def parse_unary():
        tok_type, tok_val = peek()
        if tok_type == 'OP' and tok_val == '-':
            consume('OP')
            return -parse_unary()
        else:
            return parse_primary()

    def parse_primary():
        tok_type, tok_val = peek()
        if tok_type == 'NUMBER':
            consume('NUMBER')
            return tok_val
        elif tok_type == 'ID':
            consume('ID')
            if tok_val not in variables:
                raise ValueError(f'Unknown variable: {tok_val}')
            return float(variables[tok_val])
        elif tok_type == 'LPAREN':
            consume('LPAREN')
            val = parse_expr()
            if peek()[0] != 'RPAREN':
                raise ValueError('Unbalanced parentheses')
            consume('RPAREN')
            return val
        else:
            raise ValueError(f'Unexpected token: {tok_type}')

    result = parse_expr()
    if peek()[0] != 'EOF':
        raise ValueError('Malformed syntax')
    return float(result)

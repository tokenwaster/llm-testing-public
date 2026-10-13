"""A tiny regex matcher written from scratch (no `re` module).

Supported pattern syntax:

  - literal characters match themselves
  - ``.``          any single character
  - ``*``          zero or more of the preceding element
  - ``+``          one or more of the preceding element
  - ``?``          zero or one of the preceding element
  - ``[abc]``      character class: any listed character
  - ``[a-z0-9]``   character class with ranges
  - ``[^abc]``     negated character class

``*``/``+``/``?`` may follow a literal, ``.`` or a character class.

``match(pattern, text)`` returns True only when the pattern matches the
ENTIRE text.  Malformed patterns (e.g. an unclosed ``[`` or a quantifier
with nothing before it) raise ``ValueError``.  An empty pattern matches
only the empty text.
"""

_QUANTIFIERS = ('*', '+', '?')

_LITERAL = 'lit'    # atom: ('lit', char)
_ANY = 'dot'        # atom: ('dot',)
_CLASS = 'class'    # atom: ('class', negate, items)


def _parse_class(pattern, i):
    """Parse the character class whose opening ``[`` sits at ``pattern[i]``.

    Returns ``(atom, next_index)`` where ``next_index`` points just past
    the closing ``]``.  Raises ``ValueError`` for an unterminated class
    or a reversed range.
    """
    start = i
    n = len(pattern)
    i += 1
    negate = False
    if i < n and pattern[i] == '^':
        negate = True
        i += 1
    items = []
    first = True  # a ']' immediately after '[' or '[^' is a literal member
    while True:
        if i >= n:
            raise ValueError(
                f"malformed pattern: unterminated character class "
                f"(unclosed '[' at index {start})"
            )
        ch = pattern[i]
        if ch == ']' and not first:
            return (_CLASS, negate, tuple(items)), i + 1
        first = False
        # A '-' forms a range when it sits between two members and is not
        # the last member before ']' (so '[a-]' means the set {'a', '-'}).
        if i + 2 < n and pattern[i + 1] == '-' and pattern[i + 2] != ']':
            lo, hi = ch, pattern[i + 2]
            if lo > hi:
                raise ValueError(
                    f"malformed pattern: bad character range '{lo}-{hi}' "
                    f"in class starting at index {start}"
                )
            items.append((lo, hi))
            i += 3
        else:
            items.append(ch)
            i += 1


def _parse(pattern):
    """Parse ``pattern`` into a list of ``(atom, quantifier)`` pairs.

    ``atom`` is ``('lit', c)``, ``('dot',)`` or ``('class', negate, items)``;
    ``quantifier`` is None, '*', '+' or '?'.  Raises ``ValueError`` on
    malformed patterns.
    """
    atoms = []
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]
        if ch in _QUANTIFIERS:
            raise ValueError(
                f"malformed pattern: '{ch}' at index {i} has nothing to repeat"
            )
        if ch == '[':
            atom, i = _parse_class(pattern, i)
        elif ch == '.':
            atom = (_ANY,)
            i += 1
        else:
            atom = (_LITERAL, ch)
            i += 1
        quant = None
        if i < n and pattern[i] in _QUANTIFIERS:
            quant = pattern[i]
            i += 1
            if i < n and pattern[i] in _QUANTIFIERS:
                raise ValueError(
                    f"malformed pattern: stacked quantifiers at index {i}"
                )
        atoms.append((atom, quant))
    return atoms


def _atom_matches_one(atom, ch):
    """Return True if the single character ``ch`` matches ``atom``."""
    kind = atom[0]
    if kind == _LITERAL:
        return ch == atom[1]
    if kind == _ANY:
        return True
    # Character class.
    negate, items = atom[1], atom[2]
    inside = False
    for item in items:
        if isinstance(item, str):
            if ch == item:
                inside = True
                break
        else:  # inclusive (lo, hi) range
            lo, hi = item
            if lo <= ch <= hi:
                inside = True
                break
    return inside != negate


def match(pattern: str, text: str) -> bool:
    """Return True iff ``pattern`` matches the ENTIRE ``text``.

    Uses recursive backtracking over the parsed pattern.  Runs for
    ``*``/``+`` are consumed iteratively (greedily, backing off one
    character at a time) and results are memoized, so recursion depth is
    bounded by the pattern length and ambiguous patterns stay fast.
    """
    atoms = _parse(pattern)
    n = len(text)
    total = len(atoms)
    memo = {}

    def helper(ai, ti):
        """Return True iff atoms[ai:] matches exactly text[ti:]."""
        key = (ai, ti)
        cached = memo.get(key)
        if cached is not None:
            return cached
        if ai == total:
            result = ti == n
        else:
            atom, quant = atoms[ai]
            if quant is None:
                if ti < n and _atom_matches_one(atom, text[ti]):
                    result = helper(ai + 1, ti + 1)
                else:
                    result = False
            elif quant == '?':
                if (ti < n and _atom_matches_one(atom, text[ti])
                        and helper(ai + 1, ti + 1)):
                    result = True
                else:
                    result = helper(ai + 1, ti)
            else:  # '*' or '+'
                max_take = 0
                while (ti + max_take < n
                       and _atom_matches_one(atom, text[ti + max_take])):
                    max_take += 1
                min_take = 1 if quant == '+' else 0
                result = False
                for take in range(max_take, min_take - 1, -1):
                    if helper(ai + 1, ti + take):
                        result = True
                        break
        memo[key] = result
        return result

    return helper(0, 0)

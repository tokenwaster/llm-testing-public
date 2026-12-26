from textstats import summarize

cases = [
    ('', 0, 0, 0.0),
    (' \t\n ', 0, 0, 0.0),
    ('.!? () ,;:', 0, 0, 0.0),
    ('Dog. dog (DOG)!', 3, 1, 3.0),
    ('one\ttwo\n  three', 3, 3, 3.67),
    ("'Don't!' ... don't a", 3, 2, 3.67),
    ('Straße STRASSE', 2, 1, 6.5),
]
failures = 0
for text, words, unique, avg in cases:
    expected = {'words': words, 'unique': unique, 'avg_len': avg}
    try:
        result = summarize(text)
    except Exception as exc:
        result = repr(exc)
    if result != expected or not isinstance(result['avg_len'], float):
        print(repr(text), 'got', result, 'expected', expected)
        failures += 1
print(f'{len(cases) - failures}/{len(cases)} passed')
assert not failures
